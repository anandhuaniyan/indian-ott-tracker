"""Publish 1 single new pin via PlaywrightPublishingAdapter and verify cadence lock."""

import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path

# Ensure repo root is on sys.path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from dotenv import load_dotenv

# Ensure .env is loaded
load_dotenv()

from app.mock_pinterest.config import MockPinterestConfig, SINGAPORE_TZ
from app.mock_pinterest.automation_worker import AutomationWorker
from app.mock_pinterest.storage import MockPinterestStorage, PinStatus

def main():
    print("=" * 60)
    print("OTTTracker Pinterest Automation — Live Pin Publication")
    print("=" * 60)

    config = MockPinterestConfig()
    print(f"Transport: {config.transport}")
    print(f"Allow Production Publishing: {config.allow_production_publishing}")
    print(f"Target Board: {config.playwright_target_board}")
    print(f"Profile: {config.playwright_profile_dir}")
    print(f"Chrome Path: {config.playwright_chrome_path}")

    storage = MockPinterestStorage(config.db_path)
    ready_pins = storage.get_pins_by_status(PinStatus.READY)
    print(f"Ready pins in queue: {len(ready_pins)}")
    if not ready_pins:
        print("ERROR: No ready pins in queue!")
        sys.exit(1)

    first_pin = ready_pins[0]
    print(f"First ready pin: ID={first_pin.pin_id}, MovieID={first_pin.movie_id}, Title='{first_pin.movie_title}'")
    print(f"Image Path: {first_pin.image_path} (exists={Path(first_pin.image_path).exists() if first_pin.image_path else False})")
    print(f"Destination URL: {first_pin.destination_url}")

    worker = AutomationWorker(config=config, storage=storage)
    print(f"Worker Publishing Adapter: {type(worker.publishing_adapter).__name__}")

    # 1. Check schedule eligibility
    eligibility = worker.scheduler.check_eligibility()
    print(f"Scheduler Eligibility: can_publish={eligibility.can_publish}, reason={eligibility.reason}")
    if not eligibility.can_publish:
        print("Scheduler does not permit publication right now.")
        sys.exit(1)

    # 2. Publish 1 single pin
    print("\n--- Executing 1 Scheduled Publication via Playwright ---")
    start_time = datetime.now()
    pub_result = worker.publish_scheduled_slot()
    elapsed = (datetime.now() - start_time).total_seconds()
    print(f"Publish Result (took {elapsed:.1f}s):")
    print(json.dumps(pub_result, indent=2, default=str))

    if not pub_result.get("published"):
        print(f"PUBLICATION FAILED: {pub_result.get('reason')}")
        sys.exit(1)

    pin_id = pub_result.get("pinterest_pin_id")
    print(f"\nSUCCESS! Published Pin ID: {pin_id}")
    print(f"Live URL: https://www.pinterest.com/pin/{pin_id}/")

    # 3. Verify Cadence Lock (2-hour lock engages immediately)
    print("\n--- Verifying 2-Hour SGT Cadence Lock ---")
    lock_check = worker.publish_scheduled_slot()
    print(f"Lock Check Result: published={lock_check.get('published')}, reason={lock_check.get('reason')}")
    if lock_check.get("published") is False and "already published" in str(lock_check.get("reason")).lower():
        print("Cadence Lock Verified: Slot successfully locked against duplicate posting.")
    else:
        print("WARNING: Cadence lock check unexpected outcome!")

    # Summary
    print("\n--- Post-Publish Queue Status ---")
    print(f"Ready: {storage.count_by_status(PinStatus.READY)}")
    print(f"Published: {storage.count_by_status(PinStatus.PUBLISHED)}")

if __name__ == "__main__":
    main()
