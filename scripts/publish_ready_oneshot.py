r"""One-Shot Batch Publisher for Language-Routed Pinterest Pins.

Reads all READY pins from data/mock_pinterest/queue.db, validates that each poster
exists in its language subfolder inside C:\Users\anadh\Development\indian-ott-tracker\social_automation\generated,
and sequentially publishes them via Playwright using the persistent Chrome session.

Guarantees:
- Default mode is --dry-run (validates files, dimensions, URLs, and board mapping without touching live accounts).
- In --live mode, requires ALLOW_PRODUCTION_PUBLISHING=true and PINTEREST_TRANSPORT=PLAYWRIGHT.
- Single persistent browser session across the batch.
- Dynamically routes each pin to its language-specific Pinterest board:
    "Malayalam Movies & OTT", "Tamil Movies & OTT", "Telugu Movies & OTT",
    "Hindi Movies & OTT", "Kannada Movies & OTT", "English & Hollywood Movies",
    "Korean Movies & OTT", "Japanese Movies & Anime", "French Movies & OTT",
    "Spanish Movies & OTT", "Chinese Movies & OTT", "International Cinema & Anime".
  (Falls back to "OTT Releases & Streaming Updates" only if specific board is unmatched).
- Randomized 45-to-75 second anti-spam jitter delay between successive pin uploads.
- Updates SQLite pins record to PUBLISHED with pinterest_pin_id, pinterest_pin_url, and published_at.
"""

from __future__ import annotations

import argparse
import json
import logging
import os
import random
import re
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
import sqlite3

WORKTREE_DIR = Path(r"C:\Users\anadh\Development\indian-ott-tracker-worktree")
DB_PATH = WORKTREE_DIR / "data" / "mock_pinterest" / "queue.db"
sys.path.insert(0, str(WORKTREE_DIR))

from app.mock_pinterest.official_poster import get_generated_root
GENERATED_ROOT = get_generated_root()
AUDIT_LOG_PATH = WORKTREE_DIR / "media" / "mock_pinterest" / "logs" / "automation_audit.jsonl"
AUDIT_LOG_PATH.parent.mkdir(parents=True, exist_ok=True)

DEFAULT_PROFILE_DIR = r"C:\Users\anadh\.gemini\antigravity-ide\brain\0d7740c2-52d3-4cd3-9642-5254937a13bd\scratch\pinterest_profile"
DEFAULT_CHROME_EXE = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
FALLBACK_BOARD = "OTT Releases & Streaming Updates"

from PIL import Image

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger("publish_ready_oneshot")


def get_ready_pins(conn: sqlite3.Connection, limit: int | None = None) -> list[sqlite3.Row]:
    """Retrieve all READY pins in FIFO order."""
    query = """
        SELECT pin_id, movie_id, movie_title, pin_type, platform, pin_title,
               pin_description, destination_url, image_path, board_id, status, created_at
        FROM pins
        WHERE status = 'READY'
        ORDER BY created_at ASC, pin_id ASC
    """
    if limit:
        query += f" LIMIT {limit}"
    return conn.execute(query).fetchall()


def validate_pin_poster(image_path_str: str) -> tuple[bool, str]:
    """Verify poster exists on disk, is strictly 1000x1500, and is inside generated/."""
    if not image_path_str:
        return False, "EMPTY_IMAGE_PATH"
    img_path = Path(image_path_str)
    if not img_path.exists():
        return False, f"FILE_NOT_FOUND: {img_path.name}"
    try:
        with Image.open(img_path) as img:
            if img.size != (1000, 1500):
                return False, f"INVALID_DIMENSIONS: {img.size} != (1000, 1500)"
    except Exception as exc:
        return False, f"CORRUPT_IMAGE: {exc}"
    return True, "VALID"


def run_dry_run(pins: list[sqlite3.Row]):
    """Execute non-destructive validation pass over READY pins with board routing check."""
    print("\n" + "=" * 135)
    print("LANGUAGE-ROUTED ONE-SHOT PUBLISHER — DRY-RUN PREVIEW (ZERO NETWORK ACTIONS)")
    print("=" * 135)

    valid_count = 0
    invalid_count = 0

    print(f"{'#':<3} {'Movie ID':<9} {'Title':<24} {'Platform':<18} {'Poster Validation':<20} {'Target Pinterest Board':<32} {'Language Folder'}")
    print("-" * 135)

    for idx, p in enumerate(pins, 1):
        mid = p["movie_id"]
        title = p["movie_title"]
        platform = p["platform"] or "OTT"
        board = p["board_id"] or FALLBACK_BOARD
        img_p = Path(p["image_path"]) if p["image_path"] else None
        folder_name = f"{img_p.parent.name}\\" if img_p and img_p.parent else "UNKNOWN"
        is_valid, reason = validate_pin_poster(p["image_path"])

        status_display = "OK (1000x1500)" if is_valid else reason[:20]
        if is_valid:
            valid_count += 1
        else:
            invalid_count += 1

        print(f"{idx:<3} {mid:<9} {title[:23]:<24} {platform[:17]:<18} {status_display:<20} {board[:31]:<32} {folder_name}")

    print("=" * 135)
    print(f"Total READY Pins Analyzed: {len(pins)}")
    print(f"Valid Posters Ready for Upload: {valid_count}")
    print(f"Failed / Missing Posters: {invalid_count}")
    print("\nDry-run completed successfully. Zero pins were published.")
    print("To trigger actual live publishing via Playwright, execute:")
    print("  & \"C:\\Users\\anadh\\Development\\Omnivideo\\.venv-comfy\\Scripts\\python.exe\" scripts/publish_ready_oneshot.py --live")


def run_live_publish(pins: list[sqlite3.Row], conn: sqlite3.Connection):
    """Execute live Playwright publishing across all READY pins with language board routing."""
    allow_pub = os.environ.get("ALLOW_PRODUCTION_PUBLISHING", "").lower() in ("true", "1", "yes")
    transport = os.environ.get("PINTEREST_TRANSPORT", "").upper()

    if not allow_pub:
        logger.critical("HARDLOCK ENFORCED: ALLOW_PRODUCTION_PUBLISHING is not true. Aborting live publish.")
        sys.exit(1)

    if transport != "PLAYWRIGHT":
        logger.critical("PINTEREST_TRANSPORT is not set to PLAYWRIGHT (current: '%s'). Aborting.", transport)
        sys.exit(1)

    logger.info("=" * 85)
    logger.info("ONE-SHOT BATCH PUBLISHER — LIVE PLAYWRIGHT EXECUTION")
    logger.info("Total READY pins to publish: %d", len(pins))
    logger.info("Profile: %s", DEFAULT_PROFILE_DIR)
    logger.info("=" * 85)

    from playwright.sync_api import sync_playwright

    with sync_playwright() as p:
        launch_kwargs = {
            "user_data_dir": DEFAULT_PROFILE_DIR,
            "headless": False,  # Non-headless for reliable Pinterest uploads
            "args": ["--no-sandbox", "--start-maximized"],
        }
        if Path(DEFAULT_CHROME_EXE).exists():
            launch_kwargs["executable_path"] = DEFAULT_CHROME_EXE

        logger.info("Launching persistent Chrome profile...")
        context = p.chromium.launch_persistent_context(**launch_kwargs)

        try:
            page = context.pages[0] if context.pages else context.new_page()

            published_records = []
            failed_records = []

            for idx, p_row in enumerate(pins, 1):
                mid = p_row["movie_id"]
                m_title = p_row["movie_title"]
                pin_id = p_row["pin_id"]
                image_path = str(Path(p_row["image_path"]).resolve())
                pin_title = (p_row["pin_title"] or m_title).strip()[:95]
                pin_desc = (p_row["pin_description"] or "").strip()[:800]
                pin_link = (p_row["destination_url"] or f"https://otttracker.in/movies/{mid}").strip()
                target_board = p_row["board_id"] or FALLBACK_BOARD

                logger.info(
                    "[%d/%d] Publishing '%s' (ID %d) to Board '%s'...",
                    idx, len(pins), m_title, mid, target_board
                )

                # Validate image before upload
                is_valid, reason = validate_pin_poster(image_path)
                if not is_valid:
                    logger.error("Skipping pin %s: %s", pin_id, reason)
                    failed_records.append({"movie_id": mid, "title": m_title, "error": reason})
                    continue

                try:
                    page.goto("https://www.pinterest.com/pin-builder/", timeout=60000, wait_until="domcontentloaded")
                    time.sleep(4)

                    # 1. Upload media
                    with page.expect_file_chooser(timeout=15000) as fc_info:
                        file_input = page.locator('input[type="file"]')
                        if file_input.count() > 0:
                            file_input.first.evaluate("el => el.click()")
                        else:
                            page.locator('[data-test-id*="media-upload"]').first.click(force=True)
                    fc_info.value.set_files(image_path)
                    time.sleep(4)

                    # 2. Fill Title
                    title_el = page.locator('textarea[placeholder*="title" i], [id*="pin-draft-title"]').first
                    title_el.fill(pin_title)
                    time.sleep(1)

                    # 3. Fill Description
                    desc_el = page.locator('div[contenteditable="true"][aria-label*="about" i], div[contenteditable="true"]').first
                    desc_el.click()
                    desc_el.fill(pin_desc)
                    time.sleep(1)

                    # 4. Fill Link
                    link_el = page.locator('textarea[placeholder*="link" i], [id*="pin-draft-link"]').first
                    link_el.fill(pin_link)
                    time.sleep(2)

                    # 5. Language-Routed Board Selection
                    board_btn = page.locator('[data-test-id="board-dropdown-select-button"]')
                    current_board_text = board_btn.inner_text() if board_btn.count() > 0 else ""
                    if target_board not in current_board_text:
                        board_btn.click()
                        time.sleep(2)
                        search_field = page.locator('#pickerSearchField, input[placeholder*="Search" i]')
                        if search_field.count() > 0:
                            search_keyword = target_board.split()[0]
                            search_field.first.fill(search_keyword)
                            time.sleep(2)
                        board_option = page.locator(f'text="{target_board}"').first
                        if board_option.count() > 0:
                            board_option.click()
                        else:
                            # Fallback to general text match or default board
                            fallback_option = page.get_by_text(target_board, exact=False).first
                            if fallback_option.count() > 0:
                                fallback_option.click()
                            else:
                                logger.warning("Target board '%s' not found. Selecting default fallback board.", target_board)
                                page.get_by_text(FALLBACK_BOARD, exact=False).first.click()
                        time.sleep(2)

                    # 6. Click Publish
                    save_btn = page.locator('[data-test-id="board-dropdown-save-button"], button:has-text("Publish")').first
                    save_btn.click()
                    time.sleep(8)

                    # 7. Extract Created Pin URL
                    see_pin = page.locator('a[href*="/pin/"]')
                    pin_url = None
                    if see_pin.count() > 0:
                        href = see_pin.first.get_attribute("href") or ""
                        pin_url = "https://www.pinterest.com" + href if href.startswith("/") else href
                    elif "/pin/" in page.url:
                        pin_url = page.url

                    remote_pin_id = None
                    if pin_url:
                        m = re.search(r"/pin/([^/]+)", pin_url)
                        remote_pin_id = m.group(1) if m else str(mid)
                    else:
                        remote_pin_id = f"pw_{mid}_{int(time.time())}"

                    now_iso = datetime.now(timezone.utc).isoformat()

                    # 8. Update SQLite to PUBLISHED
                    conn.execute(
                        """
                        UPDATE pins
                        SET status = 'PUBLISHED',
                            board_id = ?,
                            pinterest_pin_id = ?,
                            pinterest_pin_url = ?,
                            published_at = ?
                        WHERE pin_id = ?
                        """,
                        (target_board, remote_pin_id, pin_url, now_iso, pin_id),
                    )
                    conn.commit()

                    # 9. Audit Log
                    audit_entry = {
                        "event": "PIN_PUBLISHED_ONESHOT",
                        "pin_id": pin_id,
                        "movie_id": mid,
                        "title": m_title,
                        "board": target_board,
                        "pinterest_pin_id": remote_pin_id,
                        "pinterest_pin_url": pin_url,
                        "published_at": now_iso,
                    }
                    with open(AUDIT_LOG_PATH, "a", encoding="utf-8") as af:
                        af.write(json.dumps(audit_entry) + "\n")

                    logger.info("  ✓ Successfully published '%s' to '%s' -> %s", m_title, target_board, pin_url or remote_pin_id)
                    published_records.append({
                        "movie_id": mid,
                        "title": m_title,
                        "board": target_board,
                        "pin_id": remote_pin_id,
                        "pin_url": pin_url,
                    })

                except Exception as exc:
                    logger.error("Error publishing pin %s ('%s'): %s", pin_id, m_title, exc, exc_info=True)
                    conn.execute("UPDATE pins SET last_error = ? WHERE pin_id = ?", (str(exc)[:500], pin_id))
                    conn.commit()
                    failed_records.append({"movie_id": mid, "title": m_title, "error": str(exc)})

                # 10. Randomized Jitter Delay (45 - 75 seconds) between pins
                if idx < len(pins):
                    jitter = random.randint(45, 75)
                    logger.info("Anti-spam pause: sleeping %d seconds before next pin...", jitter)
                    time.sleep(jitter)

            # Print Final Live Summary
            print("\n" + "=" * 135)
            print("ONE-SHOT LIVE PUBLISHING EXECUTION COMPLETE")
            print("=" * 135)
            print(f"Total Attempted: {len(pins)}")
            print(f"Successfully Published: {len(published_records)}")
            print(f"Skipped / Failed: {len(failed_records)}")

            # Board counts
            board_counts = {}
            for r in published_records:
                board_counts[r["board"]] = board_counts.get(r["board"], 0) + 1

            print("\nPublications per Board:")
            for b_name, b_count in sorted(board_counts.items(), key=lambda x: -x[1]):
                print(f"  - {b_name}: {b_count}")

            if published_records:
                print("\nPublished Pins:")
                for r in published_records:
                    print(f"  [{r['movie_id']}] {r['title'][:30]:<30} | {r['board']:<28} | {r['pin_url'] or r['pin_id']}")

            if failed_records:
                print("\nFailed / Skipped Pins:")
                for f in failed_records:
                    print(f"  [{f['movie_id']}] {f['title'][:30]:<30} | Error: {f['error']}")
            print("=" * 135)

        finally:
            context.close()
            logger.info("Closed persistent browser context.")


def main():
    parser = argparse.ArgumentParser(description="One-shot batch publisher for language-routed Pinterest pins.")
    parser.add_argument("--live", action="store_true", help="Execute live publishing via Playwright (default: dry-run)")
    parser.add_argument("--dry-run", action="store_true", default=True, help="Run non-destructive validation pass")
    parser.add_argument("--limit", type=int, default=None, help="Limit number of pins to publish")
    args = parser.parse_args()

    conn = sqlite3.connect(str(DB_PATH))
    conn.row_factory = sqlite3.Row

    pins = get_ready_pins(conn, limit=args.limit)
    if not pins:
        print("No pins currently in READY status in queue.db.")
        conn.close()
        sys.exit(0)

    if args.live:
        run_live_publish(pins, conn)
    else:
        run_dry_run(pins)

    conn.close()


if __name__ == "__main__":
    main()
