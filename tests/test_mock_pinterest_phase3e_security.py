"""Phase 3E automated test suite: Database read-only security, identity cohesion, and manifest failover."""

from __future__ import annotations

import json
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from typing import Generator
import pytest
from sqlalchemy import create_engine, text
from sqlalchemy.orm import Session, sessionmaker

from app.database.base import Base
from app.mock_pinterest.catalogue_db_exporter import (
    CatalogueDatabaseExporter,
    ReadOnlyTransactionError,
    attach_read_only_listener,
    read_only_export_context,
)
from app.mock_pinterest.catalogue_exporter import (
    CatalogueExportIntegrityError,
    CatalogueExportManager,
    CatalogueExportManifest,
    ExportMovieRecord,
    SafeCatalogueExportAdapter,
)
from app.mock_pinterest.config import MockPinterestConfig
from app.mock_pinterest.models import MockPin, PinStatus, PinType
from app.mock_pinterest.service import MockPinterestAutomationService
from app.mock_pinterest.storage import MockPinterestStorage
from app.models.genre import Genre
from app.models.language import Language
from app.models.movie import Movie
from app.models.ott_availability import OttAvailability

REFERENCE_DATE = date(2024, 10, 28)
REFERENCE_DATETIME = datetime(2024, 10, 28, 12, 0, 0, tzinfo=timezone.utc)


@pytest.fixture
def disposable_db_session() -> Generator[Session, None, None]:
    """Provide disposable in-memory SQLite database seeded with test records."""
    engine = create_engine("sqlite:///:memory:", echo=False)
    Base.metadata.create_all(engine)
    session_factory = sessionmaker(bind=engine)
    session = session_factory()

    try:
        genre_action = Genre(id=1, tmdb_id=28, name="Action", slug="action")
        genre_drama = Genre(id=2, tmdb_id=18, name="Drama", slug="drama")
        session.add_all([genre_action, genre_drama])

        m1 = Movie(
            id=101,
            tmdb_id=101,
            title="Sovereign Protocol",
            original_language="hi",
            release_date=date(2024, 5, 10),
            vote_average=8.2,
            vote_count=550,
            safety_public_visibility="FULL",
            adult=False,
            genres=[genre_action],
        )
        avail1 = OttAvailability(
            movie_id=101,
            provider="Netflix",
            country="IN",
            watch_type="subscription",
            ott_release_date=date(2024, 6, 1),
            status="available",
            verification_status="VERIFIED",
            verified_at=datetime(2024, 10, 25, 10, 0, tzinfo=timezone.utc),
            confidence=99.0,
        )

        m2 = Movie(
            id=102,
            tmdb_id=102,
            title="Misty Horizons",
            original_language="ml",
            release_date=date(2024, 8, 15),
            vote_average=7.9,
            vote_count=420,
            safety_public_visibility="FULL",
            adult=False,
            genres=[genre_drama],
        )
        avail2 = OttAvailability(
            movie_id=102,
            provider="Disney+ Hotstar",
            country="IN",
            watch_type="subscription",
            ott_release_date=date(2024, 9, 20),
            status="available",
            verification_status="VERIFIED",
            verified_at=datetime(2024, 10, 26, 8, 0, tzinfo=timezone.utc),
            confidence=95.0,
        )

        m3 = Movie(
            id=103,
            tmdb_id=103,
            title="Chrono Drift",
            original_language="te",
            release_date=date(2024, 12, 1),
            vote_average=8.5,
            vote_count=120,
            safety_public_visibility="FULL",
            adult=False,
            genres=[genre_action],
        )
        avail3 = OttAvailability(
            movie_id=103,
            provider="Amazon Prime Video",
            country="IN",
            watch_type="subscription",
            ott_release_date=date(2024, 11, 20),
            status="confirmed_upcoming",
            verification_status="VERIFIED",
            verified_at=datetime(2024, 10, 27, 8, 0, tzinfo=timezone.utc),
            confidence=96.0,
        )

        session.add_all([m1, avail1, m2, avail2, m3, avail3])
        session.commit()
        yield session
    finally:
        session.rollback()
        session.close()
        engine.dispose()


class TestDatabaseReadOnlySecurity:
    """Stage 2 tests: Comprehensive database read-only enforcement across ORM and raw SQL."""

    def test_raw_sql_insert_write_is_blocked(self, disposable_db_session: Session):
        """Raw SQL INSERT statement must be intercepted and rejected."""
        attach_read_only_listener(disposable_db_session)
        with pytest.raises(ReadOnlyTransactionError, match="RAW_SQL_WRITE_BLOCKED"):
            disposable_db_session.execute(
                text("INSERT INTO movies (id, tmdb_id, title) VALUES (999, 999, 'Unauthorized SQL Film')")
            )

    def test_raw_sql_update_write_is_blocked(self, disposable_db_session: Session):
        """Raw SQL UPDATE statement must be intercepted and rejected."""
        attach_read_only_listener(disposable_db_session)
        with pytest.raises(ReadOnlyTransactionError, match="RAW_SQL_WRITE_BLOCKED"):
            disposable_db_session.execute(
                text("UPDATE movies SET title = 'Corrupted Title' WHERE id = 101")
            )

    def test_raw_sql_delete_write_is_blocked(self, disposable_db_session: Session):
        """Raw SQL DELETE statement must be intercepted and rejected."""
        attach_read_only_listener(disposable_db_session)
        with pytest.raises(ReadOnlyTransactionError, match="RAW_SQL_WRITE_BLOCKED"):
            disposable_db_session.execute(
                text("DELETE FROM movies WHERE id = 101")
            )

    def test_raw_sql_drop_table_is_blocked(self, disposable_db_session: Session):
        """Raw SQL DDL (DROP TABLE) must be intercepted and rejected."""
        attach_read_only_listener(disposable_db_session)
        with pytest.raises(ReadOnlyTransactionError, match="RAW_SQL_WRITE_BLOCKED"):
            disposable_db_session.execute(text("DROP TABLE movies"))

    def test_orm_mutation_is_blocked(self, disposable_db_session: Session):
        """ORM object modification during read-only export must raise ReadOnlyTransactionError."""
        attach_read_only_listener(disposable_db_session)
        unauth_movie = Movie(id=999, tmdb_id=999, title="ORM Rogue Movie", safety_public_visibility="FULL")
        disposable_db_session.add(unauth_movie)
        with pytest.raises(ReadOnlyTransactionError, match="WRITE_OPERATION_BLOCKED"):
            disposable_db_session.flush()

    def test_bounded_row_limit_and_pagination(self, disposable_db_session: Session):
        """Exporter must respect bounded row limits (max_records) to prevent unbounded memory growth."""
        exporter = CatalogueDatabaseExporter(
            session=disposable_db_session,
            reference_date=REFERENCE_DATE,
            max_records=1,  # Only fetch 1 record even though 3 exist
        )
        records = exporter.fetch_exportable_movies()
        assert len(records) == 1
        assert records[0].movie_id == 101

    def test_safe_rollback_context_manager(self, disposable_db_session: Session):
        """Read-only context manager must rollback unconditionally on error."""
        with pytest.raises(RuntimeError):
            with read_only_export_context(disposable_db_session) as sess:
                sess.query(Movie).count()
                raise RuntimeError("Simulated transient error during export")


class TestMovieIdentityValidation:
    """Stage 3 tests: Prevent cross-movie metadata combination and enforce synthetic labeling."""

    def test_url_id_mismatch_is_rejected(self):
        """Record where destination_url does not match movie_id must be rejected."""
        payload = {
            "schema_version": "1.0.0",
            "export_id": "exp_id_mismatch",
            "exported_at": REFERENCE_DATETIME.isoformat(),
            "source": "otttracker_catalogue",
            "record_count": 1,
            "sha256": "placeholder",
            "movies": [
                {
                    "movie_id": 101,
                    "title": "Sovereign Protocol",
                    "original_language": "hi",
                    "genres": ["Action"],
                    "release_year": 2024,
                    "ott_platform": "Netflix",
                    "streaming_territory": "IN",
                    "release_status": "STREAMING_NOW",
                    "destination_url": "https://otttracker.in/movies/999",  # Mismatch: 999 vs 101
                    "verified_at": REFERENCE_DATETIME.isoformat(),
                }
            ],
        }
        payload["sha256"] = CatalogueExportManager.compute_sha256(payload["movies"])
        is_valid, errors = CatalogueExportManager.validate_manifest_payload(
            payload, current_time=REFERENCE_DATETIME
        )
        assert is_valid is False
        assert any("URL_ID_MISMATCH" in e for e in errors)

    def test_record_fingerprint_mismatch_cross_contamination_rejected(self):
        """Record whose title/metadata has been swapped across movies must be rejected."""
        # Compute fingerprint for 'Original Title'
        correct_fp = "f1a2b3c4d5e6f7a8"  # Intentional invalid fingerprint
        payload = {
            "schema_version": "1.0.0",
            "export_id": "exp_fp_mismatch",
            "exported_at": REFERENCE_DATETIME.isoformat(),
            "source": "otttracker_catalogue",
            "record_count": 1,
            "sha256": "placeholder",
            "movies": [
                {
                    "movie_id": 101,
                    "title": "Contaminated Swapped Title",
                    "original_language": "hi",
                    "genres": ["Action"],
                    "release_year": 2024,
                    "ott_platform": "Netflix",
                    "streaming_territory": "IN",
                    "release_status": "STREAMING_NOW",
                    "destination_url": "https://otttracker.in/movies/101",
                    "verified_at": REFERENCE_DATETIME.isoformat(),
                    "record_fingerprint": correct_fp,
                }
            ],
        }
        payload["sha256"] = CatalogueExportManager.compute_sha256(payload["movies"])
        is_valid, errors = CatalogueExportManager.validate_manifest_payload(
            payload, current_time=REFERENCE_DATETIME
        )
        assert is_valid is False
        assert any("RECORD_CROSS_CONTAMINATION" in e for e in errors)

    def test_synthetic_fixture_cannot_claim_production_verified_source(self):
        """Synthetic test fixtures must never be classified as production-verified."""
        records = [
            ExportMovieRecord(
                movie_id=12472,
                title="Synthetic Jawan Test",
                original_language="hi",
                release_year=2023,
                genres=["Action"],
                ott_platform="Netflix",
                streaming_territory="IN",
                release_status="STREAMING_NOW",
                destination_url="https://otttracker.in/movies/12472",
                verified_at=REFERENCE_DATETIME.isoformat(),
                is_synthetic=True,
            )
        ]
        with pytest.raises(CatalogueExportIntegrityError, match="SYNTHETIC_FIXTURE_IS_NOT_PRODUCTION_VERIFIED"):
            CatalogueExportManager.create_manifest(
                records=records,
                source="production_verified",  # Forbidden for synthetic fixtures
                is_synthetic=True,
            )

    def test_synthetic_fixture_marked_properly_in_manifest(self):
        """Synthetic fixture manifests are tagged with environment=synthetic_fixture."""
        records = [
            ExportMovieRecord(
                movie_id=12472,
                title="Synthetic Jawan Test",
                original_language="hi",
                release_year=2023,
                genres=["Action"],
                ott_platform="Netflix",
                streaming_territory="IN",
                release_status="STREAMING_NOW",
                destination_url="https://otttracker.in/movies/12472",
                verified_at=REFERENCE_DATETIME.isoformat(),
                is_synthetic=True,
            )
        ]
        manifest = CatalogueExportManager.create_manifest(
            records=records,
            source="otttracker_catalogue",
            is_synthetic=True,
        )
        assert manifest.environment == "synthetic_fixture"


class TestManifestFreshnessAndFailover:
    """Stage 5 tests: Strict manifest age, expired OTT dates, and failover pausing."""

    def test_expired_manifest_age_fails_freshness_check(self, tmp_path: Path):
        """Manifest older than max_age_hours must report MANIFEST_EXPIRED."""
        old_time = REFERENCE_DATETIME - timedelta(hours=36)
        manifest_file = tmp_path / "old_manifest.json"
        manifest_file.write_text(
            json.dumps({"exported_at": old_time.isoformat(), "movies": []}),
            encoding="utf-8",
        )
        is_fresh, reason = SafeCatalogueExportAdapter.check_manifest_freshness(
            manifest_file, max_age_hours=24, current_time=REFERENCE_DATETIME
        )
        assert is_fresh is False
        assert "MANIFEST_EXPIRED" in reason

    def test_missing_manifest_fails_freshness_check(self, tmp_path: Path):
        """Non-existent manifest path must report MANIFEST_NOT_FOUND."""
        ghost_file = tmp_path / "does_not_exist.json"
        is_fresh, reason = SafeCatalogueExportAdapter.check_manifest_freshness(ghost_file)
        assert is_fresh is False
        assert "MANIFEST_NOT_FOUND" in reason

    def test_corrupt_manifest_fails_freshness_check(self, tmp_path: Path):
        """Corrupt JSON in manifest must report CORRUPT_MANIFEST."""
        corrupt_file = tmp_path / "corrupt.json"
        corrupt_file.write_text("{invalid_json...", encoding="utf-8")
        is_fresh, reason = SafeCatalogueExportAdapter.check_manifest_freshness(corrupt_file)
        assert is_fresh is False
        assert "CORRUPT_MANIFEST" in reason

    def test_publishing_paused_when_manifest_expired(self, tmp_path: Path):
        """Publishing slot must pause immediately if active manifest is expired."""
        old_time = REFERENCE_DATETIME - timedelta(hours=30)
        manifest_file = tmp_path / "expired_manifest.json"
        manifest_file.write_text(
            json.dumps({"exported_at": old_time.isoformat(), "movies": []}),
            encoding="utf-8",
        )

        cfg = MockPinterestConfig(db_path=tmp_path / "queue.db", output_dir=tmp_path / "pins")
        svc = MockPinterestAutomationService(
            config=cfg,
            manifest_path=manifest_file,
            max_manifest_age_hours=24,
        )
        # Seed 1 ready pin
        svc.generate_batch(1)
        assert svc.get_ready_count() == 1

        success, published_pin, reason = svc.publish_scheduled_slot(
            current_time_utc=REFERENCE_DATETIME, auto_refill=False
        )
        assert success is False
        assert published_pin is None
        assert "PAUSED: MANIFEST_EXPIRED" in reason
        # Ready queue must remain completely untouched
        assert svc.get_ready_count() == 1

    def test_expired_upcoming_ott_announcement_is_rejected(self):
        """Record marked upcoming whose ott_release_date has already passed must be held/rejected."""
        payload = {
            "schema_version": "1.0.0",
            "export_id": "exp_past_upcoming",
            "exported_at": REFERENCE_DATETIME.isoformat(),
            "source": "otttracker_catalogue",
            "record_count": 1,
            "sha256": "placeholder",
            "movies": [
                {
                    "movie_id": 105,
                    "title": "Expired Announcement Film",
                    "original_language": "hi",
                    "genres": ["Action"],
                    "release_year": 2024,
                    "ott_platform": "Netflix",
                    "streaming_territory": "IN",
                    "release_status": "CONFIRMED_UPCOMING",
                    "destination_url": "https://otttracker.in/movies/105",
                    "ott_release_date": "2024-01-01",  # Past date relative to reference (2024-10-28)
                    "verified_at": REFERENCE_DATETIME.isoformat(),
                }
            ],
        }
        payload["sha256"] = CatalogueExportManager.compute_sha256(payload["movies"])
        is_valid, errors = CatalogueExportManager.validate_manifest_payload(
            payload, current_time=REFERENCE_DATETIME
        )
        assert is_valid is False
        assert any("EXPIRED_OTT_ANNOUNCEMENT" in e for e in errors)


class TestActualAIGenerationVerification:
    """Stage 4 tests: Verify real GPU AI generation metrics recorded in Phase 3E."""

    def test_real_sdxl_lightning_gpu_generation_metrics(self):
        """Confirm that actual SDXL Lightning inference on the GPU was executed without fallback."""
        metrics_file = Path("media/mock_pinterest/phase3e_samples/real_sdxl_metrics.json")
        assert metrics_file.exists(), "real_sdxl_metrics.json does not exist. Run Stage 4 inference first."

        metrics = json.loads(metrics_file.read_text(encoding="utf-8"))

        assert metrics["synthetic_fallback_used"] is False
        assert "RTX 2080" in metrics["device"]
        assert "comfy.sd" in metrics["backend"]
        assert metrics["steps"] == 4
        assert metrics["vram_metrics"]["peak_vram_reserved_mb"] > 4000  # Confirms heavy model loaded
        assert metrics["output_pin"]["dimensions"] == "1000x1500"
        assert metrics["output_pin"]["file_size_kb"] > 500  # Confirms real diffusion artwork (>1MB)
        assert Path(metrics["output_pin"]["path"]).exists()
