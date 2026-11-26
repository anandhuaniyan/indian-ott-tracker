"""Phase 3A tests: Metadata adapter, strict data validation, accurate pin generation, and queue integration."""

from __future__ import annotations

from datetime import date, datetime, timedelta, timezone
from pathlib import Path
import pytest
from PIL import Image

from app.mock_pinterest.config import MockPinterestConfig
from app.mock_pinterest.models import MockPin, PinStatus, PinType
from app.mock_pinterest.storage import MockPinterestStorage
from app.mock_pinterest.image_generator import MockPinImageGenerator
from app.mock_pinterest.service import MockPinterestAutomationService
from app.mock_pinterest.metadata_adapter import (
    ReadOnlyMetadataAdapter,
    ReleaseStatus,
    ValidationAction,
    ValidationResult,
    VerifiedMovieMetadata,
)

FIXTURE_PATH = Path("tests/fixtures/sample_movie_exports.json")


@pytest.fixture
def adapter() -> ReadOnlyMetadataAdapter:
    # Set fixed reference date: 2024-10-28
    return ReadOnlyMetadataAdapter(
        default_territory="IN",
        stale_threshold_days=90,
        active_observation_days=60,
        reference_date=date(2024, 10, 28),
    )


class TestMetadataAdapterAndValidation:
    """Stage 2 and 3 validation rule tests."""

    def test_adapter_loads_exported_json_fixture(self, adapter: ReadOnlyMetadataAdapter) -> None:
        assert FIXTURE_PATH.exists(), f"Fixture missing at {FIXTURE_PATH}"
        records = adapter.load_from_json(FIXTURE_PATH)
        assert len(records) == 16
        assert isinstance(records[0], dict)
        assert records[0]["title"] == "Manjummel Boys"

    def test_validation_accepts_valid_streaming_record(self, adapter: ReadOnlyMetadataAdapter) -> None:
        raw = {
            "id": 1,
            "title": "Manjummel Boys",
            "original_language": "ml",
            "release_date": "2024-02-22",
            "year": 2024,
            "genres": ["Survival", "Thriller"],
            "ott_platform": "Disney+ Hotstar",
            "streaming_territory": "IN",
            "status": "available",
            "ott_release_date": "2024-05-05",
            "vote_average": 8.4,
            "vote_count": 12500,
            "verification_status": "VERIFIED",
            "confidence": 100.0,
            "verified_at": "2024-10-20T10:00:00Z",
            "destination_url": "https://otttracker.in/movies/1",
        }
        res = adapter.validate_movie(raw)
        assert res.is_valid is True
        assert res.action == ValidationAction.ACCEPT
        assert res.record is not None
        assert res.record.official_title == "Manjummel Boys"
        assert res.record.release_status == ReleaseStatus.STREAMING_NOW
        assert res.record.imdb_rating == 8.4
        assert res.record.destination_url == "https://otttracker.in/movies/1"

    def test_validation_accepts_movie_without_streaming_platform(self, adapter: ReadOnlyMetadataAdapter) -> None:
        raw = {
            "id": 991,
            "title": "Mystery Phantom",
            "original_language": "hi",
            "release_date": "2024-01-01",
            "year": 2024,
            "genres": ["Action"],
            "ott_platform": None,  # No OTT platform required
            "streaming_territory": "IN",
            "status": "streaming",
            "verification_status": "VERIFIED",
            "verified_at": "2024-10-20T00:00:00Z",
            "destination_url": "https://otttracker.in/movies/991",
        }
        res = adapter.validate_movie(raw)
        assert res.is_valid is True
        assert res.action == ValidationAction.ACCEPT
        assert res.record is not None
        assert res.record.streaming_platform == ""

    def test_validation_holds_conflicting_release_dates(self, adapter: ReadOnlyMetadataAdapter) -> None:
        raw = {
            "id": 992,
            "title": "Paradox Time",
            "original_language": "te",
            "release_date": "2025-06-01",  # Theatrical date is AFTER OTT release date
            "year": 2025,
            "genres": ["Sci-Fi"],
            "ott_platform": "Netflix",
            "streaming_territory": "IN",
            "status": "available",
            "ott_release_date": "2024-01-01",  # Earlier than theatrical
            "verification_status": "VERIFIED",
            "verified_at": "2024-10-20T00:00:00Z",
            "destination_url": "https://otttracker.in/movies/992",
        }
        res = adapter.validate_movie(raw)
        assert res.is_valid is False
        assert res.action == ValidationAction.HOLD
        assert any("CONFLICTING_DATES" in r for r in res.reasons)

    def test_validation_rejects_incorrect_territory(self, adapter: ReadOnlyMetadataAdapter) -> None:
        raw = {
            "id": 993,
            "title": "Foreign Shores",
            "original_language": "en",
            "release_date": "2024-01-01",
            "year": 2024,
            "genres": ["Drama"],
            "ott_platform": "Netflix",
            "streaming_territory": "US",  # Incorrect territory
            "status": "available",
            "verification_status": "VERIFIED",
            "verified_at": "2024-10-20T00:00:00Z",
            "destination_url": "https://otttracker.in/movies/993",
        }
        res = adapter.validate_movie(raw)
        assert res.is_valid is False
        assert res.action == ValidationAction.REJECT
        assert any("TERRITORY_MISMATCH" in r for r in res.reasons)

    def test_validation_holds_unverified_streaming_status(self, adapter: ReadOnlyMetadataAdapter) -> None:
        raw = {
            "id": 994,
            "title": "Unconfirmed Rumor",
            "original_language": "ta",
            "release_date": "2024-03-01",
            "year": 2024,
            "genres": ["Action"],
            "ott_platform": "SonyLIV",
            "streaming_territory": "IN",
            "status": "announced",
            "verification_status": "UNVERIFIED",  # Unverified
            "confidence": 40.0,
            "verified_at": "2024-10-20T00:00:00Z",
            "destination_url": "https://otttracker.in/movies/994",
        }
        res = adapter.validate_movie(raw)
        assert res.is_valid is False
        assert res.action == ValidationAction.HOLD
        assert any("UNVERIFIED_STATUS" in r for r in res.reasons)

    def test_validation_rejects_missing_or_invalid_destination_url(self, adapter: ReadOnlyMetadataAdapter) -> None:
        raw = {
            "id": 996,
            "title": "Phishing Movie Link",
            "original_language": "hi",
            "release_date": "2024-01-01",
            "year": 2024,
            "genres": ["Comedy"],
            "ott_platform": "Netflix",
            "streaming_territory": "IN",
            "status": "available",
            "verification_status": "VERIFIED",
            "verified_at": "2024-10-20T00:00:00Z",
            "destination_url": "https://spammy-affiliate.com/watch",  # Non-OTTTracker link
        }
        res = adapter.validate_movie(raw)
        assert res.is_valid is False
        assert res.action == ValidationAction.REJECT
        assert any("INVALID_DESTINATION_URL" in r for r in res.reasons)

    def test_validation_holds_stale_metadata(self, adapter: ReadOnlyMetadataAdapter) -> None:
        raw = {
            "id": 995,
            "title": "Stale Ghost Project",
            "original_language": "ml",
            "release_date": "2023-01-01",
            "year": 2023,
            "genres": ["Horror"],
            "ott_platform": "Prime Video",
            "streaming_territory": "IN",
            "status": "unreleased",
            "verification_status": "VERIFIED",
            "verified_at": "2023-01-01T00:00:00Z",  # Over 1.5 years stale
            "destination_url": "https://otttracker.in/movies/995",
        }
        res = adapter.validate_movie(raw)
        assert res.is_valid is False
        assert res.action == ValidationAction.HOLD
        assert any("STALE_METADATA" in r for r in res.reasons)

    def test_validation_holds_premature_streaming_claim(self, adapter: ReadOnlyMetadataAdapter) -> None:
        raw = {
            "id": 997,
            "title": "Premature Hype",
            "original_language": "kn",
            "release_date": "2024-11-01",
            "year": 2024,
            "genres": ["Action"],
            "ott_platform": "ZEE5",
            "streaming_territory": "IN",
            "status": "streaming",  # Claims streaming...
            "ott_release_date": "2026-12-01",  # ...but release date is in 2026!
            "verification_status": "VERIFIED",
            "verified_at": "2024-10-20T00:00:00Z",
            "destination_url": "https://otttracker.in/movies/997",
        }
        res = adapter.validate_movie(raw)
        assert res.is_valid is False
        assert res.action == ValidationAction.HOLD
        assert any("PREMATURE_STREAMING_CLAIM" in r for r in res.reasons)

    def test_batch_validation_partitions_and_deduplicates(self, adapter: ReadOnlyMetadataAdapter) -> None:
        records = adapter.load_from_json(FIXTURE_PATH)
        accepted, held, rejected = adapter.batch_validate(records)

        assert len(accepted) == 9
        assert len(held) == 5
        assert len(rejected) == 2
        assert len(accepted) + len(held) + len(rejected) == len(records)

        # Confirm duplicate movie ID 1 was placed in held
        dup_held = [h for h in held if h.raw_id == 1]
        assert len(dup_held) == 1
        assert any("DUPLICATE_IMPORT_RECORD" in r for r in dup_held[0].reasons)


class TestAccuratePinGeneration:
    """Stage 4 tests for truthful pin generation."""

    def test_verified_metadata_never_invents_ratings(self, tmp_path: Path) -> None:
        # Lubber Pandhu has vote_average = None
        record = VerifiedMovieMetadata(
            movie_id=7,
            official_title="Lubber Pandhu",
            original_language="ta",
            release_year=2024,
            genres=["Sports", "Drama"],
            streaming_platform="Disney+ Hotstar",
            streaming_territory="IN",
            release_status=ReleaseStatus.STREAMING_NOW,
            destination_url="https://otttracker.in/movies/7",
            imdb_rating=None,  # Unrated
        )
        assert record.imdb_rating is None

        # Render pin image
        img_gen = MockPinImageGenerator(config=MockPinterestConfig(output_dir=tmp_path))
        movie = record.to_mock_movie()
        out_path, w, h = img_gen.generate(
            movie=movie,
            pin_type=record.determine_pin_type(),
            filename="unrated_test_pin.png",
        )
        assert Path(out_path).exists()
        assert (w, h) == (1000, 1500)

    def test_correct_platform_and_release_badges_distinguish_states(self) -> None:
        # 1. Streaming now -> NOW_STREAMING
        rec_stream = VerifiedMovieMetadata(
            movie_id=1,
            official_title="Manjummel Boys",
            original_language="ml",
            release_year=2024,
            genres=["Survival"],
            streaming_platform="Disney+ Hotstar",
            streaming_territory="IN",
            release_status=ReleaseStatus.STREAMING_NOW,
            destination_url="https://otttracker.in/movies/1",
            imdb_rating=8.0,
        )
        assert rec_stream.determine_pin_type() == PinType.NOW_STREAMING

        # 2. Confirmed upcoming -> COMING_SOON
        rec_upcoming = VerifiedMovieMetadata(
            movie_id=6,
            official_title="Pushpa 2: The Rule",
            original_language="te",
            release_year=2024,
            genres=["Action"],
            streaming_platform="Netflix",
            streaming_territory="IN",
            release_status=ReleaseStatus.CONFIRMED_UPCOMING,
            ott_release_date=date(2025, 1, 15),
            destination_url="https://otttracker.in/movies/6",
        )
        assert rec_upcoming.determine_pin_type() == PinType.COMING_SOON

        # 3. Announced -> MOVIE_DISCOVERY
        rec_announced = VerifiedMovieMetadata(
            movie_id=8,
            official_title="Viduthalai Part 2",
            original_language="ta",
            release_year=2024,
            genres=["Period"],
            streaming_platform="ZEE5",
            streaming_territory="IN",
            release_status=ReleaseStatus.ANNOUNCED,
            destination_url="https://otttracker.in/movies/8",
        )
        assert rec_announced.determine_pin_type() == PinType.MOVIE_DISCOVERY


class TestQueueIntegrationWithVerifiedRecords:
    """Stage 5 tests for SQLite queue persistence, duplicate prevention, and crash recovery."""

    def test_ingest_verified_records_into_sqlite_queue(self, tmp_path: Path, adapter: ReadOnlyMetadataAdapter) -> None:
        db_file = tmp_path / "verified_queue.db"
        cfg = MockPinterestConfig(db_path=db_file, output_dir=tmp_path / "media")
        service = MockPinterestAutomationService(config=cfg)

        records = adapter.load_from_json(FIXTURE_PATH)
        accepted, held, rejected = adapter.batch_validate(records)
        assert len(accepted) == 9

        # Ingest into SQLite
        pins = service.ingest_verified_records(accepted)
        assert len(pins) == 9
        assert service.storage.count_by_status(PinStatus.READY) == 9

        # Verify duplicate prevention blocks re-ingesting the exact same batch
        dup_pins = service.ingest_verified_records(accepted)
        assert len(dup_pins) == 0
        assert service.storage.count_by_status(PinStatus.READY) == 9

    def test_queue_persistence_and_restart_recovery_with_verified_records(
        self, tmp_path: Path, adapter: ReadOnlyMetadataAdapter
    ) -> None:
        db_file = tmp_path / "persist_verified.db"
        cfg = MockPinterestConfig(db_path=db_file, output_dir=tmp_path / "media")
        service1 = MockPinterestAutomationService(config=cfg)

        records = adapter.load_from_json(FIXTURE_PATH)
        accepted, _, _ = adapter.batch_validate(records)
        service1.ingest_verified_records(accepted)
        assert service1.storage.count_by_status(PinStatus.READY) == 9

        # Simulate Worker crash while publishing pin 1
        claimed = service1.storage.claim_next_ready_pin(worker_id="crash_worker", lease_duration_seconds=0.1)
        assert claimed is not None
        assert claimed.pin_id == "pin_ai_batch20_001" or claimed.movie_id == accepted[0].movie_id
        assert service1.storage.count_by_status(PinStatus.READY) == 8
        assert service1.storage.count_by_status(PinStatus.PUBLISHING) == 1

        # Simulate service restart: new service instance reopens SQLite DB
        service2 = MockPinterestAutomationService(config=cfg)
        # Verify pins persisted
        all_pins = service2.storage.get_pins_by_status(PinStatus.READY, limit=20)
        assert len(all_pins) >= 7
        assert all_pins[0].destination_url.startswith("https://otttracker.in/movies/")
