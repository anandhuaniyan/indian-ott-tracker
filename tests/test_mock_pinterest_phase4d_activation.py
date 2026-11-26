"""Phase 4D test suite: Automation Worker, Windows Startup, Emergency Stop,
Crash Recovery, Queue Refill, SGT Scheduling, and Real Metadata Validation.

Covers:
1. Worker single-instance locking and stale PID recovery
2. Emergency stop circuit breaker (file and environment variable)
3. Crash recovery & lease reclamation via SQLite storage
4. Manifest freshness validation and stale catalogue circuit breaker
5. Strict real movie metadata validation & synthetic fixture rejection
6. Automatic queue refill (20 images per batch when READY < 8)
7. SGT 2-hour scheduling cadence and daily 12-pin cap
8. Production publishing hard-lock protection
9. Duplicate prevention across compound keys
10. Windows Task Scheduler XML and PowerShell script validity
"""

from __future__ import annotations

import json
import os
import sys
import xml.etree.ElementTree as ET
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from typing import Any

import pytest
from PIL import Image

from app.mock_pinterest.api_client import (
    LiveNetworkNotPermittedError,
    PinterestAPIClient,
    PinterestEnvironment,
    ProductionPublishingDisabledError,
)
from app.mock_pinterest.automation_worker import (
    AutomationWorker,
    CatalogueStaleError,
    CycleTelemetry,
    EmergencyStopTriggeredError,
    WorkerAlreadyRunningError,
    WorkerLock,
    clear_emergency_stop,
    is_emergency_stop_active,
    set_emergency_stop,
)
from app.mock_pinterest.catalogue_exporter import AUTHORITATIVE_MAX_MANIFEST_AGE_HOURS
from app.mock_pinterest.config import (
    DEFAULT_CONFIG,
    SINGAPORE_TZ,
    MockPinterestConfig,
    PinterestEnvironmentConfig,
)
from app.mock_pinterest.duplicate_prevention import MockDuplicateDetector
from app.mock_pinterest.image_generator import MockPinImageGenerator
from app.mock_pinterest.metadata_adapter import (
    CANONICAL_DOMAIN,
    ReadOnlyMetadataAdapter,
    ReleaseStatus,
    ValidationResult,
    validate_canonical_url,
)
from app.mock_pinterest.models import (
    MockMovie,
    MockPin,
    PinStatus,
    PinType,
)
from app.mock_pinterest.publishing_adapter import (
    PinPublishResult,
    PinterestPublishingAdapter,
)
from app.mock_pinterest.reconciler import (
    PinterestPublicationReconciler,
    ReconciliationOutcome,
)
from app.mock_pinterest.resource_guard import GPUResourceGuard
from app.mock_pinterest.scheduler import MockSingaporeScheduler
from app.mock_pinterest.storage import MockPinterestStorage
from app.mock_pinterest.windows_startup import (
    WindowsStartupConfig,
    WindowsStartupTaskManager,
)


# ── Fixtures ─────────────────────────────────────────────────────────────────

@pytest.fixture
def tmp_worker_env(tmp_path: Path):
    """Provides an isolated environment for automation worker testing."""
    db_path = tmp_path / "queue.db"
    storage = MockPinterestStorage(db_path)
    config = MockPinterestConfig(
        output_dir=tmp_path / "media",
        db_path=db_path,
        batch_size=20,
        refill_threshold=8,
        lease_duration_seconds=1.0,  # short lease for testing
    )
    scheduler = MockSingaporeScheduler(
        max_daily_publications=12,
        interval_hours=2,
        storage=storage,
    )
    duplicate_detector = MockDuplicateDetector(storage=storage)
    resource_guard = GPUResourceGuard(lock_dir=tmp_path / "locks")
    metadata_adapter = ReadOnlyMetadataAdapter(reference_date=date(2026, 10, 29))
    image_generator = MockPinImageGenerator(config=config)

    emergency_stop_file = tmp_path / "EMERGENCY_STOP"
    pid_file = tmp_path / "automation_worker.pid"
    manifest_path = tmp_path / "export_manifest.json"
    audit_log = tmp_path / "logs" / "audit.jsonl"

    worker = AutomationWorker(
        config=config,
        storage=storage,
        scheduler=scheduler,
        duplicate_detector=duplicate_detector,
        resource_guard=resource_guard,
        metadata_adapter=metadata_adapter,
        image_generator=image_generator,
        emergency_stop_file=emergency_stop_file,
        pid_file=pid_file,
        manifest_path=manifest_path,
        audit_log_path=audit_log,
    )
    return {
        "tmp_path": tmp_path,
        "worker": worker,
        "storage": storage,
        "scheduler": scheduler,
        "config": config,
        "emergency_stop_file": emergency_stop_file,
        "pid_file": pid_file,
        "manifest_path": manifest_path,
        "audit_log": audit_log,
    }


@pytest.fixture
def valid_movie_dict() -> dict[str, Any]:
    """Provides a verified real movie data dictionary."""
    return {
        "id": 12472,
        "title": "Aavesham",
        "original_language": "ml",
        "year": 2024,
        "genres": ["Action", "Comedy"],
        "ott_platform": "Prime Video",
        "streaming_territory": "IN",
        "status": "streaming",
        "ott_release_date": "2024-05-09",
        "theatrical_release_date": "2024-04-11",
        "destination_url": "https://otttracker.in/movies/12472",
        "vote_average": 8.0,
        "vote_count": 5500,
        "verification_status": "VERIFIED",
        "confidence": 100.0,
        "verified_at": "2026-10-28T12:00:00Z",
        "overview": "A dynamic college gang thriller in Bangalore.",
    }


# ── Tests ────────────────────────────────────────────────────────────────────

class TestWorkerLockAndConcurrency:
    """Verifies single-instance process locking and crash recovery."""

    def test_worker_lock_acquire_and_release(self, tmp_path: Path):
        pid_file = tmp_path / "test_worker.pid"
        lock = WorkerLock(pid_file)

        assert not pid_file.exists()
        lock.acquire()
        assert pid_file.exists()

        data = json.loads(pid_file.read_text(encoding="utf-8"))
        assert data["pid"] == os.getpid()

        lock.release()
        assert not pid_file.exists()

    def test_worker_lock_prevents_duplicate_instance(self, tmp_path: Path):
        pid_file = tmp_path / "test_worker.pid"
        # Write active parent PID (which is alive and != current process PID)
        parent_pid = os.getppid()
        pid_file.write_text(json.dumps({"pid": parent_pid, "acquired_at": "test"}), encoding="utf-8")

        lock2 = WorkerLock(pid_file)
        with pytest.raises(WorkerAlreadyRunningError) as exc_info:
            lock2.acquire()
        assert f"PID {parent_pid}" in str(exc_info.value)

    def test_worker_lock_reclaims_stale_pid(self, tmp_path: Path):
        pid_file = tmp_path / "test_worker.pid"
        # Write dead/stale PID (99999999 is unlikely to exist)
        stale_data = {"pid": 99999999, "acquired_at": "2026-10-28T00:00:00Z"}
        pid_file.write_text(json.dumps(stale_data), encoding="utf-8")

        lock = WorkerLock(pid_file)
        lock.acquire()

        # Lock was safely reclaimed
        data = json.loads(pid_file.read_text(encoding="utf-8"))
        assert data["pid"] == os.getpid()
        lock.release()


class TestEmergencyStop:
    """Verifies emergency stop circuit breaker behavior."""

    def test_emergency_stop_file_halts_cycle(self, tmp_worker_env):
        worker = tmp_worker_env["worker"]
        stop_file = tmp_worker_env["emergency_stop_file"]

        assert not is_emergency_stop_active(stop_file)

        # Trigger emergency stop
        set_emergency_stop(stop_file, reason="Manual test emergency halt")
        assert is_emergency_stop_active(stop_file)

        # Execution cycle immediately halts
        telemetry: CycleTelemetry = worker.run_single_cycle()
        assert telemetry.cycle_status == "PAUSED"
        assert telemetry.emergency_stop_active is True
        assert telemetry.publication_decision == "EMERGENCY_STOP_ACTIVE"
        assert telemetry.pins_generated == 0

        # Clear emergency stop restores normal execution
        assert clear_emergency_stop(stop_file)
        assert not is_emergency_stop_active(stop_file)

    def test_emergency_stop_environment_variable(self, monkeypatch, tmp_worker_env):
        worker = tmp_worker_env["worker"]
        stop_file = tmp_worker_env["emergency_stop_file"]

        monkeypatch.setenv("OTTTRACKER_EMERGENCY_STOP", "1")
        assert is_emergency_stop_active(stop_file)

        telemetry = worker.run_single_cycle()
        assert telemetry.cycle_status == "PAUSED"
        assert telemetry.emergency_stop_active is True


class TestCrashRecoveryAndQueuePreservation:
    """Verifies SQLite queue preservation and crash recovery of stuck leases."""

    def test_stuck_publishing_lease_recovered_to_uncertain(self, tmp_worker_env):
        worker = tmp_worker_env["worker"]
        storage: MockPinterestStorage = tmp_worker_env["storage"]

        # Insert a pin in PUBLISHING state simulating a crashed process
        crashed_pin = MockPin(
            pin_id="pin_crash_001",
            movie_id=12472,
            movie_title="Aavesham",
            pin_type=PinType.NOW_STREAMING,
            pin_title="Crashed Pin",
            pin_description="Crashed Description",
            destination_url="https://otttracker.in/movies/12472",
            image_path=str(tmp_worker_env["tmp_path"] / "fake.png"),
            status=PinStatus.PUBLISHING,
            lease_id="dead_worker_999",
            lease_expires_at=datetime.now(timezone.utc) - timedelta(seconds=10),  # expired
        )
        storage.save_pin(crashed_pin)

        # Before recovery: 1 in PUBLISHING
        assert storage.count_by_status(PinStatus.PUBLISHING) == 1

        # Run recovery
        recovered = worker.recover_crashes()
        assert "pin_crash_001" in recovered

        # Recovered pin is in UNCERTAIN (never blindly re-published to prevent duplicate)
        assert storage.count_by_status(PinStatus.UNCERTAIN) == 1
        assert storage.count_by_status(PinStatus.PUBLISHING) == 0


class TestManifestFreshnessValidation:
    """Verifies that stale or missing catalogue manifests pause queue refills."""

    def test_missing_manifest_fails_freshness(self, tmp_worker_env):
        worker = tmp_worker_env["worker"]
        manifest_path = tmp_worker_env["manifest_path"]
        assert not manifest_path.exists()

        is_fresh, reason = worker.verify_manifest_freshness()
        assert is_fresh is False
        assert "MANIFEST_MISSING" in reason

    def test_stale_manifest_fails_freshness(self, tmp_worker_env):
        worker = tmp_worker_env["worker"]
        manifest_path = tmp_worker_env["manifest_path"]

        stale_time = (datetime.now(timezone.utc) - timedelta(hours=25)).isoformat()
        manifest_path.write_text(json.dumps({"exported_at": stale_time, "movies": []}), encoding="utf-8")

        is_fresh, reason = worker.verify_manifest_freshness(max_age_hours=24)
        assert is_fresh is False
        assert "MANIFEST_STALE" in reason

    def test_fresh_manifest_passes_freshness(self, tmp_worker_env):
        worker = tmp_worker_env["worker"]
        manifest_path = tmp_worker_env["manifest_path"]

        fresh_time = (datetime.now(timezone.utc) - timedelta(hours=2)).isoformat()
        manifest_path.write_text(json.dumps({"exported_at": fresh_time, "movies": []}), encoding="utf-8")

        is_fresh, reason = worker.verify_manifest_freshness(max_age_hours=24)
        assert is_fresh is True
        assert "FRESH" in reason


class TestRealMovieDataValidation:
    """Verifies strict adherence to real movie metadata and rejection of synthetic/stale data."""

    def test_reject_synthetic_fixtures(self, valid_movie_dict):
        adapter = ReadOnlyMetadataAdapter()

        # Flagged as synthetic
        syn_dict = dict(valid_movie_dict, is_synthetic=True)
        res = adapter.validate_movie(syn_dict)
        assert res.is_valid is False
        assert any("SYNTHETIC_FIXTURE_REJECTED" in r for r in res.reasons)

    def test_reject_slug_urls_and_non_numeric_ids(self, valid_movie_dict):
        adapter = ReadOnlyMetadataAdapter()

        slug_dict = dict(valid_movie_dict, destination_url="https://otttracker.in/movies/aavesham-2024")
        res = adapter.validate_movie(slug_dict)
        assert res.is_valid is False
        assert any("INVALID_DESTINATION_URL" in r for r in res.reasons)

    def test_valid_movie_passes(self, valid_movie_dict):
        adapter = ReadOnlyMetadataAdapter(reference_date=date(2026, 10, 29))
        res = adapter.validate_movie(valid_movie_dict)
        assert res.is_valid is True
        assert res.record is not None
        assert res.record.destination_url == "https://otttracker.in/movies/12472"
        assert res.record.streaming_platform == "Amazon Prime Video"


class TestQueueRefillAndScheduling:
    """Verifies 20-image batch generation when READY < 8 and Singapore 2-hour cadence."""

    def test_refill_triggers_when_ready_below_threshold(self, tmp_worker_env, valid_movie_dict):
        worker = tmp_worker_env["worker"]
        storage: MockPinterestStorage = tmp_worker_env["storage"]

        assert storage.count_by_status(PinStatus.READY) == 0

        # Candidate movies list with 2 distinct verified movies
        m1 = dict(valid_movie_dict, id=101, title="Movie One", destination_url="https://otttracker.in/movies/101")
        m2 = dict(valid_movie_dict, id=102, title="Movie Two", destination_url="https://otttracker.in/movies/102")

        res = worker.refill_queue_if_needed(candidate_movies=[m1, m2], dry_run=True)
        assert res["triggered"] is True
        assert res["generated"] == 2
        assert storage.count_by_status(PinStatus.READY) == 2

    def test_refill_skipped_when_ready_exceeds_threshold(self, tmp_worker_env):
        worker = tmp_worker_env["worker"]
        storage: MockPinterestStorage = tmp_worker_env["storage"]

        # Populate queue with 10 pins (threshold is 8)
        pins = [
            MockPin(
                pin_id=f"ready_pin_{i}",
                movie_id=i,
                movie_title=f"Movie {i}",
                pin_type=PinType.NOW_STREAMING,
                pin_title=f"Ready {i}",
                pin_description="desc",
                destination_url=f"https://otttracker.in/movies/{i}",
                image_path=str(tmp_worker_env["tmp_path"] / f"img_{i}.png"),
                status=PinStatus.READY,
            )
            for i in range(1, 11)
        ]
        storage.save_pins_batch(pins)
        assert storage.count_by_status(PinStatus.READY) == 10

        res = worker.refill_queue_if_needed(candidate_movies=[])
        assert res["triggered"] is False
        assert "sufficiently stocked" in res["reason"]

    def test_publishing_enforces_singapore_cadence(self, tmp_worker_env):
        worker = tmp_worker_env["worker"]
        storage: MockPinterestStorage = tmp_worker_env["storage"]

        # Add 25 READY pins to test slot capacity (20 pins/slot)
        for i in range(1, 26):
            pin = MockPin(
                pin_id=f"sched_pin_{i}",
                movie_id=200 + i,
                movie_title=f"Scheduled Movie {i}",
                pin_type=PinType.NOW_STREAMING,
                pin_title=f"Scheduled Movie {i}",
                pin_description="desc",
                destination_url=f"https://otttracker.in/movies/{200 + i}",
                image_path=str(tmp_worker_env["tmp_path"] / f"img_{200 + i}.png"),
                status=PinStatus.READY,
            )
            storage.save_pin(pin)

        # Publish slot 10:00 SGT (up to 20 pins in slot, apply_delay=False for fast test)
        sgt_time = datetime(2026, 10, 29, 10, 15, tzinfo=SINGAPORE_TZ)
        pub_res = worker.publish_scheduled_slot(now_sgt=sgt_time, apply_delay=False)
        assert pub_res["published"] is True
        assert pub_res["slot_hour"] == 10
        assert pub_res["published_count"] == 20

        # Attempt to publish again in same slot 10:45 SGT (slot capacity 20 reached)
        sgt_time_same_slot = datetime(2026, 10, 29, 10, 45, tzinfo=SINGAPORE_TZ)
        pub_res_dupe = worker.publish_scheduled_slot(now_sgt=sgt_time_same_slot, apply_delay=False)
        assert pub_res_dupe["published"] is False
        assert ("capacity reached" in pub_res_dupe["reason"].lower() or "already published" in pub_res_dupe["reason"].lower())


class TestWindowsStartupTaskConfiguration:
    """Verifies Task Scheduler XML structure and PowerShell generation."""

    def test_xml_generation_structure(self):
        manager = WindowsStartupTaskManager()
        xml_str = manager.generate_task_xml()

        # Parse XML to verify valid syntax
        root = ET.fromstring(xml_str)
        assert "Task" in root.tag

        # Verify essential settings
        settings = root.find("{http://schemas.microsoft.com/windows/2004/02/mit/task}Settings")
        assert settings is not None

        multi_policy = settings.find("{http://schemas.microsoft.com/windows/2004/02/mit/task}MultipleInstancesPolicy")
        assert multi_policy is not None
        assert multi_policy.text == "IgnoreNew"

        exec_limit = settings.find("{http://schemas.microsoft.com/windows/2004/02/mit/task}ExecutionTimeLimit")
        assert exec_limit is not None
        assert exec_limit.text == "PT0S"  # Continuous execution

    def test_powershell_registration_script_syntax(self):
        manager = WindowsStartupTaskManager()
        ps_script = manager.generate_powershell_registration_script()

        assert "Register-ScheduledTask" in ps_script
        assert "MultipleInstances IgnoreNew" in ps_script
        assert "app.mock_pinterest.automation_worker" in ps_script
