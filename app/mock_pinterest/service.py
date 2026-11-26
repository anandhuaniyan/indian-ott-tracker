"""Master orchestration service for offline mock Pinterest automation with SQLite durability and concurrency protection."""

from __future__ import annotations

import logging
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from app.mock_pinterest.config import MockPinterestConfig, DEFAULT_CONFIG
from app.mock_pinterest.models import (
    MockMovie,
    MockPin,
    PinStatus,
    PinType,
    PublicationRecord,
)
from app.mock_pinterest.image_generator import MockPinImageGenerator
from app.mock_pinterest.duplicate_prevention import MockDuplicateDetector
from app.mock_pinterest.storage import MockPinterestStorage
from app.mock_pinterest.client import (
    MockPinterestClient,
    MockPinterestAPIError,
    MockPinterestTimeoutError,
)
from app.mock_pinterest.catalogue_exporter import AUTHORITATIVE_MAX_MANIFEST_AGE_HOURS
from app.mock_pinterest.scheduler import MockSingaporeScheduler, ScheduleDecision

logger = logging.getLogger(__name__)


# ── Built-in offline mock movie catalog (zero database / network required) ─────
DEFAULT_OFFLINE_CATALOG: list[MockMovie] = [
    MockMovie(1, "Manjummel Boys", "Manjummel Boys", "ml", "2024-02-22", 2024, ["Survival", "Thriller"], "Disney+ Hotstar", "2024-05-05", 8.4),
    MockMovie(2, "Aavesham", "Aavesham", "ml", "2024-04-11", 2024, ["Action", "Comedy"], "Prime Video", "2024-05-09", 8.0),
    MockMovie(3, "Bramayugam", "Bramayugam", "ml", "2024-02-15", 2024, ["Horror", "Mystery"], "SonyLIV", "2024-03-15", 8.1),
    MockMovie(4, "Kalki 2898 AD", "Kalki 2898 AD", "te", "2024-06-27", 2024, ["Sci-Fi", "Action"], "Netflix", "2024-08-22", 7.6),
    MockMovie(5, "Maharaja", "Maharaja", "ta", "2024-06-14", 2024, ["Action", "Thriller"], "Netflix", "2024-07-12", 8.5),
    MockMovie(6, "Premalu", "Premalu", "ml", "2024-02-09", 2024, ["Romance", "Comedy"], "Disney+ Hotstar", "2024-04-12", 7.9),
    MockMovie(7, "Jawan", "Jawan", "hi", "2023-09-07", 2023, ["Action", "Thriller"], "Netflix", "2023-11-02", 7.4),
    MockMovie(8, "Salaar", "Salaar: Part 1 - Ceasefire", "te", "2023-12-22", 2023, ["Action", "Drama"], "Netflix", "2024-01-20", 7.2),
    MockMovie(9, "Leo", "Leo: Bloody Sweet", "ta", "2023-10-19", 2023, ["Action", "Crime"], "Netflix", "2023-11-28", 7.5),
    MockMovie(10, "12th Fail", "12th Fail", "hi", "2023-10-27", 2023, ["Biography", "Drama"], "Disney+ Hotstar", "2023-12-29", 8.9),
    MockMovie(11, "Jigarthanda DoubleX", "Jigarthanda DoubleX", "ta", "2023-11-10", 2023, ["Action", "Comedy"], "Netflix", "2023-12-08", 8.2),
    MockMovie(12, "Animal", "Animal", "hi", "2023-12-01", 2023, ["Action", "Crime"], "Netflix", "2024-01-26", 6.8),
    MockMovie(13, "Kantara", "Kantara", "kn", "2022-09-30", 2022, ["Action", "Thriller"], "Prime Video", "2022-11-24", 8.3),
    MockMovie(14, "Vikram", "Vikram", "ta", "2022-06-03", 2022, ["Action", "Thriller"], "Disney+ Hotstar", "2022-07-08", 8.3),
    MockMovie(15, "Drishyam 2", "Drishyam 2", "hi", "2022-11-18", 2022, ["Crime", "Thriller"], "Prime Video", "2023-01-13", 8.2),
    MockMovie(16, "RRR", "RRR", "te", "2022-03-25", 2022, ["Action", "Drama"], "Netflix", "2022-05-20", 8.8),
    MockMovie(17, "K.G.F: Chapter 2", "KGF 2", "kn", "2022-04-14", 2022, ["Action", "Period"], "Prime Video", "2022-06-03", 8.3),
    MockMovie(18, "Stree 2", "Stree 2", "hi", "2024-08-15", 2024, ["Comedy", "Horror"], "Prime Video", "2024-10-10", 7.5),
    MockMovie(19, "GOAT", "The Greatest of All Time", "ta", "2024-09-05", 2024, ["Action", "Sci-Fi"], "Netflix", "2024-10-03", 6.9),
    MockMovie(20, "Devara: Part 1", "Devara: Part 1", "te", "2024-09-27", 2024, ["Action", "Drama"], "Netflix", "2024-11-08", 7.1),
    MockMovie(21, "Kishkindha Kaandam", "Kishkindha Kaandam", "ml", "2024-09-12", 2024, ["Mystery", "Thriller"], "Disney+ Hotstar", "2024-11-01", 8.3),
    MockMovie(22, "ARM", "Ajayante Randam Moshanam", "ml", "2024-09-12", 2024, ["Action", "Adventure"], "Disney+ Hotstar", "2024-11-08", 7.7),
    MockMovie(23, "Saripodhaa Sanivaaram", "Saripodhaa Sanivaaram", "te", "2024-08-29", 2024, ["Action", "Thriller"], "Netflix", "2024-09-26", 7.4),
    MockMovie(24, "Lubber Pandhu", "Lubber Pandhu", "ta", "2024-09-20", 2024, ["Sports", "Drama"], "Disney+ Hotstar", "2024-10-31", 8.4),
    MockMovie(25, "Meiyazhagan", "Meiyazhagan", "ta", "2024-09-27", 2024, ["Drama"], "Netflix", "2024-10-25", 8.6),
    MockMovie(26, "Vettaiyan", "Vettaiyan", "ta", "2024-10-10", 2024, ["Action", "Drama"], "Prime Video", "2024-11-08", 7.0),
    MockMovie(27, "Bougainvillea", "Bougainvillea", "ml", "2024-10-17", 2024, ["Psychological", "Thriller"], "SonyLIV", "2024-11-20", 7.3),
    MockMovie(28, "Amaran", "Amaran", "ta", "2024-10-31", 2024, ["Action", "Biography"], "Netflix", "2024-12-05", 8.5),
    MockMovie(29, "Lucky Baskhar", "Lucky Baskhar", "te", "2024-10-31", 2024, ["Crime", "Drama"], "Netflix", "2024-11-28", 8.1),
    MockMovie(30, "Bhool Bhulaiyaa 3", "Bhool Bhulaiyaa 3", "hi", "2024-11-01", 2024, ["Horror", "Comedy"], "Netflix", "2024-12-27", 6.8),
    MockMovie(31, "Singham Again", "Singham Again", "hi", "2024-11-01", 2024, ["Action"], "Prime Video", "2024-12-15", 6.2),
    MockMovie(32, "Pushpa 2: The Rule", "Pushpa 2", "te", "2024-12-05", 2024, ["Action", "Drama"], "Netflix", "2025-01-15", 8.7),
    MockMovie(33, "Thangalaan", "Thangalaan", "ta", "2024-08-15", 2024, ["Action", "Historical"], "Netflix", "2024-10-31", 7.2),
    MockMovie(34, "Vaazhai", "Vaazhai", "ta", "2024-08-23", 2024, ["Drama"], "Disney+ Hotstar", "2024-10-11", 8.4),
    MockMovie(35, "Raayan", "Raayan", "ta", "2024-07-26", 2024, ["Action", "Crime"], "Prime Video", "2024-08-23", 7.4),
    MockMovie(36, "Aadujeevitham", "The Goat Life", "ml", "2024-03-28", 2024, ["Survival", "Drama"], "Netflix", "2024-07-19", 8.2),
    MockMovie(37, "Varshangalkku Shesham", "Varshangalkku Shesham", "ml", "2024-04-11", 2024, ["Comedy", "Drama"], "SonyLIV", "2024-06-07", 7.3),
    MockMovie(38, "Turbo", "Turbo", "ml", "2024-05-23", 2024, ["Action", "Comedy"], "SonyLIV", "2024-08-09", 6.8),
    MockMovie(39, "Ullozhukku", "Undercurrent", "ml", "2024-06-21", 2024, ["Drama"], "Prime Video", "2024-08-02", 8.1),
    MockMovie(40, "Golam", "Golam", "ml", "2024-06-07", 2024, ["Mystery", "Thriller"], "Prime Video", "2024-07-25", 7.5),
    MockMovie(41, "Kanguva", "Kanguva", "ta", "2024-11-14", 2024, ["Action", "Fantasy"], "Prime Video", "2024-12-08", 6.0),
    MockMovie(42, "Viduthalai Part 2", "Viduthalai 2", "ta", "2024-12-20", 2024, ["Period", "Drama"], "ZEE5", "2025-01-20", 8.5),
    MockMovie(43, "Game Changer", "Game Changer", "te", "2025-01-10", 2025, ["Action", "Political"], "Prime Video", "2025-02-15", 7.5),
    MockMovie(44, "Daaku Maharaaj", "Daaku Maharaaj", "te", "2025-01-12", 2025, ["Action", "Drama"], "Netflix", "2025-02-20", 7.0),
    MockMovie(45, "Sankranthiki Vasthunam", "Sankranthiki Vasthunam", "te", "2025-01-14", 2025, ["Action", "Comedy"], "ZEE5", "2025-02-18", 7.2),
    MockMovie(46, "Baby John", "Baby John", "hi", "2024-12-25", 2024, ["Action", "Thriller"], "JioCinema", "2025-02-10", 6.9),
    MockMovie(47, "Chhaava", "Chhaava", "hi", "2025-02-14", 2025, ["Historical", "Action"], "Netflix", "2025-04-10", 8.3),
    MockMovie(48, "Sikandar", "Sikandar", "hi", "2025-03-30", 2025, ["Action"], "Netflix", "2025-05-15", 7.1),
    MockMovie(49, "Loveyapa", "Loveyapa", "hi", "2025-02-07", 2025, ["Romance"], "Prime Video", "2025-03-25", 6.5),
    MockMovie(50, "Baghawat", "Baghawat", "hi", "2025-04-18", 2025, ["Action"], "ZEE5", "2025-06-01", 7.0),
]


class _ReadyQueueProxy:
    """Proxy object providing backwards-compatible list-like access to SQLite READY queue."""

    def __init__(self, storage: MockPinterestStorage) -> None:
        self._storage = storage

    def pop(self, index: int = 0) -> MockPin:
        pins = self._storage.get_pins_by_status(PinStatus.READY, limit=100)
        if not pins or index >= len(pins):
            raise IndexError("pop from empty list")
        target = pins[index]
        # Mark as SKIPPED so it leaves READY queue
        with self._storage.transaction() as conn:
            conn.execute("UPDATE pins SET status = 'SKIPPED' WHERE pin_id = ?;", (target.pin_id,))
        return target

    def __len__(self) -> int:
        return self._storage.count_by_status(PinStatus.READY)

    def __bool__(self) -> bool:
        return len(self) > 0

    def __getitem__(self, index: int) -> MockPin:
        pins = self._storage.get_pins_by_status(PinStatus.READY, limit=100)
        return pins[index]

    def __iter__(self):
        pins = self._storage.get_pins_by_status(PinStatus.READY, limit=100)
        return iter(pins)


class MockPinterestAutomationService:
    """Offline mock Pinterest publishing pipeline with SQLite durability and concurrency protection.
    
    Coordinates:
    - 1000x1500 mock image creation using Pillow
    - 20-image generation batches with distributed batch lock
    - Automatic pool refill whenever READY images drop below 8
    - Persistent duplicate prevention across application restarts
    - Atomic pin claiming with worker leases (no double publishing)
    - Crash recovery protecting against duplicate uncertain publishing
    - Singapore Time 2-hour publication cadence
    - 12 publications/day hard ceiling surviving restarts
    - Mock API retry & failure handling
    """

    def __init__(
        self,
        config: MockPinterestConfig = DEFAULT_CONFIG,
        storage: MockPinterestStorage | None = None,
        client: MockPinterestClient | None = None,
        image_generator: MockPinImageGenerator | None = None,
        duplicate_detector: MockDuplicateDetector | None = None,
        scheduler: MockSingaporeScheduler | None = None,
        catalog: list[MockMovie] | None = None,
        worker_id: str | None = None,
        manifest_path: Path | str | None = None,
        max_manifest_age_hours: int = AUTHORITATIVE_MAX_MANIFEST_AGE_HOURS,
    ) -> None:
        self.config = config
        self.worker_id = worker_id or f"worker_{uuid.uuid4().hex[:8]}"
        self.storage = storage or MockPinterestStorage(config.db_path)
        self.manifest_path = Path(manifest_path) if manifest_path else None
        self.max_manifest_age_hours = max_manifest_age_hours

        self.client = client or MockPinterestClient(
            timeout_seconds=config.api_timeout_seconds,
            max_retries=config.api_max_retries,
            retry_delay_seconds=config.api_retry_backoff,
        )
        self.image_generator = image_generator or MockPinImageGenerator(config)
        self.duplicate_detector = duplicate_detector or MockDuplicateDetector(storage=self.storage)
        self.scheduler = scheduler or MockSingaporeScheduler(
            max_daily_publications=config.max_publications_per_day,
            max_slot_publications=getattr(config, "max_publications_per_slot", 20),
            interval_hours=config.publication_interval_hours,
            storage=self.storage,
        )
        self.catalog = list(catalog if catalog is not None else DEFAULT_OFFLINE_CATALOG)

        # Backwards-compatible queue proxy
        self.ready_queue = _ReadyQueueProxy(self.storage)

        # Pointer for rotating through catalog movies
        self._catalog_cursor = 0

        # Perform crash and lease recovery on startup
        self.recover_crashes_and_leases()

    @property
    def published_pins(self) -> list[MockPin]:
        """Fetch all PUBLISHED pins from SQLite."""
        return self.storage.get_pins_by_status(PinStatus.PUBLISHED)

    @property
    def failed_pins(self) -> list[MockPin]:
        """Fetch all FAILED pins from SQLite."""
        return self.storage.get_pins_by_status(PinStatus.FAILED)

    @property
    def uncertain_pins(self) -> list[MockPin]:
        """Fetch all UNCERTAIN pins from SQLite."""
        return self.storage.get_pins_by_status(PinStatus.UNCERTAIN)

    @property
    def audit_records(self) -> list[PublicationRecord]:
        """Fetch publication audit history from SQLite."""
        return self.storage.get_all_publication_records()

    def get_ready_count(self) -> int:
        """Count of pins currently READY in SQLite."""
        return self.storage.count_by_status(PinStatus.READY)

    def get_published_count(self) -> int:
        """Total pins PUBLISHED in SQLite."""
        return self.storage.count_by_status(PinStatus.PUBLISHED)

    def get_failed_count(self) -> int:
        """Total pins FAILED in SQLite."""
        return self.storage.count_by_status(PinStatus.FAILED)

    def get_uncertain_count(self) -> int:
        """Total pins in UNCERTAIN status in SQLite."""
        return self.storage.count_by_status(PinStatus.UNCERTAIN)

    # ── Startup & Crash Recovery ─────────────────────────────────────────────

    def recover_crashes_and_leases(self) -> list[str]:
        """Recover from previous process crashes and clean up expired leases.
        
        CRITICAL CONSTRAINT: Do not automatically retry an uncertain publication
        if doing so could create a duplicate.
        Any pin stuck in PUBLISHING with an expired lease is marked UNCERTAIN
        and is NOT returned to the READY pool.
        """
        recovered_ids = self.storage.recover_expired_leases()
        if recovered_ids:
            logger.warning(
                "Worker %s recovered %d crashed publishing pins: %s",
                self.worker_id,
                len(recovered_ids),
                recovered_ids,
            )
        # Release any abandoned generation lock held by this worker_id
        self.storage.release_lock("batch_generation", self.worker_id)
        return recovered_ids

    # ── Content & Batch Generation ───────────────────────────────────────────

    def _determine_pin_type(self, movie: MockMovie) -> PinType:
        """Determine pin type based on mock movie attributes."""
        if movie.ott_platform and movie.vote_average >= 8.0:
            return PinType.NOW_STREAMING
        elif movie.ott_platform:
            return PinType.OTT_RELEASE
        elif movie.vote_average >= 7.8:
            return PinType.HIGHLY_RATED
        else:
            return PinType.MOVIE_DISCOVERY

    def _generate_pin_texts(self, movie: MockMovie, pin_type: PinType) -> tuple[str, str, str]:
        """Generate pin title, description, and destination URL."""
        year = movie.get_year()
        has_rating = movie.vote_average is not None and movie.vote_average > 0.0

        if pin_type == PinType.NOW_STREAMING:
            title = f"{movie.title} ({year}) — Streaming on {movie.ott_platform or 'OTT'}"
        elif pin_type == PinType.HIGHLY_RATED:
            rating_snippet = f"★ {movie.vote_average:.1f}/10" if has_rating else "Acclaimed Cinema"
            title = f"{movie.title} ({year}) — Top Rated {rating_snippet}"
        elif pin_type == PinType.OTT_RELEASE:
            title = f"{movie.title} OTT Release Date & Platform Details"
        elif pin_type == PinType.THIS_WEEK_ON_OTT:
            title = f"{movie.title} ({year}) — Streaming This Week"
        elif pin_type == PinType.COMING_SOON:
            title = f"{movie.title} ({year}) — Coming Soon to OTT"
        else:
            title = f"{movie.title} ({year}) — Watch Online on OTTTracker"

        platform_str = f" on {movie.ott_platform}" if movie.ott_platform else ""
        rating_desc = f"Rated {movie.vote_average:.1f}/10. " if has_rating else ""
        desc = (
            f"Watch {movie.title} ({year}){platform_str}. "
            f"{rating_desc}"
            f"Find official OTT release dates, platforms, and streaming links on OTTTracker."
        )
        url = f"https://otttracker.in/movies/{movie.id}?pin_type={pin_type.value.lower()}"
        return title, desc, url

    def ingest_verified_records(
        self,
        records: list[Any],
        artwork_images: dict[int, Any] | None = None,
    ) -> list[MockPin]:
        """Ingest verified OTTTracker movie metadata records into the SQLite queue with full durability."""
        from app.mock_pinterest.metadata_adapter import ReleaseStatus, VerifiedMovieMetadata

        acquired = self.storage.acquire_lock(
            lock_name="batch_generation",
            holder_id=self.worker_id,
            timeout_seconds=self.config.generation_lock_timeout_seconds,
        )
        if not acquired:
            logger.warning("Worker %s: Lock busy during verified record ingestion.", self.worker_id)
            return []

        try:
            generated_pins: list[MockPin] = []
            for rec in records:
                if not isinstance(rec, VerifiedMovieMetadata):
                    continue

                pin_type = rec.determine_pin_type()
                if self.duplicate_detector.is_duplicate(rec.movie_id, pin_type, rec.streaming_platform, rec.destination_url):
                    logger.info("Skipping duplicate verified movie %d (%s)", rec.movie_id, rec.official_title)
                    continue

                movie = rec.to_mock_movie()
                art_img = (artwork_images or {}).get(rec.movie_id)

                image_path, width, height = self.image_generator.generate(
                    movie=movie,
                    pin_type=pin_type,
                    artwork_image=art_img,
                )

                # Accurate pin copy based on verified status
                if rec.release_status == ReleaseStatus.STREAMING_NOW:
                    p_title = f"{rec.official_title} ({rec.release_year}) — Now Streaming on {rec.streaming_platform}"
                elif rec.release_status == ReleaseStatus.CONFIRMED_UPCOMING:
                    date_phrase = f" on {rec.ott_release_date.strftime('%B %d, %Y')}" if rec.ott_release_date else ""
                    p_title = f"{rec.official_title} ({rec.release_year}) — Coming to {rec.streaming_platform}{date_phrase}"
                elif rec.release_status == ReleaseStatus.ANNOUNCED:
                    p_title = f"{rec.official_title} ({rec.release_year}) — Announced for {rec.streaming_platform}"
                else:
                    p_title = f"{rec.official_title} ({rec.release_year}) — OTT Release Details"

                rating_str = f"Rated {rec.imdb_rating:.1f}/10. " if rec.imdb_rating else ""
                p_desc = (
                    f"Watch {rec.official_title} ({rec.release_year}) on {rec.streaming_platform}. "
                    f"{rating_str}"
                    f"Official details and streaming links verified on OTTTracker."
                )

                pin = MockPin(
                    movie_id=rec.movie_id,
                    movie_title=rec.official_title,
                    pin_type=pin_type,
                    template=pin_type.value,
                    platform=rec.streaming_platform,
                    pin_title=p_title,
                    pin_description=p_desc,
                    destination_url=rec.destination_url,
                    image_path=image_path,
                    image_width=width,
                    image_height=height,
                    status=PinStatus.READY,
                    board_id=self.config.default_board_id,
                    generated_at=datetime.now(timezone.utc),
                )

                if not self.duplicate_detector.register(pin):
                    continue

                generated_pins.append(pin)

            if generated_pins:
                self.storage.save_pins_batch(generated_pins)
                logger.info("Ingested %d verified pins into SQLite queue.", len(generated_pins))

            return generated_pins
        finally:
            self.storage.release_lock("batch_generation", self.worker_id)

    def generate_batch(self, batch_size: int | None = None) -> list[MockPin]:
        """Generate a batch of mock pins with single-active-batch concurrency locking.
        
        Applies:
        - Distributed SQLite lock to prevent simultaneous generation
        - 1000x1500 mock image rendering
        - Persistent duplicate prevention checks
        - Atomic write to SQLite storage
        """
        target_size = batch_size or self.config.batch_size

        # Concurrency protection: Single active generation batch
        acquired = self.storage.acquire_lock(
            lock_name="batch_generation",
            holder_id=self.worker_id,
            timeout_seconds=self.config.generation_lock_timeout_seconds,
        )
        if not acquired:
            logger.warning("Worker %s: Another worker holds batch generation lock. Skipping.", self.worker_id)
            return []

        try:
            generated_pins: list[MockPin] = []
            catalog_len = len(self.catalog)
            attempts = 0
            max_attempts = catalog_len * 10

            while len(generated_pins) < target_size and attempts < max_attempts:
                movie = self.catalog[self._catalog_cursor % catalog_len]
                self._catalog_cursor += 1
                attempts += 1

                primary_type = self._determine_pin_type(movie)
                candidate_types = [
                    primary_type,
                    PinType.NOW_STREAMING,
                    PinType.OTT_RELEASE,
                    PinType.HIGHLY_RATED,
                    PinType.THIS_WEEK_ON_OTT,
                    PinType.MOVIE_DISCOVERY,
                    PinType.COMING_SOON,
                ]

                selected_type: PinType | None = None
                selected_url: str | None = None
                platform = movie.ott_platform

                for pt in candidate_types:
                    test_url = f"https://otttracker.in/movies/{movie.id}?pin_type={pt.value.lower()}"
                    if not self.duplicate_detector.is_duplicate(movie.id, pt, platform, test_url):
                        selected_type = pt
                        selected_url = test_url
                        break

                if not selected_type or not selected_url:
                    continue

                pin_type = selected_type
                title, desc, dest_url = self._generate_pin_texts(movie, pin_type)

                # Generate 1000x1500 mock image
                image_path, width, height = self.image_generator.generate(
                    movie=movie,
                    pin_type=pin_type,
                )

                pin = MockPin(
                    movie_id=movie.id,
                    movie_title=movie.title,
                    pin_type=pin_type,
                    template=pin_type.value,
                    platform=platform,
                    pin_title=title,
                    pin_description=desc,
                    destination_url=dest_url,
                    image_path=image_path,
                    image_width=width,
                    image_height=height,
                    status=PinStatus.READY,
                    board_id=self.config.default_board_id,
                    generated_at=datetime.now(timezone.utc),
                )

                registered = self.duplicate_detector.register(pin)
                if not registered:
                    continue

                generated_pins.append(pin)

            # Persist batch atomically into SQLite
            self.storage.save_pins_batch(generated_pins)

            logger.info(
                "Worker %s generated batch of %d mock pins. Total READY in SQLite: %d",
                self.worker_id,
                len(generated_pins),
                self.get_ready_count(),
            )
            return generated_pins

        finally:
            self.storage.release_lock("batch_generation", self.worker_id)

    def check_and_refill_queue(self, force: bool = False, current_time: datetime | None = None) -> int:
        """Check if READY pool is below 8 in SQLite; refill with 20 images if needed."""
        if self.manifest_path is not None:
            from app.mock_pinterest.catalogue_exporter import SafeCatalogueExportAdapter
            is_fresh, freshness_reason = SafeCatalogueExportAdapter.check_manifest_freshness(
                self.manifest_path,
                max_age_hours=self.max_manifest_age_hours,
                current_time=current_time,
            )
            if not is_fresh:
                logger.warning("Queue refill paused: %s", freshness_reason)
                return 0

        ready_count = self.get_ready_count()
        if force or ready_count < self.config.refill_threshold:
            logger.info(
                "Worker %s: READY queue count (%d) below threshold (%d). Triggering batch refill (+%d)...",
                self.worker_id,
                ready_count,
                self.config.refill_threshold,
                self.config.batch_size,
            )
            new_pins = self.generate_batch(self.config.batch_size)
            return len(new_pins)
        return 0

    # ── Atomic Publication with Worker Leases ────────────────────────────────

    def publish_scheduled_slot(
        self,
        current_time_utc: datetime | None = None,
        auto_refill: bool = True,
    ) -> tuple[bool, MockPin | None, str]:
        """Simulate publishing a pin in the current 2-hour Singapore Time slot.
        
        Enforces:
        - Auto-refill when ready count < 8 in SQLite
        - SGT 2-hour cadence
        - Maximum 12 publications per SGT day surviving restarts
        - No catch-up publishing bursts
        - Atomic pin claiming with worker lease
        - Crash safety: uncertain publications are NEVER retried
        - Manifest freshness: pauses publishing if active manifest is expired or unavailable
        """
        # Guard: Check manifest freshness before any publishing attempt
        if self.manifest_path is not None:
            from app.mock_pinterest.catalogue_exporter import SafeCatalogueExportAdapter
            is_fresh, freshness_reason = SafeCatalogueExportAdapter.check_manifest_freshness(
                self.manifest_path,
                max_age_hours=self.max_manifest_age_hours,
                current_time=current_time_utc,
            )
            if not is_fresh:
                logger.warning("Worker %s: Publication paused due to manifest issue: %s", self.worker_id, freshness_reason)
                return False, None, f"PAUSED: {freshness_reason}"
        if auto_refill:
            self.check_and_refill_queue(current_time=current_time_utc)

        # Check schedule eligibility
        decision = self.scheduler.check_eligibility(current_time_utc)
        if not decision.can_publish:
            logger.info("Worker %s schedule rejection: %s", self.worker_id, decision.reason)
            return False, None, decision.reason

        # Concurrency protection: Atomically claim next READY pin with lease
        pin = self.storage.claim_next_ready_pin(
            worker_id=self.worker_id,
            lease_duration_seconds=self.config.lease_duration_seconds,
        )
        if pin is None:
            return False, None, "Ready queue is empty"

        # Dispatch via mock client with retry handling
        def _api_call():
            return self.client.create_pin(
                board_id=pin.board_id,
                title=pin.pin_title,
                description=pin.pin_description,
                link=pin.destination_url,
                image_path=pin.image_path or "",
                alt_text=f"OTTTracker pin for {pin.movie_title}",
            )

        success, response, error_msg = self.client.execute_with_retry(_api_call)

        pub_utc = current_time_utc or datetime.now(timezone.utc)
        pub_sgt = self.scheduler.to_sgt(pub_utc)

        if success and response:
            pinterest_pin_id = response.get("id") or f"mock_pin_{uuid.uuid4().hex[:10]}"
            pinterest_pin_url = response.get("url") or f"https://pinterest.com/pin/{pinterest_pin_id}/"

            # Atomically finalize success in SQLite
            self.storage.finalize_publication_success(
                pin_id=pin.pin_id,
                worker_id=self.worker_id,
                pinterest_pin_id=pinterest_pin_id,
                pinterest_pin_url=pinterest_pin_url,
                pub_utc=pub_utc,
                pub_sgt=pub_sgt,
                sgt_date=decision.sgt_date,
                sgt_hour=pub_sgt.hour,
                slot_hour=decision.slot_hour,
            )

            # Record in scheduler
            self.scheduler.record_publication(pub_sgt)

            # Update pin object in-memory
            pin.status = PinStatus.PUBLISHED
            pin.pinterest_pin_id = pinterest_pin_id
            pin.pinterest_pin_url = pinterest_pin_url
            pin.published_at = pub_utc
            pin.last_error = None

            # Post-publish refill check
            if auto_refill and self.get_ready_count() < self.config.refill_threshold:
                self.check_and_refill_queue()

            logger.info("Worker %s successfully published pin %s", self.worker_id, pinterest_pin_id)
            return True, pin, f"Successfully published pin {pinterest_pin_id}"

        else:
            # Check for uncertain publication state
            # If timeout occurred, the request may have reached Pinterest!
            is_timeout = (error_msg and "timeout" in error_msg.lower())
            is_uncertain = bool(is_timeout)

            self.storage.finalize_publication_failure(
                pin_id=pin.pin_id,
                worker_id=self.worker_id,
                error_message=error_msg or "Unknown error",
                is_uncertain=is_uncertain,
            )

            pin.status = PinStatus.UNCERTAIN if is_uncertain else PinStatus.FAILED
            pin.is_uncertain = is_uncertain
            pin.last_error = error_msg
            pin.retry_count += 1

            logger.error(
                "Worker %s failed to publish pin %s (uncertain=%s): %s",
                self.worker_id,
                pin.pin_id,
                is_uncertain,
                error_msg,
            )
            return False, pin, f"Mock API failure: {error_msg}"
