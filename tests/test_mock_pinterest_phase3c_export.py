"""Phase 3C automated test suite: Catalogue export contract, atomic writes, and export integrity verification."""

from __future__ import annotations

import json
import os
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
import pytest

from app.mock_pinterest.config import MockPinterestConfig
from app.mock_pinterest.models import MockPin, PinStatus, PinType
from app.mock_pinterest.storage import MockPinterestStorage
from app.mock_pinterest.service import MockPinterestAutomationService
from app.mock_pinterest.metadata_adapter import (
    ReadOnlyMetadataAdapter,
    ReleaseStatus,
    ValidationAction,
    ValidationResult,
    VerifiedMovieMetadata,
    validate_canonical_url,
    CANONICAL_DOMAIN,
)
from app.mock_pinterest.catalogue_exporter import (
    CatalogueExportManager,
    CatalogueExportManifest,
    CatalogueExportIntegrityError,
    ExportMovieRecord,
    SafeCatalogueExportAdapter,
    EXPORT_SCHEMA_VERSION,
    MAX_EXPORT_AGE_DAYS,
)

FIXTURE_MANIFEST_PATH = Path("tests/fixtures/sample_catalogue_manifest.json")
REFERENCE_TIME = datetime(2024, 10, 28, 12, 0, 0, tzinfo=timezone.utc)
REFERENCE_DATE = date(2024, 10, 28)


@pytest.fixture
def metadata_adapter() -> ReadOnlyMetadataAdapter:
    return ReadOnlyMetadataAdapter(
        default_territory="IN",
        stale_threshold_days=90,
        active_observation_days=60,
        reference_date=REFERENCE_DATE,
    )


@pytest.fixture
def export_adapter(metadata_adapter: ReadOnlyMetadataAdapter) -> SafeCatalogueExportAdapter:
    return SafeCatalogueExportAdapter(metadata_adapter=metadata_adapter)


class TestNumericMovieUrlContract:
    """Stage 2 tests: Strict numeric movie ID contract and slug rejection."""

    @pytest.mark.parametrize(
        ("valid_numeric_url", "expected_id"),
        [
            ("https://otttracker.in/movies/12472", 12472),
            ("https://otttracker.in/movies/1", 1),
            ("https://www.otttracker.in/movies/99999", 99999),
            ("https://otttracker.in/movies/500?pin_type=now_streaming", 500),
            ("https://otttracker.in/movies/7?ref=pinterest", 7),
        ],
    )
    def test_accepts_canonical_numeric_movie_urls(self, valid_numeric_url: str, expected_id: int) -> None:
        is_valid, err = validate_canonical_url(valid_numeric_url)
        assert is_valid is True, f"Failed for {valid_numeric_url}: {err}"
        assert err == ""

    @pytest.mark.parametrize(
        "invalid_slug_url",
        [
            "https://otttracker.in/movies/manjummel-boys",
            "https://otttracker.in/movies/kalki-2898-ad",
            "https://otttracker.in/movies/pushpa-2-the-rule",
            "https://otttracker.in/movies/movie-12472",
            "https://otttracker.in/movies/12472-slug",
            "https://otttracker.in/movies/slug_12472",
        ],
    )
    def test_rejects_movie_title_slugs(self, invalid_slug_url: str) -> None:
        is_valid, err = validate_canonical_url(invalid_slug_url)
        assert is_valid is False
        assert "INVALID_NUMERIC_ID" in err

    @pytest.mark.parametrize(
        "invalid_numeric_value",
        [
            "https://otttracker.in/movies/0",
            "https://otttracker.in/movies/-1",
            "https://otttracker.in/movies/-999",
        ],
    )
    def test_rejects_non_positive_numeric_ids(self, invalid_numeric_value: str) -> None:
        is_valid, err = validate_canonical_url(invalid_numeric_value)
        assert is_valid is False
        assert "INVALID_NUMERIC_ID" in err

    def test_adapter_auto_generates_strictly_numeric_destination_url(
        self, metadata_adapter: ReadOnlyMetadataAdapter
    ) -> None:
        raw = {
            "id": 12472,
            "title": "Slugless Feature",
            "original_language": "ml",
            "release_date": "2024-01-01",
            "year": 2024,
            "genres": ["Drama"],
            "ott_platform": "Disney+ Hotstar",
            "streaming_territory": "IN",
            "status": "available",
            "ott_release_date": "2024-10-20",
            "vote_average": 8.0,
            "vote_count": 500,
            "verified_at": "2024-10-22T00:00:00Z",
            # destination_url omitted: adapter must auto-generate numeric URL
        }
        res = metadata_adapter.validate_movie(raw)
        assert res.is_valid is True
        assert res.record is not None
        assert res.record.destination_url == "https://otttracker.in/movies/12472"
        assert "slugless" not in res.record.destination_url


class TestCatalogueExportContractAndCreation:
    """Stage 3 & 4 tests: Versioned export schema, SHA-256 calculation, and creation."""

    def test_create_manifest_schema_and_checksum(self) -> None:
        rec = ExportMovieRecord(
            movie_id=101,
            title="Sample Movie",
            original_language="hi",
            release_year=2024,
            genres=["Action"],
            ott_platform="Netflix",
            streaming_territory="IN",
            release_status="STREAMING_NOW",
            destination_url="https://otttracker.in/movies/101",
            verified_at="2024-10-20T00:00:00Z",
            vote_average=7.5,
            vote_count=1000,
        )

        manifest = CatalogueExportManager.create_manifest(
            records=[rec],
            source="otttracker_catalogue",
            export_id="exp_test_001",
            exported_at=REFERENCE_TIME,
        )

        assert manifest.schema_version == EXPORT_SCHEMA_VERSION
        assert manifest.export_id == "exp_test_001"
        assert manifest.exported_at == REFERENCE_TIME.isoformat()
        assert manifest.record_count == 1
        assert len(manifest.movies) == 1
        assert len(manifest.sha256) == 64  # Valid SHA-256 hex string

        # Re-computing checksum independently matches manifest.sha256
        expected_sha = CatalogueExportManager.compute_sha256(manifest.movies)
        assert manifest.sha256 == expected_sha

    def test_atomic_file_write_creates_valid_file(self, tmp_path: Path) -> None:
        rec = ExportMovieRecord(
            movie_id=202,
            title="Atomic Write Film",
            original_language="te",
            release_year=2024,
            genres=["Sci-Fi"],
            ott_platform="Amazon Prime Video",
            streaming_territory="IN",
            release_status="STREAMING_NOW",
            destination_url="https://otttracker.in/movies/202",
            verified_at="2024-10-20T00:00:00Z",
        )
        manifest = CatalogueExportManager.create_manifest([rec], exported_at=REFERENCE_TIME)
        target = tmp_path / "exports" / "catalogue.json"

        written_path = CatalogueExportManager.atomic_write(manifest, target)
        assert written_path.exists()
        assert written_path == target

        # Check file content
        with open(target, "r", encoding="utf-8") as f:
            data = json.load(f)
        assert data["export_id"] == manifest.export_id
        assert data["record_count"] == 1

        # Check no leftover .tmp files
        tmp_files = list(target.parent.glob("*.tmp.*"))
        assert len(tmp_files) == 0

    def test_atomic_file_write_cleans_up_on_failure(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
        rec = ExportMovieRecord(
            movie_id=303,
            title="Failure Film",
            original_language="ta",
            release_year=2024,
            genres=["Drama"],
            ott_platform="ZEE5",
            streaming_territory="IN",
            release_status="STREAMING_NOW",
            destination_url="https://otttracker.in/movies/303",
            verified_at="2024-10-20T00:00:00Z",
        )
        manifest = CatalogueExportManager.create_manifest([rec], exported_at=REFERENCE_TIME)
        target = tmp_path / "fail_export.json"

        # Monkeypatch os.replace to simulate an unexpected I/O failure
        def mock_replace(src: Path | str, dst: Path | str) -> None:
            raise OSError("Simulated disk replacement failure")

        monkeypatch.setattr(os, "replace", mock_replace)

        with pytest.raises(OSError, match="Simulated disk replacement failure"):
            CatalogueExportManager.atomic_write(manifest, target)

        # Assert destination file was not created and tmp file was unlinked
        assert not target.exists()
        leftover_tmps = list(tmp_path.glob("fail_export.json.tmp.*"))
        assert len(leftover_tmps) == 0


class TestExportIntegritySafeguards:
    """Stage 5 tests: 10 integrity rules and corruption rejection."""

    def test_rejects_unsupported_schema_version(self) -> None:
        payload = {
            "schema_version": "2.0.0",  # Unsupported version
            "export_id": "exp_001",
            "exported_at": REFERENCE_TIME.isoformat(),
            "source": "otttracker_catalogue",
            "record_count": 0,
            "sha256": CatalogueExportManager.compute_sha256([]),
            "movies": [],
        }
        is_valid, errors = CatalogueExportManager.validate_manifest_payload(payload, current_time=REFERENCE_TIME)
        assert is_valid is False
        assert any("UNSUPPORTED_SCHEMA_VERSION" in e for e in errors)

    def test_rejects_unauthorized_source(self) -> None:
        payload = {
            "schema_version": EXPORT_SCHEMA_VERSION,
            "export_id": "exp_001",
            "exported_at": REFERENCE_TIME.isoformat(),
            "source": "unauthorized_crawler_feed",  # Invalid source
            "record_count": 0,
            "sha256": CatalogueExportManager.compute_sha256([]),
            "movies": [],
        }
        is_valid, errors = CatalogueExportManager.validate_manifest_payload(payload, current_time=REFERENCE_TIME)
        assert is_valid is False
        assert any("INVALID_EXPORT_SOURCE" in e for e in errors)

    def test_rejects_future_timestamp(self) -> None:
        future_time = REFERENCE_TIME + timedelta(hours=5)
        payload = {
            "schema_version": EXPORT_SCHEMA_VERSION,
            "export_id": "exp_future",
            "exported_at": future_time.isoformat(),
            "source": "otttracker_catalogue",
            "record_count": 0,
            "sha256": CatalogueExportManager.compute_sha256([]),
            "movies": [],
        }
        is_valid, errors = CatalogueExportManager.validate_manifest_payload(payload, current_time=REFERENCE_TIME)
        assert is_valid is False
        assert any("FUTURE_EXPORT_TIMESTAMP" in e for e in errors)

    def test_rejects_stale_export_manifest(self) -> None:
        stale_time = REFERENCE_TIME - timedelta(days=MAX_EXPORT_AGE_DAYS + 2)
        payload = {
            "schema_version": EXPORT_SCHEMA_VERSION,
            "export_id": "exp_stale",
            "exported_at": stale_time.isoformat(),
            "source": "otttracker_catalogue",
            "record_count": 0,
            "sha256": CatalogueExportManager.compute_sha256([]),
            "movies": [],
        }
        is_valid, errors = CatalogueExportManager.validate_manifest_payload(payload, current_time=REFERENCE_TIME)
        assert is_valid is False
        assert any("STALE_EXPORT_MANIFEST" in e for e in errors)

    def test_rejects_record_count_mismatch(self) -> None:
        movie = {
            "movie_id": 1,
            "title": "Movie 1",
            "original_language": "hi",
            "release_year": 2024,
            "genres": ["Drama"],
            "ott_platform": "Netflix",
            "streaming_territory": "IN",
            "release_status": "STREAMING_NOW",
            "destination_url": "https://otttracker.in/movies/1",
            "verified_at": "2024-10-20T00:00:00Z",
        }
        payload = {
            "schema_version": EXPORT_SCHEMA_VERSION,
            "export_id": "exp_mismatch",
            "exported_at": REFERENCE_TIME.isoformat(),
            "source": "otttracker_catalogue",
            "record_count": 10,  # Claims 10, but movies has only 1!
            "sha256": CatalogueExportManager.compute_sha256([movie]),
            "movies": [movie],
        }
        is_valid, errors = CatalogueExportManager.validate_manifest_payload(payload, current_time=REFERENCE_TIME)
        assert is_valid is False
        assert any("RECORD_COUNT_MISMATCH" in e for e in errors)

    def test_rejects_tampered_payload_checksum_mismatch(self) -> None:
        movie = {
            "movie_id": 1,
            "title": "Movie 1",
            "original_language": "hi",
            "release_year": 2024,
            "genres": ["Drama"],
            "ott_platform": "Netflix",
            "streaming_territory": "IN",
            "release_status": "STREAMING_NOW",
            "destination_url": "https://otttracker.in/movies/1",
            "verified_at": "2024-10-20T00:00:00Z",
        }
        valid_sha = CatalogueExportManager.compute_sha256([movie])
        tampered_sha = "a" * 64  # Fake checksum

        payload = {
            "schema_version": EXPORT_SCHEMA_VERSION,
            "export_id": "exp_tamper",
            "exported_at": REFERENCE_TIME.isoformat(),
            "source": "otttracker_catalogue",
            "record_count": 1,
            "sha256": tampered_sha,
            "movies": [movie],
        }
        is_valid, errors = CatalogueExportManager.validate_manifest_payload(payload, current_time=REFERENCE_TIME)
        assert is_valid is False
        assert any("CHECKSUM_MISMATCH" in e for e in errors)

    def test_rejects_duplicate_movie_ids(self) -> None:
        movie1 = {
            "movie_id": 42,
            "title": "Feature 42",
            "original_language": "ml",
            "release_year": 2024,
            "genres": ["Comedy"],
            "ott_platform": "Disney+ Hotstar",
            "streaming_territory": "IN",
            "release_status": "STREAMING_NOW",
            "destination_url": "https://otttracker.in/movies/42",
            "verified_at": "2024-10-20T00:00:00Z",
        }
        movie2 = dict(movie1, title="Feature 42 Duplicate")  # Same ID!
        movies = [movie1, movie2]
        payload = {
            "schema_version": EXPORT_SCHEMA_VERSION,
            "export_id": "exp_dup",
            "exported_at": REFERENCE_TIME.isoformat(),
            "source": "otttracker_catalogue",
            "record_count": 2,
            "sha256": CatalogueExportManager.compute_sha256(movies),
            "movies": movies,
        }
        is_valid, errors = CatalogueExportManager.validate_manifest_payload(payload, current_time=REFERENCE_TIME)
        assert is_valid is False
        assert any("DUPLICATE_MOVIE_ID" in e for e in errors)

    def test_rejects_missing_mandatory_movie_fields(self) -> None:
        movie = {
            "movie_id": 55,
            # Missing "title"!
            "original_language": "hi",
            "release_year": 2024,
            "genres": ["Action"],
            "ott_platform": "Netflix",
            "streaming_territory": "IN",
            "release_status": "STREAMING_NOW",
            "destination_url": "https://otttracker.in/movies/55",
            "verified_at": "2024-10-20T00:00:00Z",
        }
        movies = [movie]
        payload = {
            "schema_version": EXPORT_SCHEMA_VERSION,
            "export_id": "exp_missing_field",
            "exported_at": REFERENCE_TIME.isoformat(),
            "source": "otttracker_catalogue",
            "record_count": 1,
            "sha256": CatalogueExportManager.compute_sha256(movies),
            "movies": movies,
        }
        is_valid, errors = CatalogueExportManager.validate_manifest_payload(payload, current_time=REFERENCE_TIME)
        assert is_valid is False
        assert any("MISSING_REQUIRED_FIELD" in e for e in errors)

    def test_rejects_url_id_mismatch(self) -> None:
        movie = {
            "movie_id": 77,
            "title": "ID Mismatch Film",
            "original_language": "te",
            "release_year": 2024,
            "genres": ["Action"],
            "ott_platform": "Netflix",
            "streaming_territory": "IN",
            "release_status": "STREAMING_NOW",
            "destination_url": "https://otttracker.in/movies/88",  # ID is 77, but URL says 88!
            "verified_at": "2024-10-20T00:00:00Z",
        }
        movies = [movie]
        payload = {
            "schema_version": EXPORT_SCHEMA_VERSION,
            "export_id": "exp_url_mismatch",
            "exported_at": REFERENCE_TIME.isoformat(),
            "source": "otttracker_catalogue",
            "record_count": 1,
            "sha256": CatalogueExportManager.compute_sha256(movies),
            "movies": movies,
        }
        is_valid, errors = CatalogueExportManager.validate_manifest_payload(payload, current_time=REFERENCE_TIME)
        assert is_valid is False
        assert any("URL_ID_MISMATCH" in e for e in errors)


class TestSafeCatalogueExportAdapterOfflineIntegration:
    """Stage 6 tests: Offline end-to-end integration and queue ingestion."""

    def test_load_and_verify_manifest_fixture(self, export_adapter: SafeCatalogueExportAdapter) -> None:
        assert FIXTURE_MANIFEST_PATH.exists()
        manifest, accepted, held = export_adapter.load_and_verify_manifest(
            FIXTURE_MANIFEST_PATH,
            current_time=REFERENCE_TIME,
        )

        assert manifest.schema_version == "1.0.0"
        assert manifest.record_count == 8
        assert len(accepted) == 8
        assert len(held) == 0

        # Check first movie
        m1 = accepted[0]
        assert m1.movie_id == 1
        assert m1.official_title == "Manjummel Boys"
        assert m1.destination_url == "https://otttracker.in/movies/1"
        assert m1.release_status == ReleaseStatus.STREAMING_NOW
        assert m1.imdb_rating == 8.4

    def test_ingest_manifest_records_into_sqlite_queue(
        self, tmp_path: Path, export_adapter: SafeCatalogueExportAdapter
    ) -> None:
        db_file = tmp_path / "phase3c_queue.db"
        cfg = MockPinterestConfig(db_path=db_file, output_dir=tmp_path / "media")
        service = MockPinterestAutomationService(config=cfg)

        manifest, accepted, held = export_adapter.load_and_verify_manifest(
            FIXTURE_MANIFEST_PATH,
            current_time=REFERENCE_TIME,
        )
        assert len(accepted) == 8

        # Ingest into SQLite queue
        pins = service.ingest_verified_records(accepted)
        assert len(pins) == 8
        assert service.storage.count_by_status(PinStatus.READY) == 8

        # Verify duplicate prevention
        dup_pins = service.ingest_verified_records(accepted)
        assert len(dup_pins) == 0
        assert service.storage.count_by_status(PinStatus.READY) == 8

    def test_corrupt_json_file_raises_integrity_error(
        self, tmp_path: Path, export_adapter: SafeCatalogueExportAdapter
    ) -> None:
        corrupt_file = tmp_path / "corrupt_manifest.json"
        corrupt_file.write_text('{"schema_version": "1.0.0", "export_id": ', encoding="utf-8")  # Truncated JSON

        with pytest.raises(CatalogueExportIntegrityError) as exc_info:
            export_adapter.load_and_verify_manifest(corrupt_file)

        assert "CORRUPT_JSON_SYNTAX" in str(exc_info.value)

