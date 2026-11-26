"""Data models and enums for mock Pinterest automation."""

from __future__ import annotations

import uuid
from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum


class PinType(str, Enum):
    """Pinterest pin categorization types."""
    NOW_STREAMING = "NOW_STREAMING"
    OTT_RELEASE = "OTT_RELEASE"
    COMING_SOON = "COMING_SOON"
    MOVIE_DISCOVERY = "MOVIE_DISCOVERY"
    HIGHLY_RATED = "HIGHLY_RATED"
    THIS_WEEK_ON_OTT = "THIS_WEEK_ON_OTT"


class PinStatus(str, Enum):
    """Lifecycle status of a mock Pinterest pin."""
    PENDING = "PENDING"
    READY = "READY"
    PUBLISHING = "PUBLISHING"
    PUBLISHED = "PUBLISHED"
    FAILED = "FAILED"
    SKIPPED = "SKIPPED"
    UNCERTAIN = "UNCERTAIN"
    REVIEW = "REVIEW"


@dataclass
class MockMovie:
    """Mock movie entity for offline generation."""
    id: int
    title: str
    original_title: str | None = None
    original_language: str = "hi"
    release_date: str | None = None
    year: int | None = None
    genres: list[str] = field(default_factory=list)
    ott_platform: str | None = None
    ott_release_date: str | None = None
    vote_average: float = 7.5
    overview: str = ""

    def get_year(self) -> int:
        if self.year:
            return self.year
        if self.release_date and len(self.release_date) >= 4:
            try:
                return int(self.release_date[:4])
            except ValueError:
                pass
        return 2026


@dataclass
class MockPin:
    """Mock pin metadata, artwork details, and publication lifecycle state."""
    pin_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    movie_id: int = 0
    movie_title: str = ""
    pin_type: PinType = PinType.NOW_STREAMING
    template: str = "NOW_STREAMING"
    platform: str | None = None
    pin_title: str = ""
    pin_description: str = ""
    destination_url: str = ""
    image_path: str | None = None
    image_width: int = 1000
    image_height: int = 1500
    status: PinStatus = PinStatus.PENDING
    pinterest_pin_id: str | None = None
    pinterest_pin_url: str | None = None
    board_id: str = "mock_board_ott_releases"
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    generated_at: datetime | None = None
    published_at: datetime | None = None
    retry_count: int = 0
    last_error: str | None = None
    lease_id: str | None = None
    lease_expires_at: datetime | None = None
    is_uncertain: bool = False

    @property
    def idempotency_key(self) -> tuple[int, str, str | None]:
        """Unique compound key for duplicate prevention."""
        type_str = self.pin_type.value if hasattr(self.pin_type, "value") else str(self.pin_type)
        return (self.movie_id, str(type_str).replace("PinType.", "").upper(), self.platform)


@dataclass
class PublicationRecord:
    """Audit log of successful mock pin publications."""
    pin_id: str
    movie_id: int
    movie_title: str
    published_at_utc: datetime
    published_at_sgt: datetime
    sgt_date: str  # YYYY-MM-DD
    sgt_hour: int  # 0-23
    slot_hour: int = 0  # 0, 2, 4, ...
    pinterest_pin_id: str = ""

