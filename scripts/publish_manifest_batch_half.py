import os
import sys
import time
import argparse
import json
import glob
import psycopg2
from datetime import datetime, timezone
from playwright.sync_api import sync_playwright

sys.path.insert(0, ".")
sys.stdout.reconfigure(encoding='utf-8')
sys.stderr.reconfigure(encoding='utf-8')

profile_dir = r"C:\Users\anadh\.gemini\antigravity-ide\brain\0d7740c2-52d3-4cd3-9642-5254937a13bd\scratch\pinterest_profile"
chrome_exe = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
LOG_FILE = "tmp/pinterest_publish_half.log"
os.makedirs("tmp", exist_ok=True)

def log(msg):
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    formatted = f"[{timestamp}] {msg}"
    print(formatted, flush=True)
    try:
        with open(LOG_FILE, "a", encoding="utf-8") as f:
            f.write(formatted + "\n")
    except Exception:
        pass

LANGUAGE_BOARD_MAP = {
    "ml": "Malayalam Movies & OTT",
    "ta": "Tamil Movies & OTT",
    "te": "Telugu Movies & OTT",
    "hi": "Hindi Movies & OTT",
    "kn": "Kannada Movies & OTT",
    "en": "English & Hollywood Movies",
    "ko": "Korean Movies & OTT",
    "ja": "Japanese Movies & Anime",
    "es": "Spanish Movies & OTT",
    "fr": "French Movies & OTT",
    "zh": "Chinese Movies & OTT",
}

def get_board_for_lang(lang_code):
    if not lang_code:
        return "International Cinema & Anime"
    return LANGUAGE_BOARD_MAP.get(lang_code.lower(), "International Cinema & Anime")

def run(limit=50):
    log("="*60)
    log(f"Starting Pinterest Publishing Session — Target: {limit} pins (Half of unposted queue)")
    log("="*60)

    # 1. Connect to DB to check already published IDs
    conn = psycopg2.connect('postgresql://ott_user:JCOMWIlEtbgOQwenO0NZryA2GTOhC73cwhSTuZWZNkGizspwRj1LL9WCReglyRlD@localhost:5433/ott_tracker')
    cur = conn.cursor()
    cur.execute("SELECT DISTINCT movie_id FROM pinterest_pins WHERE status = 'PUBLISHED';")
    already_published = set(r[0] for r in cur.fetchall() if r[0])

    # 2. Read manifest
    manifest_path = 'social_automation/templated_creatives/today_processed_manifest.json'
    if not os.path.exists(manifest_path):
        log(f"Error: {manifest_path} not found!")
        return

    with open(manifest_path, 'r', encoding='utf-8') as f:
        manifest = json.load(f)

    # 3. Filter unpinned items
    unpinned = [m for m in manifest if m['id'] not in already_published]
    log(f"Total unpinned candidates in manifest: {len(unpinned)}")

    batch = unpinned[:limit]
    log(f"Selected batch of {len(batch)} items to publish now.")

    if not batch:
        log("No items to publish. All caught up!")
        cur.close()
        conn.close()
        return

    # Fetch language and overview from DB for rich description
    mids = [m['id'] for m in batch]
    cur.execute("SELECT id, original_language, overview FROM movies WHERE id = ANY(%s);", (mids,))
    db_meta = {r[0]: {"lang": r[1], "overview": r[2] or ""} for r in cur.fetchall()}

    # Resolve image files
    prepared_items = []
    for item in batch:
        mid = item['id']
        meta = db_meta.get(mid, {})
        lang_code = meta.get("lang") or "es"
        overview = meta.get("overview") or ""
        target_board = get_board_for_lang(lang_code)

        # Find actual pin image path
        pin_path = item.get('pin_path')
        if not pin_path or not os.path.exists(pin_path):
            candidates = glob.glob(f"media/pinterest/{mid}_*_pinterest.jpg")
            if candidates:
                pin_path = candidates[0]

        if not pin_path or not os.path.exists(pin_path):
            log(f"Skipping {mid} ({item['title']}): Image not found on disk.")
            continue

        title = item['title']
        year = item.get('year', '2026')
        genres = item.get('genres', 'Cinema')
        status_text = item.get('status_text', 'Verified Streaming')

        pin_title = f"{title} ({year}) — {status_text}"[:95]
        pin_desc = f"{title} ({year}) - {genres}. {overview[:200]} Track verified digital release dates & streaming updates on OTTTracker."[:500]
        pin_link = f"https://otttracker.in/movies/{mid}"

        prepared_items.append({
            "id": mid,
            "title": title,
            "target_board": target_board,
            "search_term": target_board.split()[0],
            "image_path": os.path.abspath(pin_path),
            "pin_title": pin_title,
            "pin_desc": pin_desc,
            "pin_link": pin_link
        })

    log(f"Verified {len(prepared_items)} items ready with images on disk.")

    published_count = 0
    with sync_playwright() as p:
        context = p.chromium.launch_persistent_context(
            user_data_dir=profile_dir,
            headless=True,
            executable_path=chrome_exe,
            args=["--no-sandbox", "--start-maximized"]
        )
        page = context.pages[0] if context.pages else context.new_page()

        for idx, item in enumerate(prepared_items, 1):
            mid = item["id"]
            title = item["title"]
            target_board = item["target_board"]
            search_term = item["search_term"]
            image_path = item["image_path"]
            pin_title = item["pin_title"]
            pin_desc = item["pin_desc"]
            pin_link = item["pin_link"]

            log(f"[{idx}/{len(prepared_items)}] Pinning: {title} ({mid}) -> Board: '{target_board}'")
            try:
                page.goto("https://www.pinterest.com/pin-builder/", timeout=60000, wait_until="domcontentloaded")
                time.sleep(3)

                # Check if login required
                if "login" in page.url.lower():
                    raise RuntimeError("Pinterest session expired or requires login!")

                # Upload image
                with page.expect_file_chooser(timeout=15000) as fc_info:
                    file_input = page.locator('input[type="file"]')
                    if file_input.count() > 0:
                        file_input.first.evaluate("el => el.click()")
                    else:
                        page.locator('[data-test-id*="media-upload"]').first.click(force=True)
                fc_info.value.set_files(image_path)
                time.sleep(3)

                # Title
                title_el = page.locator('textarea[placeholder*="title" i], [id*="pin-draft-title"]').first
                title_el.fill(pin_title)
                time.sleep(1)

                # Description
                desc_el = page.locator('div[contenteditable="true"][aria-label*="about" i], div[contenteditable="true"]').first
                desc_el.click()
                desc_el.fill(pin_desc)
                time.sleep(1)

                # Link
                link_el = page.locator('textarea[placeholder*="link" i], [id*="pin-draft-link"]').first
                link_el.fill(pin_link)
                time.sleep(1)

                # Board selection
                board_btn = page.locator('[data-test-id="board-dropdown-select-button"]').first
                board_btn.click()
                time.sleep(2)

                search_field = page.locator('#pickerSearchField, input[placeholder*="Search" i]')
                if search_field.count() > 0 and search_field.first.is_visible():
                    search_field.first.fill(search_term)
                    time.sleep(2)

                board_option = page.locator(f'text="{target_board}"').first
                if board_option.count() > 0:
                    board_option.click()
                else:
                    page.get_by_text(target_board, exact=False).first.click()
                time.sleep(2)

                # Click Publish
                save_btn = page.locator('[data-test-id="board-dropdown-save-button"], button:has-text("Publish")').first
                save_btn.click()
                time.sleep(7)

                # Extract pin link
                see_pin = page.locator('a[href*="/pin/"]')
                pin_url = None
                if see_pin.count() > 0:
                    pin_url = "https://www.pinterest.com" + see_pin.first.get_attribute("href")
                elif "/pin/" in page.url:
                    pin_url = page.url
                else:
                    pin_url = f"https://www.pinterest.com/search/pins/?q={title}"

                now = datetime.now(timezone.utc)
                cur.execute("""
                    INSERT INTO pinterest_pins (movie_id, pin_type, template, pin_title, pin_description, destination_url, image_path, status, published_at, created_at, updated_at)
                    VALUES (%s, 'MOVIE_DISCOVERY', 'official_template', %s, %s, %s, %s, 'PUBLISHED', %s, %s, %s)
                    ON CONFLICT DO NOTHING;
                """, (int(mid), pin_title, pin_desc, pin_link, image_path, now, now, now))
                conn.commit()

                published_count += 1
                log(f" -> SUCCESS ({published_count}/{len(prepared_items)}): {title} pinned -> {pin_url}")

                # Human pacing between pins
                time.sleep(4)

            except Exception as e:
                try:
                    conn.rollback()
                except Exception:
                    pass
                log(f" -> ERROR pinning {title} ({mid}): {e}")

        context.close()

    cur.close()
    conn.close()
    log("="*60)
    log(f"Batch completed: {published_count} pins successfully published!")
    log("="*60)

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--limit", type=int, default=50)
    args = parser.parse_args()
    run(args.limit)
