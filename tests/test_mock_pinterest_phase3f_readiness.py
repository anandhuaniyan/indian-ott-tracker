"""Phase 3F automated test suite: PostgreSQL read-only role, export scheduling, manifest recovery, and GPU guard."""

from __future__ import annotations

import json
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from typing import Generator
import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

from app.database.base import Base
from app.mock_pinterest.config import MockPinterestConfig
from app.mock_pinterest.export_scheduler import ExportScheduler
from app.mock_pinterest.models import MockMovie, MockPin, PinStatus, PinType
from app.mock_pinterest.resource_guard import GPUResourceGuard, AdmissionDecision
from app.mock_pinterest.service import MockPinterestAutomationService
from app.mock_pinterest.storage import MockPinterestStorage
from app.models.genre import Genre
from app.models.language import Language
from app.models.movie import Movie
from app.models.ott_availability import OttAvailability

REFERENCE_DATE = date(2024, 10, 28)
REFERENCE_DATETIME = datetime(2024, 10, 28, 12, 0, 0, tzinfo=timezone.utc)


@pytest.fixture
def disposable_session() -> Generator[Session, None, None]:
    """Provide disposable in-memory SQLite database for scheduler tests."""
    engine = create_engine("sqlite:///:memory:", echo=False)
    Base.metadata.create_all(engine)
    session_factory = sessionmaker(bind=engine)
    session = session_factory()

    try:
        g = Genre(id=1, tmdb_id=28, name="Action", slug="action")
        session.add(g)

        m = Movie(
            id=501,
            tmdb_id=501,
            title="Solaris Frontier",
            original_language="hi",
            release_date=date(2024, 6, 1),
            vote_average=8.4,
            vote_count=650,
            safety_public_visibility="FULL",
            adult=False,
            genres=[g],
        )
        avail = OttAvailability(
            movie_id=501,
            provider="Netflix",
            country="IN",
            watch_type="subscription",
            ott_release_date=date(2024, 7, 1),
            status="available",
            verification_status="VERIFIED",
            verified_at=datetime(2024, 10, 25, 10, 0, tzinfo=timezone.utc),
            confidence=99.0,
        )
        session.add_all([m, avail])
        session.commit()
        yield session
    finally:
        session.rollback()
        session.close()
        engine.dispose()


class TestPostgresReadOnlyRoleDesign:
    """Stage 2 tests: Verify administrative SQL migration script constraints."""

    def test_sql_script_contains_mandatory_security_clauses(self):
        """Verify the generated SQL script satisfies all read-only and privilege isolation requirements."""
        sql_path = Path("app/mock_pinterest/sql/create_pinterest_readonly_role.sql")
        assert sql_path.exists(), "SQL role creation script missing."

        sql = sql_path.read_text(encoding="utf-8")

        # 1. Dedicated least-privilege role
        assert "CREATE ROLE otttracker_pinterest_exporter" in sql
        assert "NOSUPERUSER" in sql
        assert "NOCREATEDB" in sql
        assert "NOCREATEROLE" in sql
        assert "CONNECTION LIMIT 2" in sql

        # 2. Database-enforced read-only transaction configuration
        assert "SET default_transaction_read_only = on;" in sql
        assert "SET statement_timeout = '15s';" in sql
        assert "SET lock_timeout = '5s';" in sql
        assert "SET idle_in_transaction_session_timeout = '10s';" in sql

        # 3. Explicit selective grants
        assert "GRANT SELECT ON public.movies TO otttracker_pinterest_exporter;" in sql
        assert "GRANT SELECT ON public.ott_availability TO otttracker_pinterest_exporter;" in sql
        assert "GRANT SELECT ON public.genres TO otttracker_pinterest_exporter;" in sql
        assert "GRANT SELECT ON public.languages TO otttracker_pinterest_exporter;" in sql

        # 4. Explicit negative security / revokes
        assert "REVOKE ALL ON TABLE public.users FROM otttracker_pinterest_exporter;" in sql
        assert "REVOKE ALL ON TABLE public.user_sessions FROM otttracker_pinterest_exporter;" in sql
        assert "REVOKE ALL ON TABLE public.donations FROM otttracker_pinterest_exporter;" in sql
        assert "REVOKE CREATE ON SCHEMA public" in sql or "NO CREATE" in sql


class TestCatalogueExportScheduler:
    """Stage 3 tests: Verify 6-hour scheduler, concurrency locks, and audit retention."""

    def test_scheduler_lock_prevents_concurrent_runs(self, tmp_path: Path):
        """Scheduler lock must block a second concurrent export attempt."""
        sched = ExportScheduler(export_dir=tmp_path / "exports")
        assert sched.acquire_lock("worker_1") is True

        # Second worker cannot acquire
        assert sched.acquire_lock("worker_2") is False

        # Release lock allows subsequent acquisition
        sched.release_lock()
        assert sched.acquire_lock("worker_2") is True
        sched.release_lock()

    def test_scheduler_slot_matching(self, tmp_path: Path):
        """Scheduler correctly evaluates 00:00, 06:00, 12:00, 18:00 UTC slots."""
        sched = ExportScheduler(export_dir=tmp_path / "exports")

        # Slot 06:00 UTC
        t_due = datetime(2024, 10, 28, 6, 0, 0, tzinfo=timezone.utc)
        due, slot = sched.is_export_due(t_due)
        assert due is True
        assert slot == 6

        # Off-schedule hour: 09:00 UTC
        t_not_due = datetime(2024, 10, 28, 9, 0, 0, tzinfo=timezone.utc)
        due, slot = sched.is_export_due(t_not_due)
        assert due is False

    def test_execute_export_cycle_produces_verified_manifest_and_audit_log(
        self, tmp_path: Path, disposable_session: Session
    ):
        """Execution cycle exports data, verifies checksum, updates latest_manifest, and writes audit record."""
        export_dir = tmp_path / "exports"
        sched = ExportScheduler(export_dir=export_dir)

        success, path, msg = sched.execute_export_cycle(
            session=disposable_session,
            reference_date=REFERENCE_DATE,
            current_time=REFERENCE_DATETIME,
            worker_id="test_worker",
        )
        assert success is True
        assert path is not None
        assert path.exists()

        # Check latest_manifest.json link exists and matches
        assert sched.active_manifest_link.exists()
        latest_data = json.loads(sched.active_manifest_link.read_text(encoding="utf-8"))
        assert latest_data["record_count"] == 1
        assert latest_data["movies"][0]["movie_id"] == 501

        # Check audit log written
        assert sched.audit_log_file.exists()
        audit_lines = sched.audit_log_file.read_text(encoding="utf-8").strip().split("\n")
        assert len(audit_lines) >= 1
        audit_entry = json.loads(audit_lines[0])
        assert audit_entry["status"] == "SUCCESS"
        assert audit_entry["record_count"] == 1


class TestManifestFreshnessAndRecovery:
    """Stage 4 tests: Queue pauses on stale manifest, recovers seamlessly upon fresh manifest."""

    def test_manifest_expiration_pauses_and_fresh_manifest_recovers(self, tmp_path: Path):
        """Publishing pauses when manifest expires, then immediately recovers upon fresh manifest."""
        manifest_file = tmp_path / "active_manifest.json"
        db_path = tmp_path / "queue.db"
        pins_dir = tmp_path / "pins"
        cfg = MockPinterestConfig(db_path=db_path, output_dir=pins_dir)

        # 1. Write an expired manifest (> 24 hours old)
        expired_dt = REFERENCE_DATETIME - timedelta(hours=28)
        manifest_file.write_text(
            json.dumps({"exported_at": expired_dt.isoformat(), "movies": []}),
            encoding="utf-8",
        )

        svc = MockPinterestAutomationService(
            config=cfg,
            manifest_path=manifest_file,
            max_manifest_age_hours=24,
        )
        svc.generate_batch(2)
        assert svc.get_ready_count() == 2

        # 2. Attempt publishing: MUST PAUSE
        ok, pin, reason = svc.publish_scheduled_slot(current_time_utc=REFERENCE_DATETIME, auto_refill=False)
        assert ok is False
        assert pin is None
        assert "PAUSED: MANIFEST_EXPIRED" in reason
        assert svc.get_ready_count() == 2  # Ready queue completely preserved

        # 3. Deliver a fresh manifest (exported 1 hour ago)
        fresh_dt = REFERENCE_DATETIME - timedelta(hours=1)
        manifest_file.write_text(
            json.dumps({"exported_at": fresh_dt.isoformat(), "movies": []}),
            encoding="utf-8",
        )

        # 4. Attempt publishing again: MUST RECOVER AND SUCCEED
        ok2, pin2, reason2 = svc.publish_scheduled_slot(current_time_utc=REFERENCE_DATETIME, auto_refill=False)
        assert ok2 is True
        assert pin2 is not None
        assert svc.get_ready_count() == 1
        assert svc.get_published_count() == 1


class TestGPUResourceGuard:
    """Stage 6 tests: RTX 2080 SUPER admission control, single-batch mutex, and OOM recovery."""

    def test_single_active_batch_lock(self, tmp_path: Path):
        """GPUResourceGuard prevents concurrent GPU generation across workers."""
        guard = GPUResourceGuard(lock_dir=tmp_path / "gpu_locks")
        assert guard.acquire_batch_lock("worker_alpha") is True

        # Second worker cannot enter GPU batch
        assert guard.acquire_batch_lock("worker_beta") is False

        guard.release_batch_lock()
        assert guard.acquire_batch_lock("worker_beta") is True
        guard.release_batch_lock()

    def test_gpu_admission_checks_vram(self, tmp_path: Path):
        """GPU admission returns structured decision."""
        guard = GPUResourceGuard(lock_dir=tmp_path / "gpu_locks", min_free_vram_mb=2500.0)
        decision = guard.check_gpu_admission()
        assert isinstance(decision, AdmissionDecision)
        assert decision.total_vram_mb >= 0.0
        assert decision.system_ram_free_mb >= 0.0

    def test_oom_recovery_releases_lock_and_clears_cache(self, tmp_path: Path):
        """OOM recovery cleans cache, garbage collects, and releases GPU batch lock."""
        guard = GPUResourceGuard(lock_dir=tmp_path / "gpu_locks")
        guard.acquire_batch_lock("oom_worker")
        assert guard.batch_lock_file.exists()

        guard.handle_oom_recovery()
        assert not guard.batch_lock_file.exists()
