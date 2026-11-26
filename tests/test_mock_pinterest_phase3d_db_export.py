"""Phase 3D automated test suite: In-memory database catalogue export and end-to-end dry run."""

from __future__ import annotations

from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from typing import Generator
import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

from app.database.base import Base
from app.mock_pinterest.catalogue_db_exporter import (
    CatalogueDatabaseExporter,
    ReadOnlyTransactionError,
    read_only_export_context,
)
from app.mock_pinterest.catalogue_exporter import (
    CatalogueExportIntegrityError,
    CatalogueExportManager,
    SafeCatalogueExportAdapter,
)
from app.mock_pinterest.config import MockPinterestConfig
from app.mock_pinterest.image_generator import MockPinImageGenerator
from app.mock_pinterest.metadata_adapter import (
    ReadOnlyMetadataAdapter,
    ReleaseStatus,
    ValidationAction,
    validate_canonical_url,
)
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
def test_db_session() -> Generator[Session, None, None]:
    """Provide a fresh, completely isolated in-memory SQLite database session."""
    engine = create_engine("sqlite:///:memory:", echo=False)
    Base.metadata.create_all(engine)
    session_factory = sessionmaker(bind=engine)
    session = session_factory()

    try:
        # Seed test genres
        genre_drama = Genre(id=1, tmdb_id=18, name="Drama", slug="drama")
        genre_action = Genre(id=2, tmdb_id=28, name="Action", slug="action")
        genre_thriller = Genre(id=3, tmdb_id=53, name="Thriller", slug="thriller")
        genre_sports = Genre(id=4, tmdb_id=10770, name="Sports", slug="sports")
        session.add_all([genre_drama, genre_action, genre_thriller, genre_sports])

        # 1. Valid Movie 1: Manjummel Boys (Streaming Now, High Rated)
        m1 = Movie(
            id=1,
            tmdb_id=1073862,
            title="Manjummel Boys",
            original_language="ml",
            release_date=date(2024, 2, 22),
            vote_average=8.4,
            vote_count=12500,
            safety_public_visibility="FULL",
            adult=False,
            genres=[genre_thriller, genre_drama],
        )
        avail1 = OttAvailability(
            movie_id=1,
            provider="Disney+ Hotstar",
            country="IN",
            watch_type="subscription",
            ott_release_date=date(2024, 5, 5),
            status="available",
            verification_status="VERIFIED",
            verified_at=datetime(2024, 10, 20, 10, 0, tzinfo=timezone.utc),
            confidence=100.0,
        )

        # 2. Valid Movie 2: Aavesham (Streaming Now, Popular)
        m2 = Movie(
            id=2,
            tmdb_id=1109040,
            title="Aavesham",
            original_language="ml",
            release_date=date(2024, 4, 11),
            vote_average=8.0,
            vote_count=9800,
            safety_public_visibility="FULL",
            adult=False,
            genres=[genre_action],
        )
        avail2 = OttAvailability(
            movie_id=2,
            provider="Amazon Prime Video",
            country="IN",
            watch_type="subscription",
            ott_release_date=date(2024, 5, 9),
            status="available",
            verification_status="VERIFIED",
            verified_at=datetime(2024, 10, 22, 8, 0, tzinfo=timezone.utc),
            confidence=98.0,
        )

        # 3. Valid Movie 6: Pushpa 2 (Confirmed Upcoming)
        m6 = Movie(
            id=6,
            tmdb_id=1289012,
            title="Pushpa 2: The Rule",
            original_language="te",
            release_date=date(2024, 12, 5),
            vote_average=8.7,
            vote_count=500,
            safety_public_visibility="FULL",
            adult=False,
            genres=[genre_action, genre_drama],
        )
        avail6 = OttAvailability(
            movie_id=6,
            provider="Netflix",
            country="IN",
            watch_type="subscription",
            ott_release_date=date(2025, 1, 15),
            status="confirmed_upcoming",
            verification_status="VERIFIED",
            verified_at=datetime(2024, 10, 26, 0, 0, tzinfo=timezone.utc),
            confidence=95.0,
        )

        # 4. Valid Movie 7: Lubber Pandhu (Unrated, vote_count = None)
        m7 = Movie(
            id=7,
            tmdb_id=1301923,
            title="Lubber Pandhu",
            original_language="ta",
            release_date=date(2024, 9, 20),
            vote_average=None,
            vote_count=None,
            safety_public_visibility="FULL",
            adult=False,
            genres=[genre_sports, genre_drama],
        )
        avail7 = OttAvailability(
            movie_id=7,
            provider="Hotstar",  # Provider alias to be canonicalized
            country="IN",
            watch_type="subscription",
            ott_release_date=date(2024, 10, 18),
            status="available",
            verification_status="VERIFIED",
            verified_at=datetime(2024, 10, 20, 0, 0, tzinfo=timezone.utc),
            confidence=92.0,
        )

        # 5. Invalid/Excluded: Hidden movie
        m_hidden = Movie(
            id=901,
            tmdb_id=9001,
            title="Hidden Secret Movie",
            original_language="hi",
            release_date=date(2024, 1, 1),
            safety_public_visibility="HIDDEN",  # Must be excluded!
            adult=False,
            genres=[genre_drama],
        )
        avail_hidden = OttAvailability(
            movie_id=901,
            provider="Netflix",
            country="IN",
            status="available",
            verification_status="VERIFIED",
            verified_at=datetime(2024, 10, 20, 0, 0, tzinfo=timezone.utc),
        )

        # 6. Invalid/Excluded: Adult movie
        m_adult = Movie(
            id=902,
            tmdb_id=9002,
            title="Adult Content Feature",
            original_language="en",
            release_date=date(2024, 1, 1),
            safety_public_visibility="FULL",
            adult=True,  # Must be excluded!
            genres=[genre_thriller],
        )
        avail_adult = OttAvailability(
            movie_id=902,
            provider="Netflix",
            country="IN",
            status="available",
            verification_status="VERIFIED",
            verified_at=datetime(2024, 10, 20, 0, 0, tzinfo=timezone.utc),
        )

        # 7. Invalid/Excluded: Foreign territory only (US instead of IN)
        m_foreign = Movie(
            id=903,
            tmdb_id=9003,
            title="US Exclusive Movie",
            original_language="hi",
            release_date=date(2024, 1, 1),
            safety_public_visibility="FULL",
            adult=False,
            genres=[genre_action],
        )
        avail_foreign = OttAvailability(
            movie_id=903,
            provider="Netflix",
            country="US",  # US territory
            status="available",
            verification_status="VERIFIED",
            verified_at=datetime(2024, 10, 20, 0, 0, tzinfo=timezone.utc),
        )

        # 8. Invalid/Excluded: Unverified streaming claim
        m_unverified = Movie(
            id=904,
            tmdb_id=9004,
            title="Rumored Streaming Film",
            original_language="te",
            release_date=date(2024, 1, 1),
            safety_public_visibility="FULL",
            adult=False,
            genres=[genre_action],
        )
        avail_unverified = OttAvailability(
            movie_id=904,
            provider="ZEE5",
            country="IN",
            status="available",
            verification_status="UNVERIFIED",  # Unverified
            verified_at=datetime(2024, 10, 20, 0, 0, tzinfo=timezone.utc),
        )

        # 9. Invalid/Excluded: Stale verification (> 60 days on past release date)
        m_stale = Movie(
            id=905,
            tmdb_id=9005,
            title="Ancient Unchecked Film",
            original_language="ml",
            release_date=date(2023, 1, 1),
            safety_public_visibility="FULL",
            adult=False,
            genres=[genre_drama],
        )
        avail_stale = OttAvailability(
            movie_id=905,
            provider="Netflix",
            country="IN",
            ott_release_date=date(2023, 3, 1),  # In the past
            status="available",
            verification_status="VERIFIED",
            verified_at=datetime(2023, 3, 1, 0, 0, tzinfo=timezone.utc),  # > 1 year stale!
        )

        # 10. Invalid/Excluded: Conflicting distinct exclusive providers in territory IN
        m_conflict = Movie(
            id=906,
            tmdb_id=9006,
            title="Platform Bidding War",
            original_language="hi",
            release_date=date(2024, 1, 1),
            safety_public_visibility="FULL",
            adult=False,
            genres=[genre_drama],
        )
        avail_c1 = OttAvailability(
            movie_id=906,
            provider="Netflix",
            country="IN",
            status="available",
            verification_status="VERIFIED",
            verified_at=datetime(2024, 10, 20, 0, 0, tzinfo=timezone.utc),
        )
        avail_c2 = OttAvailability(
            movie_id=906,
            provider="Disney+ Hotstar",
            country="IN",
            status="available",
            verification_status="VERIFIED",
            verified_at=datetime(2024, 10, 20, 0, 0, tzinfo=timezone.utc),
        )

        session.add_all([
            m1, avail1,
            m2, avail2,
            m6, avail6,
            m7, avail7,
            m_hidden, avail_hidden,
            m_adult, avail_adult,
            m_foreign, avail_foreign,
            m_unverified, avail_unverified,
            m_stale, avail_stale,
            m_conflict, avail_c1, avail_c2,
        ])
        session.commit()

        yield session
    finally:
        session.close()


class TestIsolatedDatabaseCatalogueExport:
    """Stage 4 tests: Read-only database extraction with isolated test database."""

    def test_fetch_exportable_movies_filters_and_formats_correctly(self, test_db_session: Session) -> None:
        exporter = CatalogueDatabaseExporter(
            session=test_db_session,
            reference_date=REFERENCE_DATE,
            default_territory="IN",
        )
        records = exporter.fetch_exportable_movies()

        # Should extract exactly the 4 valid movies: IDs 1, 2, 6, 7
        exported_ids = [r.movie_id for r in records]
        assert exported_ids == [1, 2, 6, 7]

        # Verify Movie 1: Manjummel Boys
        rec1 = records[0]
        assert rec1.movie_id == 1
        assert rec1.title == "Manjummel Boys"
        assert rec1.ott_platform == "Disney+ Hotstar"
        assert rec1.release_status == "STREAMING_NOW"
        assert rec1.destination_url == "https://otttracker.in/movies/1"
        assert rec1.vote_average == 8.4
        assert rec1.vote_count == 12500

        # Verify Movie 6: Pushpa 2 (Upcoming)
        rec6 = records[2]
        assert rec6.movie_id == 6
        assert rec6.title == "Pushpa 2: The Rule"
        assert rec6.release_status == "CONFIRMED_UPCOMING"
        assert rec6.destination_url == "https://otttracker.in/movies/6"

        # Verify Movie 7: Lubber Pandhu (Alias canonicalization & unrated)
        rec7 = records[3]
        assert rec7.movie_id == 7
        assert rec7.ott_platform == "Disney+ Hotstar"  # Canonicalized from Hotstar
        assert rec7.vote_average is None  # Unrated preserved!
        assert rec7.destination_url == "https://otttracker.in/movies/7"

    def test_read_only_enforcement_prevents_mutations(self, test_db_session: Session) -> None:
        exporter = CatalogueDatabaseExporter(
            session=test_db_session,
            reference_date=REFERENCE_DATE,
        )

        # Attempting an INSERT during an export session MUST be blocked
        new_movie = Movie(
            id=9999,
            tmdb_id=999999,
            title="Unauthorized Write Attempt",
            original_language="en",
            safety_public_visibility="FULL",
            adult=False,
        )
        test_db_session.add(new_movie)

        with pytest.raises(ReadOnlyTransactionError, match="WRITE_OPERATION_BLOCKED"):
            test_db_session.flush()

        # Clean rollback clears the dirty transaction
        test_db_session.rollback()

    def test_hidden_and_adult_records_are_never_exported(self, test_db_session: Session) -> None:
        exporter = CatalogueDatabaseExporter(session=test_db_session, reference_date=REFERENCE_DATE)
        records = exporter.fetch_exportable_movies()
        exported_ids = {r.movie_id for r in records}

        assert 901 not in exported_ids  # Hidden movie excluded
        assert 902 not in exported_ids  # Adult movie excluded

    def test_foreign_and_unverified_records_are_never_exported(self, test_db_session: Session) -> None:
        exporter = CatalogueDatabaseExporter(session=test_db_session, reference_date=REFERENCE_DATE)
        records = exporter.fetch_exportable_movies()
        exported_ids = {r.movie_id for r in records}

        assert 903 not in exported_ids  # US territory excluded
        assert 904 not in exported_ids  # UNVERIFIED excluded
        assert 905 not in exported_ids  # Stale observation excluded
        assert 906 not in exported_ids  # Conflicting platforms excluded

    def test_export_to_manifest_file_produces_verified_manifest(
        self, test_db_session: Session, tmp_path: Path
    ) -> None:
        exporter = CatalogueDatabaseExporter(session=test_db_session, reference_date=REFERENCE_DATE)
        target_path = tmp_path / "exports" / "catalogue_manifest.json"

        manifest_file = exporter.export_to_manifest_file(
            target_path=target_path,
            export_id="exp_phase3d_001",
        )
        assert manifest_file.exists()

        # Load through SafeCatalogueExportAdapter
        adapter = SafeCatalogueExportAdapter(
            metadata_adapter=ReadOnlyMetadataAdapter(reference_date=REFERENCE_DATE)
        )
        manifest, accepted, held = adapter.load_and_verify_manifest(
            manifest_file,
            current_time=REFERENCE_DATETIME,
        )

        assert manifest.schema_version == "1.0.0"
        assert manifest.export_id == "exp_phase3d_001"
        assert manifest.record_count == 4
        assert len(accepted) == 4
        assert len(held) == 0


class TestEndToEndDryRunPhase3D:
    """Stage 5 tests: Complete end-to-end dry run from database export to SQLite queue."""

    def test_end_to_end_pipeline_with_sqlite_queue_and_pin_generation(
        self, test_db_session: Session, tmp_path: Path
    ) -> None:
        # 1. Export from isolated database
        exporter = CatalogueDatabaseExporter(session=test_db_session, reference_date=REFERENCE_DATE)
        manifest_path = tmp_path / "catalogue_export.json"
        exporter.export_to_manifest_file(manifest_path, export_id="dry_run_001")

        # 2. Ingest through SafeCatalogueExportAdapter
        meta_adapter = ReadOnlyMetadataAdapter(reference_date=REFERENCE_DATE)
        export_adapter = SafeCatalogueExportAdapter(metadata_adapter=meta_adapter)
        manifest, accepted, held = export_adapter.load_and_verify_manifest(
            manifest_path, current_time=REFERENCE_DATETIME
        )
        assert len(accepted) == 4

        # 3. Queue in local isolated SQLite storage
        db_file = tmp_path / "isolated_pinterest.db"
        media_dir = tmp_path / "generated_pins"
        cfg = MockPinterestConfig(db_path=db_file, output_dir=media_dir)
        service = MockPinterestAutomationService(config=cfg)

        pins = service.ingest_verified_records(accepted)
        assert len(pins) == 4
        assert service.storage.count_by_status(PinStatus.READY) == 4

        # 4. Verify pin attributes and destination URLs
        for pin in pins:
            assert pin.destination_url == f"https://otttracker.in/movies/{pin.movie_id}"
            is_valid, err = validate_canonical_url(pin.destination_url)
            assert is_valid is True, f"Invalid URL {pin.destination_url}: {err}"

        # 5. Render pin images
        img_gen = MockPinImageGenerator(config=cfg)
        for pin in pins:
            movie = next(m for m in accepted if m.movie_id == pin.movie_id).to_mock_movie()
            out_path, w, h = img_gen.generate(
                movie=movie,
                pin_type=pin.pin_type,
                filename=f"pin_{pin.movie_id}.png",
            )
            assert Path(out_path).exists()
            assert (w, h) == (1000, 1500)

        # 6. Simulate scheduled publication
        success, published_pin, msg = service.publish_scheduled_slot(auto_refill=False)
        assert success is True
        assert published_pin is not None
        assert service.storage.count_by_status(PinStatus.READY) == 3
        assert service.storage.count_by_status(PinStatus.PUBLISHED) == 1

        # 7. Verify restart recovery and duplicate prevention
        dup_pins = service.ingest_verified_records(accepted)
        assert len(dup_pins) == 0  # Duplicate compound keys prevent re-ingestion
        assert service.storage.count_by_status(PinStatus.READY) == 3
