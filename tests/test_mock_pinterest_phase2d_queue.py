"""Phase 2D tests: Local AI image batch generation and SQLite queue integration."""

from __future__ import annotations

import json
from pathlib import Path
import pytest
from PIL import Image

from app.mock_pinterest.config import MockPinterestConfig
from app.mock_pinterest.models import MockPin, PinStatus, PinType
from app.mock_pinterest.storage import MockPinterestStorage
from app.mock_pinterest.duplicate_prevention import MockDuplicateDetector
from app.mock_pinterest.service import MockPinterestAutomationService

BATCH_DIR = Path("media/mock_pinterest/batch_20")
CONTACT_SHEET_PATH = Path("media/mock_pinterest/contact_sheet_20.png")
STATS_PATH = Path("media/mock_pinterest/batch_20_stats.json")


@pytest.fixture
def phase2d_storage(tmp_path: Path) -> MockPinterestStorage:
    db_path = tmp_path / "phase2d_queue.db"
    return MockPinterestStorage(db_path=db_path)


class TestPhase2DQualityAssurance:
    """Stage 4 QA tests for the 20 generated SDXL Lightning images and contact sheet."""

    def test_all_20_batch_files_exist_and_have_exact_dimensions(self) -> None:
        assert BATCH_DIR.exists(), f"Batch directory {BATCH_DIR} missing"
        images = sorted(list(BATCH_DIR.glob("batch20_*.png")))
        assert len(images) == 20, f"Expected 20 images, found {len(images)}"

        for img_path in images:
            assert img_path.stat().st_size > 500_000, f"{img_path.name} file size too small"
            with Image.open(img_path) as img:
                assert img.size == (1000, 1500), f"{img_path.name} dimension mismatch: {img.size}"
                assert img.format == "PNG", f"{img_path.name} format mismatch: {img.format}"
                assert img.mode == "RGB", f"{img_path.name} mode mismatch: {img.mode}"

    def test_contact_sheet_exists_and_valid(self) -> None:
        assert CONTACT_SHEET_PATH.exists(), f"Contact sheet missing at {CONTACT_SHEET_PATH}"
        assert CONTACT_SHEET_PATH.stat().st_size > 1_000_000
        with Image.open(CONTACT_SHEET_PATH) as sheet:
            assert sheet.size == (1620, 2000), f"Contact sheet size mismatch: {sheet.size}"
            assert sheet.format == "PNG"

    def test_batch_generation_stats_recorded(self) -> None:
        assert STATS_PATH.exists(), f"Stats JSON missing at {STATS_PATH}"
        with open(STATS_PATH, "r", encoding="utf-8") as f:
            stats = json.load(f)

        assert len(stats["items"]) == 20
        assert stats["average_time_per_image_s"] < 15.0
        assert stats["maximum_peak_vram_mb"] < 8000.0


class TestPhase2DQueueIntegration:
    """Stage 5 tests: registering AI generated batch in SQLite queue with persistence and concurrency."""

    def test_register_batch_of_20_ai_pins_into_sqlite(self, phase2d_storage: MockPinterestStorage) -> None:
        images = sorted(list(BATCH_DIR.glob("batch20_*.png")))
        assert len(images) == 20

        # Register all 20 into SQLite
        for idx, img_path in enumerate(images, 1):
            pin = MockPin(
                pin_id=f"pin_ai_batch20_{idx:03d}",
                movie_id=100 + idx,
                movie_title=f"Synthetic Feature {idx}",
                pin_type=PinType.NOW_STREAMING,
                platform="Netflix",
                pin_title=f"Synthetic Feature {idx} | Now Streaming",
                pin_description="Stream on Netflix",
                destination_url=f"https://otttracker.in/movies/{100 + idx}",
                status=PinStatus.READY,
                image_path=str(img_path),
            )
            phase2d_storage.save_pin(pin)

        # Check total ready count
        ready_pins = phase2d_storage.get_pins_by_status(PinStatus.READY)
        assert len(ready_pins) == 20
        assert phase2d_storage.count_by_status(PinStatus.READY) == 20

    def test_duplicate_prevention_blocks_re_registering(self, phase2d_storage: MockPinterestStorage) -> None:
        pin = MockPin(
            pin_id="pin_orig_101",
            movie_id=101,
            movie_title="Synthetic Feature 101",
            pin_type=PinType.NOW_STREAMING,
            platform="Netflix",
            pin_title="Title 101",
            pin_description="Desc 101",
            destination_url="https://otttracker.in/movies/101",
            status=PinStatus.READY,
        )
        phase2d_storage.save_pin(pin)

        # Storage and detector should both know it's duplicate
        assert phase2d_storage.is_duplicate(101, PinType.NOW_STREAMING, "Netflix") is True
        dup_detector = MockDuplicateDetector(storage=phase2d_storage)
        assert dup_detector.is_duplicate(101, PinType.NOW_STREAMING, "Netflix") is True

    def test_ready_pins_persist_across_storage_reload(self, tmp_path: Path) -> None:
        db_file = tmp_path / "reload_test.db"
        storage1 = MockPinterestStorage(db_path=db_file)

        images = sorted(list(BATCH_DIR.glob("batch20_*.png")))
        for idx, img_path in enumerate(images[:5], 1):
            pin = MockPin(
                pin_id=f"pin_persist_{idx}",
                movie_id=200 + idx,
                movie_title=f"Persist Movie {idx}",
                pin_type=PinType.OTT_RELEASE,
                platform="Prime Video",
                pin_title=f"Movie {idx}",
                pin_description="desc",
                status=PinStatus.READY,
                image_path=str(img_path),
            )
            storage1.save_pin(pin)

        assert storage1.count_by_status(PinStatus.READY) == 5

        # Simulate process reboot with fresh storage instance
        storage2 = MockPinterestStorage(db_path=db_file)
        assert storage2.count_by_status(PinStatus.READY) == 5
        pins = storage2.get_pins_by_status(PinStatus.READY)
        assert len(pins) == 5
        assert pins[0].pin_id == "pin_persist_1"
        assert Path(pins[0].image_path).exists()

    def test_queue_refill_triggers_when_ready_falls_below_eight(self, tmp_path: Path) -> None:
        db_file = tmp_path / "refill_test.db"
        cfg = MockPinterestConfig(
            db_path=db_file,
            output_dir=tmp_path / "media",
            batch_size=20,
            refill_threshold=8,
        )
        service = MockPinterestAutomationService(config=cfg)

        # Initial queue fill: 20 pins
        initial_count = service.check_and_refill_queue()
        assert initial_count == 20
        assert service.storage.count_by_status(PinStatus.READY) == 20

        # Simulate claiming 13 pins (leaving 7 ready, below threshold 8)
        for _ in range(13):
            pin = service.storage.claim_next_ready_pin(worker_id="worker_qa", lease_duration_seconds=30)
            assert pin is not None

        assert service.storage.count_by_status(PinStatus.READY) == 7
        assert service.storage.count_by_status(PinStatus.READY) < service.config.refill_threshold

        # Auto-refill during check
        refilled_count = service.check_and_refill_queue()
        assert refilled_count == 20
        # Total ready is now 7 + 20 = 27
        assert service.storage.count_by_status(PinStatus.READY) == 27

    def test_single_active_batch_lock_concurrency(self, phase2d_storage: MockPinterestStorage) -> None:
        # Worker 1 acquires batch lock
        acquired1 = phase2d_storage.acquire_lock("ai_batch_generation", "worker_1", timeout_seconds=10)
        assert acquired1 is True

        # Worker 2 attempts while worker 1 holds it
        acquired2 = phase2d_storage.acquire_lock("ai_batch_generation", "worker_2", timeout_seconds=10)
        assert acquired2 is False

        # Worker 1 releases
        phase2d_storage.release_lock("ai_batch_generation", "worker_1")

        # Worker 2 now succeeds
        acquired2_retry = phase2d_storage.acquire_lock("ai_batch_generation", "worker_2", timeout_seconds=10)
        assert acquired2_retry is True
        phase2d_storage.release_lock("ai_batch_generation", "worker_2")
