"""Singapore Time (UTC+8) scheduler with 2-hour cadence (up to 20 pins/slot) and 240 pins/day cap."""

from __future__ import annotations

import logging
from dataclasses import dataclass, field
from datetime import date, datetime, timedelta, timezone

from typing import TYPE_CHECKING, Any

from app.mock_pinterest.config import SINGAPORE_TZ, DEFAULT_CONFIG

if TYPE_CHECKING:
    from app.mock_pinterest.storage import MockPinterestStorage

logger = logging.getLogger(__name__)


@dataclass
class ScheduleDecision:
    """Outcome of a schedule eligibility check."""
    can_publish: bool
    reason: str
    sgt_datetime: datetime
    sgt_date: str
    slot_hour: int
    daily_count: int
    max_daily: int


class MockSingaporeScheduler:
    """Manages the 2-hour publication cadence in Singapore Time (SGT, UTC+8)
    with capacity for up to 20 successful publications per 2-hour slot (240 pins/day).
    Can be backed by persistent SQLite storage.
    """

    def __init__(
        self,
        max_daily_publications: int = 240,
        max_slot_publications: int = 20,
        interval_hours: int = 2,
        storage: MockPinterestStorage | None = None,
    ) -> None:
        self.max_daily_publications = max_daily_publications
        self.max_slot_publications = max_slot_publications
        self.interval_hours = interval_hours
        self.storage = storage
        
        # Track publication timestamps in SGT
        self.publication_history_sgt: list[datetime] = []
        
        # Set of (sgt_date_str, slot_hour) that have reached max_slot_publications
        self._filled_slots: set[tuple[str, int]] = set()

        # Mapping from (sgt_date_str, slot_hour) -> count of successful publications in slot
        self._slot_counts: dict[tuple[str, int], int] = {}
        
        # Mapping from sgt_date_str -> count of successful publications
        self._daily_counts: dict[str, int] = {}

    @staticmethod
    def to_sgt(dt: datetime | None = None) -> datetime:
        """Convert a datetime (or current UTC) to Singapore Time (UTC+8)."""
        if dt is None:
            dt = datetime.now(timezone.utc)
        elif dt.tzinfo is None:
            # If naive, assume UTC
            dt = dt.replace(tzinfo=timezone.utc)
        return dt.astimezone(SINGAPORE_TZ)

    def get_slot_hour(self, sgt_dt: datetime) -> int:
        """Calculate the 2-hour slot bucket (0, 2, 4, 6, 8, 10, 12, 14, 16, 18, 20, 22)."""
        return (sgt_dt.hour // self.interval_hours) * self.interval_hours

    def get_daily_count(self, sgt_date_str: str) -> int:
        """Get the number of successful publications for a given SGT date."""
        if self.storage:
            return self.storage.get_daily_publication_count(sgt_date_str)
        return self._daily_counts.get(sgt_date_str, 0)

    def get_slot_count(self, sgt_date_str: str, slot_hour: int) -> int:
        """Get the number of successful publications for a given SGT date and 2-hour slot."""
        if self.storage and hasattr(self.storage, "get_slot_publication_count"):
            return self.storage.get_slot_publication_count(sgt_date_str, slot_hour)
        return self._slot_counts.get((sgt_date_str, slot_hour), 0)

    def is_slot_filled(self, sgt_date_str: str, slot_hour: int) -> bool:
        """Check if slot has reached its maximum publication capacity."""
        if (sgt_date_str, slot_hour) in self._filled_slots:
            return True
        return self.get_slot_count(sgt_date_str, slot_hour) >= self.max_slot_publications

    def get_last_publication(self) -> datetime | None:
        """Get last successful publication in SGT."""
        if self.publication_history_sgt:
            return self.publication_history_sgt[-1]
        if self.storage:
            return self.storage.get_last_publication_sgt()
        return None

    def check_eligibility(self, current_dt_utc: datetime | None = None) -> ScheduleDecision:
        """Check if the scheduler permits a publication at the given time.
        
        Evaluates:
        1. Daily cap (maximum 240 publications per Singapore calendar day).
        2. Slot availability (up to 20 publications per 2-hour SGT window).
        """
        sgt_dt = self.to_sgt(current_dt_utc)
        sgt_date_str = sgt_dt.strftime("%Y-%m-%d")
        slot_hour = self.get_slot_hour(sgt_dt)
        current_daily_count = self.get_daily_count(sgt_date_str)
        current_slot_count = self.get_slot_count(sgt_date_str, slot_hour)

        # Check 1: Daily limit of max_daily_publications
        if current_daily_count >= self.max_daily_publications:
            reason = (
                f"Daily cap reached: {current_daily_count}/{self.max_daily_publications} "
                f"publications for SGT date {sgt_date_str}"
            )
            return ScheduleDecision(
                can_publish=False,
                reason=reason,
                sgt_datetime=sgt_dt,
                sgt_date=sgt_date_str,
                slot_hour=slot_hour,
                daily_count=current_daily_count,
                max_daily=self.max_daily_publications,
            )

        # Check 2: 2-hour slot capacity (up to 20 pins)
        if current_slot_count >= self.max_slot_publications or (sgt_date_str, slot_hour) in self._filled_slots:
            reason = (
                f"2-hour slot capacity reached ({current_slot_count}/{self.max_slot_publications}): "
                f"SGT date {sgt_date_str}, slot {slot_hour:02d}:00-{(slot_hour + self.interval_hours):02d}:00"
            )
            return ScheduleDecision(
                can_publish=False,
                reason=reason,
                sgt_datetime=sgt_dt,
                sgt_date=sgt_date_str,
                slot_hour=slot_hour,
                daily_count=current_daily_count,
                max_daily=self.max_daily_publications,
            )

        # Check 3: If single-pin-per-slot mode is explicitly configured (max_slot_publications == 1)
        if self.max_slot_publications == 1:
            last_pub = self.get_last_publication()
            if last_pub:
                elapsed = sgt_dt - last_pub
                min_elapsed = timedelta(hours=self.interval_hours)
                if elapsed < min_elapsed:
                    reason = (
                        f"Publication interval violation: {elapsed.total_seconds() / 3600:.1f}h elapsed, "
                        f"required >= {self.interval_hours}h"
                    )
                    return ScheduleDecision(
                        can_publish=False,
                        reason=reason,
                        sgt_datetime=sgt_dt,
                        sgt_date=sgt_date_str,
                        slot_hour=slot_hour,
                        daily_count=current_daily_count,
                        max_daily=self.max_daily_publications,
                    )

        return ScheduleDecision(
            can_publish=True,
            reason="Eligible for publication in 2-hour SGT slot",
            sgt_datetime=sgt_dt,
            sgt_date=sgt_date_str,
            slot_hour=slot_hour,
            daily_count=current_daily_count,
            max_daily=self.max_daily_publications,
        )

    def record_publication(self, sgt_dt: datetime) -> None:
        """Record a successful publication in the scheduler."""
        sgt_date_str = sgt_dt.strftime("%Y-%m-%d")
        slot_hour = self.get_slot_hour(sgt_dt)
        slot_key = (sgt_date_str, slot_hour)

        self._slot_counts[slot_key] = self._slot_counts.get(slot_key, 0) + 1
        if self._slot_counts[slot_key] >= self.max_slot_publications:
            self._filled_slots.add(slot_key)
        self.publication_history_sgt.append(sgt_dt)
        self._daily_counts[sgt_date_str] = self._daily_counts.get(sgt_date_str, 0) + 1

        logger.info(
            "Recorded publication: SGT %s (slot %02d:00 [%d/%d]), daily total: %d/%d",
            sgt_dt.isoformat(),
            slot_hour,
            self._slot_counts[slot_key],
            self.max_slot_publications,
            self._daily_counts[sgt_date_str],
            self.max_daily_publications,
        )

    def reset(self) -> None:
        """Reset all scheduler state."""
        self.publication_history_sgt.clear()
        self._filled_slots.clear()
        self._slot_counts.clear()
        self._daily_counts.clear()


