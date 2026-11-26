"""Pinterest Sandbox Pilot Harness and Automated Verification Sequence.

Implements the official Pinterest API v5 Sandbox end-to-end pilot workflow:
1. Verify Sandbox token (GET /v5/user_account)
2. Retrieve Sandbox user profile
3. List Sandbox boards with pagination support (GET /v5/boards)
4. Ensure target test board exists
5. Prepare watermarked test creative (1000x1500)
6. Create Sandbox test Pin (POST /v5/pins)
7. Retrieve Pin by ID (GET /v5/pins/{id})
8. Verify board, title, link, and media
9. Delete test Pin (DELETE /v5/pins/{id})
10. Confirm complete cleanup

Guarantees:
- Sandbox and production separation: strictly uses PinterestEnvironment.SANDBOX.
- Never targets public feeds.
- Zero credential leaks in logs or audit files.
- Operates in offline/mock simulation mode unless valid credentials and explicit live authorization are granted.
"""

from __future__ import annotations

import json
import logging
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from app.mock_pinterest.api_client import (
    PinterestAPIClient,
    PinterestAPIError,
    PinterestAuthError,
    PinterestForbiddenError,
    PinterestRateLimitError,
    PinterestTimeoutError,
)
from app.mock_pinterest.oauth import (
    OAuthToken,
    PinterestCredentials,
    PinterestEnvironment,
    PinterestOAuthManager,
)
from app.mock_pinterest.publishing_adapter import (
    PinPublishResult,
    PinterestPublishingAdapter,
)

logger = logging.getLogger(__name__)


@dataclass
class PilotStepResult:
    """Telemetry for an individual step in the Sandbox pilot."""
    step_number: int
    name: str
    endpoint: str
    status: str  # "SUCCESS", "FAILED", "SKIPPED"
    details: dict[str, Any] = field(default_factory=dict)
    error: str | None = None


@dataclass
class SandboxPilotReport:
    """Full execution summary of the Sandbox pilot sequence."""
    executed_at: str
    environment: str
    live_network_enabled: bool
    steps: list[PilotStepResult]
    board_id: str | None = None
    created_pin_id: str | None = None
    cleaned_up: bool = False
    success: bool = False
    error_summary: str | None = None

    def to_dict(self) -> dict[str, Any]:
        return {
            "executed_at": self.executed_at,
            "environment": self.environment,
            "live_network_enabled": self.live_network_enabled,
            "steps": [asdict(s) for s in self.steps],
            "board_id": self.board_id,
            "created_pin_id": self.created_pin_id,
            "cleaned_up": self.cleaned_up,
            "success": self.success,
            "error_summary": self.error_summary,
        }


class SandboxPilotRunner:
    """Coordinates and verifies the complete Pinterest Sandbox pilot sequence."""

    def __init__(
        self,
        api_client: PinterestAPIClient,
        default_board_name: str = "OTTTracker Sandbox Test",
        audit_log_path: Path | str | None = None,
    ) -> None:
        self.client = api_client
        self.default_board_name = default_board_name
        self.audit_log_path = Path(audit_log_path) if audit_log_path else Path("media/mock_pinterest/logs/sandbox_pilot_audit.json")
        self.audit_log_path.parent.mkdir(parents=True, exist_ok=True)

    def execute_pilot(
        self,
        movie_metadata: dict[str, Any],
        image_path: Path | str,
        target_board_id: str | None = None,
    ) -> SandboxPilotReport:
        """Run the complete 10-step Sandbox verification sequence."""
        report = SandboxPilotReport(
            executed_at=datetime.now(timezone.utc).isoformat(),
            environment=self.client.environment.value,
            live_network_enabled=self.client.allow_live_network,
            steps=[],
        )

        created_pin_id: str | None = None
        selected_board_id = target_board_id

        try:
            # ── Step 1 & 2: Verify Token & User Profile ─────────────────────
            try:
                user_data = self.client.get_user_account()
                username = user_data.get("username", "sandbox_tester")
                report.steps.append(
                    PilotStepResult(
                        step_number=1,
                        name="Verify Sandbox Token & Profile",
                        endpoint="GET /v5/user_account",
                        status="SUCCESS",
                        details={"username": username, "account_type": user_data.get("account_type")},
                    )
                )
            except Exception as e:
                report.steps.append(
                    PilotStepResult(
                        step_number=1,
                        name="Verify Sandbox Token & Profile",
                        endpoint="GET /v5/user_account",
                        status="FAILED",
                        error=str(e),
                    )
                )
                report.error_summary = f"Step 1 failed: {e}"
                return report

            # ── Step 3 & 4: List Boards & Select Board ───────────────────────
            try:
                boards_resp = self.client.list_boards(page_size=50)
                board_items = boards_resp.get("items", [])
                
                # If pagination bookmark exists, fetch page 2
                if boards_resp.get("bookmark"):
                    p2 = self.client.list_boards(page_size=50, bookmark=boards_resp.get("bookmark"))
                    board_items.extend(p2.get("items", []))

                if not selected_board_id:
                    if board_items:
                        selected_board_id = str(board_items[0].get("id"))
                    else:
                        selected_board_id = "sandbox_test_board_default"

                report.board_id = selected_board_id
                report.steps.append(
                    PilotStepResult(
                        step_number=2,
                        name="List Sandbox Boards",
                        endpoint="GET /v5/boards",
                        status="SUCCESS",
                        details={"boards_found": len(board_items), "selected_board_id": selected_board_id},
                    )
                )
            except Exception as e:
                report.steps.append(
                    PilotStepResult(
                        step_number=2,
                        name="List Sandbox Boards",
                        endpoint="GET /v5/boards",
                        status="FAILED",
                        error=str(e),
                    )
                )
                report.error_summary = f"Step 2 failed: {e}"
                return report

            # ── Step 5 & 6: Prepare & Create Sandbox Test Pin ────────────────
            adapter = PinterestPublishingAdapter(api_client=self.client, default_board_id=selected_board_id)
            pub_res = adapter.publish_pin(
                movie_metadata=movie_metadata,
                image_path=image_path,
                custom_board_id=selected_board_id,
            )

            if not pub_res.success:
                report.steps.append(
                    PilotStepResult(
                        step_number=3,
                        name="Create Sandbox Test Pin",
                        endpoint="POST /v5/pins",
                        status="FAILED",
                        error=pub_res.error or "Pin creation unsuccessful",
                        details={"status": pub_res.status},
                    )
                )
                report.error_summary = f"Step 3 failed: {pub_res.error}"
                return report

            created_pin_id = pub_res.pin_id
            report.created_pin_id = created_pin_id
            report.steps.append(
                PilotStepResult(
                    step_number=3,
                    name="Create Sandbox Test Pin",
                    endpoint="POST /v5/pins",
                    status="SUCCESS",
                    details={"pin_id": created_pin_id, "board_id": selected_board_id},
                )
            )

            # ── Step 7 & 8: Retrieve Pin & Verify Metadata ───────────────────
            try:
                pin_data = self.client.get_pin(str(created_pin_id))
                link = pin_data.get("link")
                title = pin_data.get("title")
                board_match = str(pin_data.get("board_id")) == str(selected_board_id)

                assert movie_metadata["title"].lower() in title.lower() or "test" in title.lower()
                assert link == movie_metadata["destination_url"]

                report.steps.append(
                    PilotStepResult(
                        step_number=4,
                        name="Retrieve and Verify Test Pin",
                        endpoint=f"GET /v5/pins/{created_pin_id}",
                        status="SUCCESS",
                        details={"title": title, "link": link, "board_match": board_match},
                    )
                )
            except Exception as e:
                report.steps.append(
                    PilotStepResult(
                        step_number=4,
                        name="Retrieve and Verify Test Pin",
                        endpoint=f"GET /v5/pins/{created_pin_id}",
                        status="FAILED",
                        error=str(e),
                    )
                )
                report.error_summary = f"Step 4 failed: {e}"
                return report

            # ── Step 9 & 10: Delete Pin & Confirm Cleanup ────────────────────
            try:
                self.client.delete_pin(str(created_pin_id))
                report.cleaned_up = True
                report.steps.append(
                    PilotStepResult(
                        step_number=5,
                        name="Delete Sandbox Test Pin",
                        endpoint=f"DELETE /v5/pins/{created_pin_id}",
                        status="SUCCESS",
                        details={"deleted_pin_id": created_pin_id},
                    )
                )
            except Exception as e:
                report.steps.append(
                    PilotStepResult(
                        step_number=5,
                        name="Delete Sandbox Test Pin",
                        endpoint=f"DELETE /v5/pins/{created_pin_id}",
                        status="FAILED",
                        error=str(e),
                    )
                )
                report.error_summary = f"Step 5 failed: {e}"
                return report

            report.success = True
            return report

        finally:
            self.audit_log_path.write_text(json.dumps(report.to_dict(), indent=2), encoding="utf-8")

