"""Duplicate prevention mechanism for mock Pinterest automation."""

from __future__ import annotations

import logging
from typing import TYPE_CHECKING, Any, Set, Tuple

from app.mock_pinterest.models import MockPin, PinStatus

if TYPE_CHECKING:
    from app.mock_pinterest.storage import MockPinterestStorage

logger = logging.getLogger(__name__)


class MockDuplicateDetector:
    """Detects and prevents duplicate pin generation and publication.
    
    Uses compound key: (movie_id, pin_type, platform).
    Mirrors database UniqueConstraint('movie_id', 'pin_type', 'platform', name='uq_pinterest_pin_idempotency').
    Can be backed by persistent SQLite storage.
    """

    def __init__(self, storage: MockPinterestStorage | None = None) -> None:
        self.storage = storage
        # In-memory fast cache
        self._keys: Set[Tuple[int, str, str | None]] = set()
        self._destination_urls: Set[str] = set()

    def make_key(self, movie_id: int, pin_type: Any, platform: str | None) -> Tuple[int, str, str | None]:
        """Normalize compound idempotency key."""
        type_val = pin_type.value if hasattr(pin_type, "value") else str(pin_type)
        norm_type = str(type_val).replace("PinType.", "").strip().upper()
        norm_plat = platform.strip().lower() if platform else None
        return (movie_id, norm_type, norm_plat)

    def is_duplicate(
        self,
        movie_id: int,
        pin_type: Any,
        platform: str | None = None,
        destination_url: str | None = None,
    ) -> bool:
        """Check whether a candidate pin would be a duplicate."""
        key = self.make_key(movie_id, pin_type, platform)
        if key in self._keys:
            return True
        if destination_url and destination_url in self._destination_urls:
            return True
        if self.storage:
            return self.storage.is_duplicate(movie_id, pin_type, platform, destination_url)
        return False

    def register(self, pin: MockPin) -> bool:
        """Register a new pin. Returns False if already registered (duplicate)."""
        key = self.make_key(pin.movie_id, pin.pin_type, pin.platform)
        if self.is_duplicate(pin.movie_id, pin.pin_type, pin.platform, pin.destination_url):
            logger.warning(
                "Duplicate detected: movie_id=%s, type=%s, platform=%s",
                pin.movie_id,
                pin.pin_type,
                pin.platform,
            )
            return False

        self._keys.add(key)
        if pin.destination_url:
            self._destination_urls.add(pin.destination_url)

        if self.storage:
            self.storage.register_duplicate(pin)

        return True

    def unregister(self, pin: MockPin) -> None:
        """Remove a pin from the registry (e.g. if generation aborted before storage)."""
        key = self.make_key(pin.movie_id, pin.pin_type, pin.platform)
        self._keys.discard(key)
        if pin.destination_url:
            self._destination_urls.discard(pin.destination_url)

    def total_registered(self) -> int:
        """Return total unique registered keys."""
        return len(self._keys)

    def clear(self) -> None:
        """Clear all registered duplicate keys."""
        self._keys.clear()
        self._destination_urls.clear()
