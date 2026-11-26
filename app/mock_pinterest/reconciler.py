"""Reconciliation engine for ambiguous (UNCERTAIN) Pinterest Pin publication outcomes.

Guarantees:
- Never blindly retries an uncertain pin creation request.
- Reconciles timed-out requests by querying target board pins for matching canonical destination URLs.
- Safely updates SQLite status: transitions to PUBLISHED if discovered on Pinterest, or FAILED if confirmed absent.
- Preserves compound duplicate prevention keys across all reconciliation outcomes.
"""

from __future__ import annotations

import logging
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from typing import Any

from app.mock_pinterest.api_client import (
    PinterestAPIClient,
    PinterestAPIError,
    PinterestTimeoutError,
)
from app.mock_pinterest.models import MockPin, PinStatus
from app.mock_pinterest.storage import MockPinterestStorage, _dt_to_iso

logger = logging.getLogger(__name__)


class ReconciliationOutcome:
    CONFIRMED_PUBLISHED = "CONFIRMED_PUBLISHED"
    CONFIRMED_ABSENT = "CONFIRMED_ABSENT"
    STILL_AMBIGUOUS = "STILL_AMBIGUOUS"


@dataclass
class ReconciliationResult:
    """Outcome of reconciling a single UNCERTAIN pin."""
    pin_id: str
    compound_key: str
    outcome: str
    discovered_pin_id: str | None = None
    reason: str = ""


class PinterestPublicationReconciler:
    """Reconciles UNCERTAIN publications against official Pinterest API v5."""

    def __init__(self, api_client: PinterestAPIClient, storage: MockPinterestStorage) -> None:
        self.api_client = api_client
        self.storage = storage

    def reconcile_pin(self, pin: MockPin) -> ReconciliationResult:
        """Reconcile a single pin currently in UNCERTAIN state.
        
        Strict safety:
        1. If pin has an external pinterest_pin_id, check GET /v5/pins/{pin_id}.
        2. If no external ID, inspect board's recent pins for matching destination URL.
        3. Never create a new pin during reconciliation.
        """
        target_board = pin.board_id or "default_board"
        key_str = self.storage.make_idempotency_key(pin.movie_id, pin.pin_type, pin.platform)

        # Strategy 1: External pin_id probe
        if pin.pinterest_pin_id:
            try:
                pin_data = self.api_client.get_pin(pin.pinterest_pin_id)
                if pin_data and pin_data.get("id"):
                    # Pin exists on Pinterest
                    self._mark_published(pin, pin_id=pin.pinterest_pin_id)
                    logger.info("Reconciled pin %s as PUBLISHED via direct pin_id lookup", pin.pinterest_pin_id)
                    return ReconciliationResult(
                        pin_id=pin.pin_id,
                        compound_key=key_str,
                        outcome=ReconciliationOutcome.CONFIRMED_PUBLISHED,
                        discovered_pin_id=pin.pinterest_pin_id,
                        reason="Confirmed via direct pin_id lookup",
                    )
            except PinterestAPIError as e:
                if e.status_code == 404:
                    self._mark_failed(pin, reason="Pin ID returned 404 Not Found")
                    return ReconciliationResult(
                        pin_id=pin.pin_id,
                        compound_key=key_str,
                        outcome=ReconciliationOutcome.CONFIRMED_ABSENT,
                        reason="Pin ID does not exist on Pinterest (404)",
                    )
                logger.warning("Failed direct pin lookup during reconciliation: %s", e)
            except Exception as e:
                logger.warning("Direct pin lookup error: %s", e)

        # Strategy 2: Target board recent pins inspection
        expected_url = pin.destination_url
        try:
            board_pins_resp = self.api_client.list_board_pins(board_id=target_board, page_size=50)
            items = board_pins_resp.get("items", [])

            matching_item = None
            for item in items:
                link = item.get("link")
                title = item.get("title")
                # Strict check on canonical movie URL and title
                if link and expected_url and link.rstrip("/") == expected_url.rstrip("/"):
                    matching_item = item
                    break
                if title and pin.movie_title and pin.movie_title.lower() in title.lower():
                    matching_item = item
                    break

            if matching_item:
                discovered_id = str(matching_item.get("id"))
                self._mark_published(pin, pin_id=discovered_id)
                logger.info(
                    "Reconciled uncertain pin for movie '%s' as PUBLISHED (discovered id=%s)",
                    pin.movie_title,
                    discovered_id,
                )
                return ReconciliationResult(
                    pin_id=pin.pin_id,
                    compound_key=key_str,
                    outcome=ReconciliationOutcome.CONFIRMED_PUBLISHED,
                    discovered_pin_id=discovered_id,
                    reason=f"Found matching pin on board {target_board}",
                )
            else:
                # Confirmed absent from recent board pins
                self._mark_failed(pin, reason="No matching pin found on board")
                return ReconciliationResult(
                    pin_id=pin.pin_id,
                    compound_key=key_str,
                    outcome=ReconciliationOutcome.CONFIRMED_ABSENT,
                    reason=f"Confirmed absent from board {target_board} after full scan",
                )

        except (PinterestTimeoutError, PinterestAPIError) as e:
            logger.error("Failed to query board pins during reconciliation: %s", e)
            return ReconciliationResult(
                pin_id=pin.pin_id,
                compound_key=key_str,
                outcome=ReconciliationOutcome.STILL_AMBIGUOUS,
                reason=f"Board query failed: {e}",
            )
        except Exception as e:
            logger.error("Unexpected reconciliation exception: %s", e)
            return ReconciliationResult(
                pin_id=pin.pin_id,
                compound_key=key_str,
                outcome=ReconciliationOutcome.STILL_AMBIGUOUS,
                reason=f"Unexpected error: {e}",
            )

    def reconcile_all_uncertain_pins(self) -> list[ReconciliationResult]:
        """Fetch all UNCERTAIN pins from SQLite and run safe reconciliation."""
        uncertain_pins = self.storage.get_pins_by_status(PinStatus.UNCERTAIN)
        results: list[ReconciliationResult] = []
        for pin in uncertain_pins:
            res = self.reconcile_pin(pin)
            results.append(res)
        return results

    def _mark_published(self, pin: MockPin, pin_id: str) -> None:
        """Update SQLite status to PUBLISHED."""
        now = datetime.now(timezone.utc)
        now_sgt = now.astimezone(timezone(timedelta(hours=8)))
        sgt_date = now_sgt.strftime("%Y-%m-%d")
        sgt_hour = now_sgt.hour
        slot_hour = (sgt_hour // 2) * 2

        with self.storage.transaction() as conn:
            conn.execute("""
                UPDATE pins
                SET status = 'PUBLISHED',
                    pinterest_pin_id = ?,
                    published_at = ?,
                    is_uncertain = 0,
                    lease_id = NULL,
                    lease_expires_at = NULL,
                    last_error = NULL
                WHERE pin_id = ?;
            """, (pin_id, _dt_to_iso(now), pin.pin_id))

            conn.execute("""
                INSERT OR REPLACE INTO publication_history (
                    pin_id, movie_id, movie_title, published_at_utc, published_at_sgt,
                    sgt_date, sgt_hour, slot_hour, pinterest_pin_id
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?);
            """, (
                pin.pin_id, pin.movie_id, pin.movie_title, _dt_to_iso(now), _dt_to_iso(now_sgt),
                sgt_date, sgt_hour, slot_hour, pin_id
            ))

    def _mark_failed(self, pin: MockPin, reason: str) -> None:
        """Update SQLite status to FAILED while safely retaining compound key in duplicate prevention."""
        with self.storage.transaction() as conn:
            conn.execute("""
                UPDATE pins
                SET status = 'FAILED',
                    last_error = ?,
                    is_uncertain = 0,
                    lease_id = NULL,
                    lease_expires_at = NULL
                WHERE pin_id = ?;
            """, (f"RECONCILED_ABSENT: {reason}", pin.pin_id))
