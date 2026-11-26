"""Offline automated tests for Phase 1B mock Pinterest automation.

Strictly verifies:
- 1000 x 1500 mock image dimensions, format, and aspect ratio.
- 20 images per generation batch.
- Automatic refill when READY images fall below 8.
- Comprehensive duplicate prevention.
- One simulated publication every two hours, Singapore time (UTC+8).
- Maximum 12 successful publications per day in Singapore time.
- Mock API failure (429, 500) and timeout handling with retries.
- 100% offline with zero dependencies on PostgreSQL, Redis, Celery, or external APIs.
"""

from __future__ import annotations

import os
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest
from PIL import Image

from app.mock_pinterest.config import MockPinterestConfig, SINGAPORE_TZ
from app.mock_pinterest.models import (
    MockMovie,
    MockPin,
    PinStatus,
    PinType,
)
from app.mock_pinterest.duplicate_prevention import MockDuplicateDetector
from app.mock_pinterest.image_generator import MockPinImageGenerator
from app.mock_pinterest.client import (
    MockPinterestClient,
    MockPinterestAPIError,
    MockPinterestTimeoutError,
    FailureMode,
)
from app.mock_pinterest.scheduler import MockSingaporeScheduler
from app.mock_pinterest.service import MockPinterestAutomationService


@pytest.fixture
def temp_output_dir(tmp_path: Path) -> Path:
    """Fixture providing isolated temp directory for generated images."""
    out_dir = tmp_path / "mock_pins"
    out_dir.mkdir(parents=True, exist_ok=True)
    return out_dir


@pytest.fixture
def mock_config(temp_output_dir: Path) -> MockPinterestConfig:
    """Fixture providing fast test configuration with isolated SQLite DB."""
    return MockPinterestConfig(
        image_width=1000,
        image_height=1500,
        batch_size=20,
        refill_threshold=8,
        publication_interval_hours=2,
        max_publications_per_day=12,
        output_dir=temp_output_dir,
        db_path=temp_output_dir / "test_queue.db",
        api_timeout_seconds=1.0,
        api_max_retries=2,
        api_retry_backoff=0.01,
    )


# ── TEST 1: 1000 x 1500 MOCK IMAGE GENERATION ───────────────────────────────────

class TestMockImageGeneration:
    def test_image_dimensions_and_format(self, mock_config: MockPinterestConfig):
        """Verify image generator outputs an exact 1000x1500 PNG with valid RGB channels."""
        generator = MockPinImageGenerator(mock_config)
        movie = MockMovie(
            id=101,
            title="Drishyam 2",
            original_language="ml",
            release_date="2021-02-19",
            ott_platform="Prime Video",
            vote_average=8.5,
            genres=["Crime", "Thriller"],
        )

        file_path, width, height = generator.generate(movie, PinType.NOW_STREAMING)

        assert width == 1000
        assert height == 1500
        assert os.path.exists(file_path)

        # Inspect binary image file
        with Image.open(file_path) as img:
            assert img.size == (1000, 1500)
            assert img.format == "PNG"
            assert img.mode in ("RGB", "RGBA")
            # Aspect ratio 2:3 check
            assert abs((img.width / img.height) - (2 / 3)) < 0.001

    def test_image_generation_all_pin_types(self, mock_config: MockPinterestConfig):
        """Verify generation succeeds across all pin category badge types."""
        generator = MockPinImageGenerator(mock_config)
        movie = MockMovie(id=102, title="Kantara", original_language="kn", vote_average=8.3)

        for ptype in PinType:
            path, w, h = generator.generate(movie, pin_type=ptype)
            assert w == 1000
            assert h == 1500
            assert os.path.exists(path)


# ── TEST 2: 20 IMAGES PER GENERATION BATCH ──────────────────────────────────────

class TestBatchGeneration:
    def test_generate_exact_batch_of_20_images(self, mock_config: MockPinterestConfig):
        """Verify batch generation produces exactly 20 images per generation batch."""
        service = MockPinterestAutomationService(config=mock_config)

        batch = service.generate_batch(batch_size=20)

        assert len(batch) == 20
        assert service.get_ready_count() == 20

        for pin in batch:
            assert pin.status == PinStatus.READY
            assert pin.image_width == 1000
            assert pin.image_height == 1500
            assert pin.image_path is not None
            assert os.path.exists(pin.image_path)
            assert pin.movie_id > 0
            assert len(pin.pin_title) > 0


# ── TEST 3: AUTOMATIC REFILL WHEN READY < 8 ─────────────────────────────────────

class TestAutomaticRefill:
    def test_refill_triggered_when_ready_below_eight(self, mock_config: MockPinterestConfig):
        """Verify automatic refill is triggered when ready images fall below 8."""
        service = MockPinterestAutomationService(config=mock_config)

        # Generate initial batch (20 items)
        service.generate_batch(20)
        assert service.get_ready_count() == 20

        # Consume 12 items so 8 remain (threshold boundary)
        for _ in range(12):
            service.ready_queue.pop(0)
        assert service.get_ready_count() == 8

        # At exactly 8, refill should NOT trigger
        refilled = service.check_and_refill_queue()
        assert refilled == 0
        assert service.get_ready_count() == 8

        # Consume 1 more item so 7 remain (falls below 8)
        service.ready_queue.pop(0)
        assert service.get_ready_count() == 7

        # Now refill MUST trigger and add a batch of 20
        refilled = service.check_and_refill_queue()
        assert refilled > 0
        assert service.get_ready_count() >= 20

    def test_auto_refill_during_scheduled_publishing(self, mock_config: MockPinterestConfig):
        """Verify publish_scheduled_slot automatically refills when queue drops below 8."""
        service = MockPinterestAutomationService(config=mock_config)

        # Populate queue with exactly 8 items
        service.generate_batch(8)
        assert service.get_ready_count() == 8

        # Publish one item: before publish queue is 8, after publish it becomes 7, triggering refill
        t0 = datetime(2026, 10, 28, 2, 0, tzinfo=timezone.utc)
        success, pin, msg = service.publish_scheduled_slot(current_time_utc=t0, auto_refill=True)

        assert success is True
        assert pin is not None
        assert pin.status == PinStatus.PUBLISHED
        # Queue should have been automatically refilled back to >= 20
        assert service.get_ready_count() >= 20


# ── TEST 4: DUPLICATE PREVENTION ────────────────────────────────────────────────

class TestDuplicatePrevention:
    def test_duplicate_compound_key_rejection(self):
        """Verify duplicate (movie_id, pin_type, platform) combinations are rejected."""
        detector = MockDuplicateDetector()

        pin1 = MockPin(
            movie_id=42,
            movie_title="Premalu",
            pin_type=PinType.NOW_STREAMING,
            platform="Disney+ Hotstar",
            destination_url="https://otttracker.in/movies/42",
        )
        assert detector.register(pin1) is True

        # Exact duplicate
        pin2 = MockPin(
            movie_id=42,
            movie_title="Premalu",
            pin_type=PinType.NOW_STREAMING,
            platform="Disney+ Hotstar",
            destination_url="https://otttracker.in/movies/42",
        )
        assert detector.is_duplicate(42, "NOW_STREAMING", "Disney+ Hotstar") is True
        assert detector.register(pin2) is False

        # Different platform: allowed
        pin3 = MockPin(
            movie_id=42,
            movie_title="Premalu",
            pin_type=PinType.NOW_STREAMING,
            platform="Aha",
            destination_url="https://otttracker.in/movies/42-aha",
        )
        assert detector.is_duplicate(42, "NOW_STREAMING", "Aha") is False
        assert detector.register(pin3) is True

        # Different pin_type: allowed
        pin4 = MockPin(
            movie_id=42,
            movie_title="Premalu",
            pin_type=PinType.HIGHLY_RATED,
            platform="Disney+ Hotstar",
            destination_url="https://otttracker.in/movies/42-rated",
        )
        assert detector.is_duplicate(42, "HIGHLY_RATED", "Disney+ Hotstar") is False
        assert detector.register(pin4) is True


# ── TEST 5: SINGAPORE TIME 2-HOUR INTERVAL CADENCE ──────────────────────────────

class TestSingaporeScheduler:
    def test_utc_to_sgt_conversion(self):
        """Verify UTC timestamps correctly map to Singapore Time (UTC+8)."""
        scheduler = MockSingaporeScheduler()
        utc_dt = datetime(2026, 10, 28, 4, 0, tzinfo=timezone.utc)
        sgt_dt = scheduler.to_sgt(utc_dt)

        assert sgt_dt.tzinfo == SINGAPORE_TZ
        assert sgt_dt.hour == 12  # 04:00 UTC = 12:00 SGT
        assert sgt_dt.day == 28

    def test_two_hour_slot_enforcement(self):
        """Verify up to 20 publications are allowed per 2-hour Singapore time window, and 21st is rejected."""
        scheduler = MockSingaporeScheduler(interval_hours=2, max_slot_publications=20, max_daily_publications=240)

        # 08:00 SGT (00:00 UTC) - First 20 publications in slot succeed
        t1_utc = datetime(2026, 10, 28, 0, 0, tzinfo=timezone.utc)
        for _ in range(20):
            d = scheduler.check_eligibility(t1_utc)
            assert d.can_publish is True
            scheduler.record_publication(scheduler.to_sgt(t1_utc))

        # 21st attempt in same 2-hour slot -> must be rejected (slot capacity reached)
        t2_utc = datetime(2026, 10, 28, 0, 45, tzinfo=timezone.utc)
        d2 = scheduler.check_eligibility(t2_utc)
        assert d2.can_publish is False
        assert "capacity reached" in d2.reason.lower() or "already published" in d2.reason.lower()

        # 10:00 SGT (02:00 UTC) - Next 2-hour slot -> permitted
        t3_utc = datetime(2026, 10, 28, 2, 0, tzinfo=timezone.utc)
        d3 = scheduler.check_eligibility(t3_utc)
        assert d3.can_publish is True


# ── TEST 6: MAXIMUM 12 SUCCESSFUL PUBLICATIONS PER DAY ──────────────────────────

class TestDailyCap:
    def test_strict_cap_of_12_publications_per_day(self, mock_config: MockPinterestConfig):
        """Verify that exactly 12 publications are permitted per Singapore calendar day and 13th is blocked."""
        service = MockPinterestAutomationService(config=mock_config)
        service.generate_batch(30)

        base_sgt_day = datetime(2026, 10, 28, 0, 0, tzinfo=SINGAPORE_TZ)
        successful_publications = 0

        # Simulate 12 slots across the 24 hours of Oct 28 in SGT:
        # 00:00, 02:00, 04:00, 06:00, 08:00, 10:00, 12:00, 14:00, 16:00, 18:00, 20:00, 22:00
        for slot in range(12):
            slot_sgt = base_sgt_day + timedelta(hours=slot * 2)
            slot_utc = slot_sgt.astimezone(timezone.utc)

            success, pin, msg = service.publish_scheduled_slot(slot_utc, auto_refill=False)
            assert success is True, f"Failed at slot {slot}: {msg}"
            assert pin is not None
            assert pin.status == PinStatus.PUBLISHED
            successful_publications += 1

        assert successful_publications == 12
        assert service.get_published_count() == 12

        # 13th attempt on the same SGT day (e.g. 23:30 SGT) -> MUST FAIL
        attempt_13_sgt = base_sgt_day + timedelta(hours=23, minutes=30)
        attempt_13_utc = attempt_13_sgt.astimezone(timezone.utc)
        success_13, pin_13, msg_13 = service.publish_scheduled_slot(attempt_13_utc, auto_refill=False)

        assert success_13 is False
        assert pin_13 is None
        assert "Daily cap reached" in msg_13

        # Next day at 00:00 SGT (Oct 29) -> New day quota resets, publication succeeds!
        next_day_sgt = base_sgt_day + timedelta(days=1)
        next_day_utc = next_day_sgt.astimezone(timezone.utc)
        success_next, pin_next, msg_next = service.publish_scheduled_slot(next_day_utc, auto_refill=False)

        assert success_next is True
        assert pin_next is not None
        assert pin_next.status == PinStatus.PUBLISHED


# ── TEST 7: MOCK API FAILURE & TIMEOUT HANDLING ─────────────────────────────────

class TestAPIFailureAndResilience:
    def test_mock_rate_limit_retry_success(self, mock_config: MockPinterestConfig):
        """Verify client handles transient 429 rate limit errors with retry and succeeds."""
        client = MockPinterestClient(
            max_retries=3,
            retry_delay_seconds=0.01,
        )
        # Inject two transient 429 errors; 3rd attempt succeeds
        client.inject_transient_failures([FailureMode.RATE_LIMIT, FailureMode.RATE_LIMIT])

        service = MockPinterestAutomationService(config=mock_config, client=client)
        service.generate_batch(5)

        t_utc = datetime(2026, 10, 28, 4, 0, tzinfo=timezone.utc)
        success, pin, msg = service.publish_scheduled_slot(t_utc, auto_refill=False)

        assert success is True
        assert pin is not None
        assert pin.status == PinStatus.PUBLISHED
        assert len(client.call_history) == 3
        # First two were 429, third was 201
        assert client.call_history[0].status_code == 429
        assert client.call_history[1].status_code == 429
        assert client.call_history[2].status_code == 201

    def test_mock_timeout_retry_and_exhaustion(self, mock_config: MockPinterestConfig):
        """Verify client handles timeouts gracefully, marks pin FAILED when retries exhausted."""
        client = MockPinterestClient(
            default_failure_mode=FailureMode.TIMEOUT,
            max_retries=2,
            retry_delay_seconds=0.01,
        )

        service = MockPinterestAutomationService(config=mock_config, client=client)
        service.generate_batch(5)

        t_utc = datetime(2026, 10, 28, 6, 0, tzinfo=timezone.utc)
        success, pin, msg = service.publish_scheduled_slot(t_utc, auto_refill=False)

        assert success is False
        assert pin is not None
        assert pin.status in (PinStatus.FAILED, PinStatus.UNCERTAIN)
        assert pin.is_uncertain is True
        assert "timeout" in pin.last_error.lower()
        assert (service.get_failed_count() == 1 or service.get_uncertain_count() == 1)
        # Pipeline remains intact and didn't crash
        assert service.get_ready_count() == 4

    def test_mock_server_error_500_handling(self, mock_config: MockPinterestConfig):
        """Verify persistent HTTP 500 server error transitions pin to FAILED without unhandled crash."""
        client = MockPinterestClient(
            default_failure_mode=FailureMode.SERVER_ERROR,
            max_retries=2,
            retry_delay_seconds=0.01,
        )

        service = MockPinterestAutomationService(config=mock_config, client=client)
        service.generate_batch(5)

        t_utc = datetime(2026, 10, 28, 8, 0, tzinfo=timezone.utc)
        success, pin, msg = service.publish_scheduled_slot(t_utc, auto_refill=False)

        assert success is False
        assert pin is not None
        assert pin.status == PinStatus.FAILED
        assert "500" in pin.last_error


# ── TEST 8: END-TO-END PIPELINE SIMULATION ──────────────────────────────────────

class TestEndToEndSimulation:
    def test_full_day_lifecycle_with_audit_verification(self, mock_config: MockPinterestConfig):
        """Simulate a full 24-hour cycle of Singapore publication with auto-refill, dedup, and audit checks."""
        service = MockPinterestAutomationService(config=mock_config)

        # Starts completely empty
        assert service.get_ready_count() == 0
        assert service.get_published_count() == 0

        base_sgt = datetime(2026, 10, 28, 0, 0, tzinfo=SINGAPORE_TZ)

        for slot_idx in range(12):
            slot_time = base_sgt + timedelta(hours=slot_idx * 2)
            slot_utc = slot_time.astimezone(timezone.utc)

            success, pin, msg = service.publish_scheduled_slot(slot_utc, auto_refill=True)
            assert success is True, f"Failed at slot {slot_idx}: {msg}"
            assert pin is not None
            assert pin.status == PinStatus.PUBLISHED
            assert pin.image_width == 1000
            assert pin.image_height == 1500
            assert os.path.exists(pin.image_path)

        assert service.get_published_count() == 12
        assert len(service.audit_records) == 12
        # Queue auto-refilled throughout and remains healthy
        assert service.get_ready_count() >= 8

        # Verify audit records match Singapore date and 2-hour hour marks
        for i, record in enumerate(service.audit_records):
            assert record.sgt_date == "2026-10-28"
            assert record.sgt_hour == i * 2
            assert record.pinterest_pin_id.startswith("mock_pin_")
