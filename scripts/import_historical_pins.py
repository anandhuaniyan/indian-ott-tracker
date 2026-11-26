"""Import historical published Pinterest records into local SQLite queue.

Parses historical published movie IDs, canonical destination URLs,
and remote Pinterest Pin IDs from previous runs to prevent re-posting old movies.
"""

from __future__ import annotations

import json
import logging
import os
import re
from datetime import datetime, timezone
from pathlib import Path

from app.mock_pinterest.models import MockPin, PinStatus, PinType
from app.mock_pinterest.storage import MockPinterestStorage

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger(__name__)

HISTORICAL_FILES = [
    Path(r"C:\Users\anadh\Development\indian-ott-tracker\pinterest_all_results.json"),
    Path(r"C:\Users\anadh\Development\indian-ott-tracker\pinterest_today_results.json"),
    Path(r"C:\Users\anadh\.gemini\antigravity-ide\brain\d6ade00a-e444-44a6-bf96-5e81ad3c6190\pinterest_publishing_batch2_results.json"),
    Path(r"C:\Users\anadh\.gemini\antigravity-ide\brain\d6ade00a-e444-44a6-bf96-5e81ad3c6190\pinterest_publishing_results.json"),
]

DAEMON_LOG = Path(r"C:\Users\anadh\Development\indian-ott-tracker\tmp\autonomous_pinterest_daemon.log")


def collect_historical_published_records() -> dict[int, dict]:
    """Parse all historical published records across JSON result files and daemon log."""
    published_records: dict[int, dict] = {}

    for file_path in HISTORICAL_FILES:
        if not file_path.exists():
            logger.warning("Historical file not found: %s", file_path)
            continue
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                data = json.load(f)
            for mid_str, info in data.items():
                if not mid_str.isdigit():
                    continue
                mid = int(mid_str)
                status = str(info.get("status", "")).upper()
                pin_url = info.get("pin_url")
                if status == "PUBLISHED" or (pin_url and "/pin/" in pin_url):
                    title = info.get("title", f"Movie {mid}")
                    # Extract pin ID from URL
                    pin_id = None
                    if pin_url:
                        m = re.search(r"/pin/([^/]+)", pin_url)
                        if m:
                            pin_id = m.group(1)
                    published_records[mid] = {
                        "movie_id": mid,
                        "title": title,
                        "pin_url": pin_url,
                        "pinterest_pin_id": pin_id,
                        "source": str(file_path.name),
                    }
        except Exception as exc:
            logger.error("Error reading %s: %s", file_path, exc)

    if DAEMON_LOG.exists():
        try:
            with open(DAEMON_LOG, "r", encoding="utf-8", errors="ignore") as f:
                lines = f.readlines()
            curr_title = None
            curr_mid = None
            for line in lines:
                m_pin = re.search(r"Pinning:\s*(.*?)\s*\((\d+)\)", line)
                if m_pin:
                    curr_title = m_pin.group(1).strip()
                    curr_mid = int(m_pin.group(2))
                m_succ = re.search(r"SUCCESS.*pinned\s*->\s*(https://www\.pinterest\.com/pin/(\d+)/)", line)
                if m_succ and curr_mid:
                    pin_url = m_succ.group(1)
                    pin_id = m_succ.group(2)
                    published_records[curr_mid] = {
                        "movie_id": curr_mid,
                        "title": curr_title,
                        "pin_url": pin_url,
                        "pinterest_pin_id": pin_id,
                        "source": "autonomous_pinterest_daemon.log",
                    }
                    curr_title = None
                    curr_mid = None
        except Exception as exc:
            logger.error("Error reading daemon log %s: %s", DAEMON_LOG, exc)

    return published_records


def seed_historical_records(db_path: Path | str = "data/mock_pinterest/queue.db") -> int:
    """Seed historical published records into SQLite storage with status='PUBLISHED'."""
    storage = MockPinterestStorage(db_path)
    records = collect_historical_published_records()
    logger.info("Parsed %d unique historical published movies", len(records))

    now = datetime.now(timezone.utc)
    imported_count = 0

    all_pin_types = [
        PinType.NOW_STREAMING,
        PinType.OTT_RELEASE,
        PinType.COMING_SOON,
        PinType.HIGHLY_RATED,
        PinType.MOVIE_DISCOVERY,
        PinType.THIS_WEEK_ON_OTT,
    ]

    for mid, item in records.items():
        title = item["title"]
        pin_url = item["pin_url"]
        pinterest_pin_id = item["pinterest_pin_id"]
        dest_url = f"https://otttracker.in/movies/{mid}"

        pin = MockPin(
            pin_id=f"hist_pin_{mid}",
            movie_id=mid,
            movie_title=title,
            pin_type=PinType.NOW_STREAMING,
            template="NOW_STREAMING",
            platform="OTT",
            pin_title=f"{title} — OTT Release",
            pin_description=f"Watch {title} on OTT. Verified details on OTTTracker.in",
            destination_url=dest_url,
            status=PinStatus.PUBLISHED,
            pinterest_pin_id=pinterest_pin_id,
            pinterest_pin_url=pin_url,
            created_at=now,
            published_at=now,
        )

        # 1. Save pin in pins table
        storage.save_pin(pin)

        # 2. Register primary duplicate key & destination URL
        storage.register_duplicate(pin)

        # 3. Register duplicate keys across all PinType variants to guarantee zero duplicates
        with storage.transaction() as conn:
            for p_type in all_pin_types:
                k = storage.make_idempotency_key(mid, p_type, None)
                conn.execute(
                    "INSERT OR IGNORE INTO duplicate_keys (idempotency_key, pin_id, destination_url, created_at) VALUES (?, ?, ?, ?);",
                    (k, pin.pin_id, dest_url, now.isoformat()),
                )

        imported_count += 1

    logger.info("Successfully seeded %d historical movies into %s", imported_count, db_path)
    return imported_count


if __name__ == "__main__":
    count = seed_historical_records()
    print(f"Historical import complete. Seeded {count} published movies.")
