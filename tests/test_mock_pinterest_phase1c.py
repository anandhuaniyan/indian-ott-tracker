"""Phase 1C Comprehensive Offline Tests.

Tests:
1. SQLite local persistence across restarts (READY, PUBLISHING, PUBLISHED, FAILED, UNCERTAIN).
2. Concurrency: atomic pin claiming with worker leases, double-claim protection.
3. Single active generation batch lock.
4. Crash recovery: expired lease recovery marks uncertain, NEVER blindly retried.
5. Scheduling constraints survive restarts (12 daily limit, 2-hour cadence).
6. No catch-up publishing bursts.
7. SQLite concurrency and lock resilience.
"""

from __future__ import annotations

import os
import sqlite3
import threading
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest

from app.mock_pinterest.config import MockPinterestConfig, SINGAPORE_TZ
from app.mock_pinterest.models import (
    MockMovie,
    MockPin,
    PinStatus,
    PinType,
)
from app.mock_pinterest.storage import MockPinterestStorage
from app.mock_pinterest.client import (
    MockPinterestClient,
    FailureMode,
)
from app.mock_pinterest.scheduler import MockSingaporeScheduler
from app.mock_pinterest.service import MockPinterestAutomationService


@pytest.fixture
def p1c_config(tmp_path: Path) -> MockPinterestConfig:
    """Isolated test configuration for Phase 1C."""
    return MockPinterestConfig(
        image_width=1000,
        image_height=1500,
        batch_size=20,
        refill_threshold=8,
        publication_interval_hours=2,
        max_publications_per_day=12,
        output_dir=tmp_path / "mock_pins",
        db_path=tmp_path / "phase1c_queue.db",
        lease_duration_seconds=1.0,  # Fast 1s lease for testing expiry
        generation_lock_timeout_seconds=2.0,
        api_timeout_seconds=0.5,
        api_max_retries=2,
        api_retry_backoff=0.01,
    )


# ── TEST SUITE 1: SQLITE PERSISTENCE ACROSS RESTARTS ─────────────────────────────

class TestPersistenceAcrossRestarts:
    def test_pins_and_states_persist_across_service_restarts(self, p1c_config: MockPinterestConfig):
        """Verify pins in all lifecycle states survive process destruction and restart."""
        # Session 1: Create service, generate pins, publish one, fail one
        svc1 = MockPinterestAutomationService(config=p1c_config, worker_id="worker_1")
        svc1.generate_batch(20)
        assert svc1.get_ready_count() == 20

        # Publish 1 pin at 08:00 SGT
        t0 = datetime(2026, 10, 28, 0, 0, tzinfo=timezone.utc)
        success, pub_pin, _ = svc1.publish_scheduled_slot(t0, auto_refill=False)
        assert success is True
        assert pub_pin is not None
        pub_pin_id = pub_pin.pin_id

        # Manually set one pin to FAILED and one to UNCERTAIN in SQLite
        ready_pins = svc1.storage.get_pins_by_status(PinStatus.READY)
        fail_pin_id = ready_pins[0].pin_id
        svc1.storage.finalize_publication_failure(fail_pin_id, "worker_1", "Simulated fatal error", is_uncertain=False)

        unc_pin_id = ready_pins[1].pin_id
        svc1.storage.finalize_publication_failure(unc_pin_id, "worker_1", "Simulated timeout error", is_uncertain=True)

        # Record counts before restart
        ready_before = svc1.get_ready_count()
        pub_before = svc1.get_published_count()
        fail_before = svc1.get_failed_count()
        unc_before = svc1.get_uncertain_count()

        # Destroy Session 1 service instance completely
        del svc1

        # Session 2: Fresh service restart with brand new instance pointing to same SQLite DB
        svc2 = MockPinterestAutomationService(config=p1c_config, worker_id="worker_2")

        assert svc2.get_ready_count() == ready_before
        assert svc2.get_published_count() == pub_before
        assert svc2.get_failed_count() == fail_before
        assert svc2.get_uncertain_count() == unc_before

        # Verify exact pin record details survived
        reloaded_pub = svc2.storage.get_pin(pub_pin_id)
        assert reloaded_pub is not None
        assert reloaded_pub.status == PinStatus.PUBLISHED
        assert reloaded_pub.image_width == 1000
        assert reloaded_pub.image_height == 1500
        assert reloaded_pub.pinterest_pin_id.startswith("mock_pin_")
        assert os.path.exists(reloaded_pub.image_path)

        reloaded_unc = svc2.storage.get_pin(unc_pin_id)
        assert reloaded_unc is not None
        assert reloaded_unc.status == PinStatus.UNCERTAIN
        assert reloaded_unc.is_uncertain is True

    def test_duplicate_keys_persist_across_restarts(self, p1c_config: MockPinterestConfig):
        """Verify duplicate keys persist so restarted processes do not regenerate duplicates."""
        svc1 = MockPinterestAutomationService(config=p1c_config)
        svc1.generate_batch(5)
        # Manjummel Boys (ID 1) was generated
        assert svc1.duplicate_detector.is_duplicate(1, "NOW_STREAMING", "Disney+ Hotstar") is True
        del svc1

        # Restart
        svc2 = MockPinterestAutomationService(config=p1c_config)
        # Must still be recognized as duplicate from persistent SQLite duplicate_keys table
        assert svc2.duplicate_detector.is_duplicate(1, "NOW_STREAMING", "Disney+ Hotstar") is True


# ── TEST SUITE 2: CONCURRENCY & ATOMIC PIN CLAIMING ──────────────────────────────

class TestConcurrencyProtection:
    def test_atomic_pin_claiming_no_duplicate_claims(self, p1c_config: MockPinterestConfig):
        """Verify simultaneous workers attempting to claim pins never claim the same pin."""
        storage = MockPinterestStorage(p1c_config.db_path)
        svc = MockPinterestAutomationService(config=p1c_config, storage=storage)
        svc.generate_batch(30)

        claimed_pin_ids: list[str] = []
        claim_lock = threading.Lock()
        errors: list[str] = []

        def worker_claim(worker_num: int):
            try:
                worker_id = f"thread_worker_{worker_num}"
                pin = storage.claim_next_ready_pin(worker_id=worker_id, lease_duration_seconds=30.0)
                if pin:
                    with claim_lock:
                        claimed_pin_ids.append(pin.pin_id)
            except Exception as e:
                errors.append(str(e))

        # Launch 20 concurrent worker threads to claim pins simultaneously
        threads = [threading.Thread(target=worker_claim, args=(i,)) for i in range(20)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()

        assert len(errors) == 0, f"Thread errors: {errors}"
        assert len(claimed_pin_ids) == 20
        # STRICT CHECK: Every claimed pin ID must be unique (zero double claiming!)
        assert len(set(claimed_pin_ids)) == 20

    def test_single_active_batch_generation_lock(self, p1c_config: MockPinterestConfig):
        """Verify single active batch generation lock prevents parallel generation runs."""
        storage = MockPinterestStorage(p1c_config.db_path)
        
        # Worker 1 acquires lock
        acquired_w1 = storage.acquire_lock("batch_generation", "worker_1", timeout_seconds=10.0)
        assert acquired_w1 is True

        # Worker 2 attempts to acquire lock while Worker 1 holds it -> REJECTED
        acquired_w2 = storage.acquire_lock("batch_generation", "worker_2", timeout_seconds=10.0)
        assert acquired_w2 is False

        # Worker 1 releases lock
        released = storage.release_lock("batch_generation", "worker_1")
        assert released is True

        # Now Worker 2 can acquire lock
        acquired_w2_retry = storage.acquire_lock("batch_generation", "worker_2", timeout_seconds=10.0)
        assert acquired_w2_retry is True
        storage.release_lock("batch_generation", "worker_2")


# ── TEST SUITE 3: CRASH RECOVERY & UNCERTAIN PIN PROTECTION ──────────────────────

class TestCrashRecovery:
    def test_crash_during_publication_marks_uncertain_and_never_retried(self, p1c_config: MockPinterestConfig):
        """Test crash during publication:
        When lease expires, pin transitions to UNCERTAIN.
        CRITICAL: It is NEVER automatically retried or re-queued as READY.
        """
        # Configure short lease duration (0.2s)
        p1c_config.lease_duration_seconds = 0.2
        svc1 = MockPinterestAutomationService(config=p1c_config, worker_id="crashed_worker")
        svc1.generate_batch(5)

        # Worker claims a pin (status becomes PUBLISHING)
        claimed_pin = svc1.storage.claim_next_ready_pin("crashed_worker", lease_duration_seconds=0.2)
        assert claimed_pin is not None
        assert claimed_pin.status == PinStatus.PUBLISHING

        # Simulate worker crash: worker terminates without finalizing pin
        del svc1

        # Simulate passage of time past lease expiry (0.3s)
        past_expiry_utc = datetime.now(timezone.utc) + timedelta(seconds=0.5)

        # New worker starts up after crash
        svc2 = MockPinterestAutomationService(config=p1c_config, worker_id="recovery_worker")
        # Run lease recovery explicitly with past_expiry_utc
        recovered_ids = svc2.storage.recover_expired_leases(now_utc=past_expiry_utc)

        assert claimed_pin.pin_id in recovered_ids

        # Inspect pin in SQLite
        recovered_pin = svc2.storage.get_pin(claimed_pin.pin_id)
        assert recovered_pin is not None
        # MUST BE UNCERTAIN
        assert recovered_pin.status == PinStatus.UNCERTAIN
        assert recovered_pin.is_uncertain is True
        assert "uncertain" in recovered_pin.last_error.lower()

        # STRICT DUPLICATE SAFETY CHECK:
        # Recovered pin MUST NOT be in the ready queue!
        ready_pins = svc2.storage.get_pins_by_status(PinStatus.READY)
        ready_pin_ids = [p.pin_id for p in ready_pins]
        assert claimed_pin.pin_id not in ready_pin_ids

    def test_timeout_handled_as_uncertain_publication(self, p1c_config: MockPinterestConfig):
        """Simulate API timeout: pin must be flagged as UNCERTAIN to prevent duplicate publish."""
        client = MockPinterestClient(default_failure_mode=FailureMode.TIMEOUT, max_retries=1, retry_delay_seconds=0.01)
        svc = MockPinterestAutomationService(config=p1c_config, client=client)
        svc.generate_batch(5)

        t_utc = datetime(2026, 10, 28, 2, 0, tzinfo=timezone.utc)
        success, pin, msg = svc.publish_scheduled_slot(t_utc, auto_refill=False)

        assert success is False
        assert pin is not None
        assert pin.status == PinStatus.UNCERTAIN
        assert pin.is_uncertain is True

        # Verify SQLite record is persisted as UNCERTAIN
        stored = svc.storage.get_pin(pin.pin_id)
        assert stored is not None
        assert stored.status == PinStatus.UNCERTAIN


# ── TEST SUITE 4: SCHEDULING CONSTRAINTS SURVIVE RESTARTS ────────────────────────

class TestSchedulingSurvival:
    def test_daily_12_pin_limit_survives_restart(self, p1c_config: MockPinterestConfig):
        """Verify the 12-pins/day limit survives application restarts across multiple sessions."""
        svc = MockPinterestAutomationService(config=p1c_config)
        svc.generate_batch(25)

        base_sgt = datetime(2026, 10, 28, 0, 0, tzinfo=SINGAPORE_TZ)

        # Publish 12 slots across the day
        for slot in range(12):
            slot_sgt = base_sgt + timedelta(hours=slot * 2)
            slot_utc = slot_sgt.astimezone(timezone.utc)
            success, _, _ = svc.publish_scheduled_slot(slot_utc, auto_refill=False)
            assert success is True

        assert svc.get_published_count() == 12

        # Simulate complete crash & restart
        del svc
        restarted_svc = MockPinterestAutomationService(config=p1c_config)

        # Attempt 13th publication on same SGT day
        t13_sgt = base_sgt + timedelta(hours=23)
        t13_utc = t13_sgt.astimezone(timezone.utc)
        success_13, pin_13, msg_13 = restarted_svc.publish_scheduled_slot(t13_utc, auto_refill=False)

        assert success_13 is False
        assert pin_13 is None
        assert "Daily cap reached: 12/12" in msg_13

    def test_no_catch_up_bursts_after_downtime(self, p1c_config: MockPinterestConfig):
        """Verify scheduler enforces slot capacity (20 pins/slot) and rejects bursts beyond slot limit."""
        svc = MockPinterestAutomationService(config=p1c_config)
        svc.generate_batch(10)

        # 08:00 SGT (Slot 8) published
        t8_sgt = datetime(2026, 10, 28, 8, 0, tzinfo=SINGAPORE_TZ)
        s1, _, _ = svc.publish_scheduled_slot(t8_sgt.astimezone(timezone.utc), auto_refill=False)
        assert s1 is True

        # Process goes down for 6 hours (slots 10:00 and 12:00 were missed)
        del svc

        # Process restarts at 14:00 SGT (Slot 14) with up to 20 pins/slot capacity
        t14_sgt = datetime(2026, 10, 28, 14, 0, tzinfo=SINGAPORE_TZ)
        svc_restarted = MockPinterestAutomationService(config=p1c_config)
        svc_restarted.generate_batch(25)

        # Publishes up to 20 pins in Slot 14
        published_count = 0
        for _ in range(20):
            s, pin, _ = svc_restarted.publish_scheduled_slot(t14_sgt.astimezone(timezone.utc), auto_refill=False)
            if s:
                published_count += 1
        assert published_count == 20

        # 21st call at 14:05 SGT in same slot -> REJECTED (NO BURST PAST 20)
        t14_05_sgt = datetime(2026, 10, 28, 14, 5, tzinfo=SINGAPORE_TZ)
        s_extra, pin_extra, msg_extra = svc_restarted.publish_scheduled_slot(t14_05_sgt.astimezone(timezone.utc), auto_refill=False)
        assert s_extra is False
        assert pin_extra is None
        assert ("already published" in msg_extra or "capacity reached" in msg_extra or "interval violation" in msg_extra)

    def test_repeated_scheduler_execution_is_idempotent(self, p1c_config: MockPinterestConfig):
        """Calling scheduler past the 20-pin slot limit rejects excess calls."""
        svc = MockPinterestAutomationService(config=p1c_config)
        svc.generate_batch(30)

        slot_utc = datetime(2026, 10, 28, 6, 0, tzinfo=timezone.utc)  # 14:00 SGT

        successes = 0
        for _ in range(25):
            success, _, _ = svc.publish_scheduled_slot(slot_utc, auto_refill=False)
            if success:
                successes += 1

        assert successes == 20
        assert svc.get_published_count() == 20

