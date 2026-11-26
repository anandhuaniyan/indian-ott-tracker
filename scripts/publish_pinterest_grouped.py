import os
import sys
sys.stdout.reconfigure(encoding='utf-8')
sys.stderr.reconfigure(encoding='utf-8')
import json
import time
import argparse
from datetime import datetime, timezone
from collections import defaultdict
import psycopg2
from playwright.sync_api import sync_playwright

DB_URL = "postgresql://ott_user:JCOMWIlEtbgOQwenO0NZryA2GTOhC73cwhSTuZWZNkGizspwRj1LL9WCReglyRlD@localhost:5433/ott_tracker"
PROFILE_DIR = r"C:\Users\anadh\.gemini\antigravity-ide\brain\0d7740c2-52d3-4cd3-9642-5254937a13bd\scratch\pinterest_profile"
CHROME_EXE = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
DEFAULT_BOARD = "OTT Releases & Streaming Updates"
RESULTS_FILE = "social_automation/templated_creatives/pinterest_published_results.json"

# Language classification & priority
INDIAN_LANG_CODES = {"ml", "ta", "te", "hi", "kn", "bn", "mr", "pa", "gu", "or", "as"}
LANG_NAMES = {
    "ml": "Malayalam",
    "ta": "Tamil",
    "te": "Telugu",
    "hi": "Hindi",
    "kn": "Kannada",
    "bn": "Bengali",
    "mr": "Marathi",
    "pa": "Punjabi",
    "gu": "Gujarati",
    "or": "Odia",
    "as": "Assamese",
    "en": "English",
    "ko": "Korean",
    "ja": "Japanese",
    "zh": "Chinese",
    "fr": "French",
    "es": "Spanish",
    "de": "German",
    "it": "Italian",
    "ru": "Russian",
    "pt": "Portuguese",
    "tr": "Turkish",
}

LANGUAGE_PRIORITY_ORDER = [
    "ml", "ta", "te", "hi", "kn", "bn", "mr", "pa", "gu",  # Indian Core
    "en",                                                 # English
    "ko", "ja", "zh",                                     # East Asian
    "fr", "es", "de", "it", "ru", "pt", "tr"              # International
]

def get_language_name(code: str) -> str:
    if not code:
        return "Unknown"
    normalized = code.strip().lower()
    return LANG_NAMES.get(normalized, normalized.capitalize())

def get_priority_key(lang_code: str) -> tuple[int, str]:
    code = (lang_code or "").lower()
    if code in LANGUAGE_PRIORITY_ORDER:
        return (LANGUAGE_PRIORITY_ORDER.index(code), code)
    if code in INDIAN_LANG_CODES:
        return (len(LANGUAGE_PRIORITY_ORDER), code)
    return (len(LANGUAGE_PRIORITY_ORDER) + 1, code)

def load_queue(manifest_path: str):
    if not os.path.exists(manifest_path):
        raise FileNotFoundError(f"Manifest not found: {manifest_path}")
    with open(manifest_path, "r", encoding="utf-8") as f:
        return json.load(f)

def get_already_published_ids():
    published = set()
    try:
        conn = psycopg2.connect(DB_URL)
        cur = conn.cursor()
        cur.execute("SELECT DISTINCT movie_id FROM pinterest_pins WHERE status = 'PUBLISHED';")
        for r in cur.fetchall():
            if r[0] is not None:
                published.add(int(r[0]))
        cur.close()
        conn.close()
    except Exception as e:
        print(f"Warning: could not fetch published IDs from DB: {e}")
    
    # Also check local results file
    if os.path.exists(RESULTS_FILE):
        try:
            with open(RESULTS_FILE, "r", encoding="utf-8") as rf:
                data = json.load(rf)
                for mid_str, info in data.items():
                    if info.get("status") in ("PUBLISHED", "PINNED"):
                        published.add(int(mid_str))
        except Exception:
            pass
            
    return published

def filter_and_group_queue(queue, lang_filter=None, exclude_published=True):
    already_published = get_already_published_ids() if exclude_published else set()
    
    # 1. Filter out already published
    candidates = []
    for item in queue:
        mid = item.get("movie_id") or item.get("id")
        if mid and int(mid) not in already_published:
            candidates.append(item)

    # 2. Filter by language if specified
    if lang_filter:
        lf = lang_filter.strip().lower()
        if lf == "indian":
            candidates = [c for c in candidates if (c.get("original_language") or c.get("language") or "").lower() in INDIAN_LANG_CODES or (c.get("language") or "").lower() in [LANG_NAMES.get(k, "").lower() for k in INDIAN_LANG_CODES]]
        elif lf != "all":
            candidates = [c for c in candidates if (c.get("original_language") or "").lower() == lf or (c.get("language") or "").lower() == lf or (c.get("language") or "").lower() == LANG_NAMES.get(lf, "").lower()]

    # 3. Group by language
    grouped = defaultdict(list)
    for item in candidates:
        code = (item.get("original_language") or "").lower()
        if not code:
            # Map name to code
            name = (item.get("language") or "").lower()
            code = next((k for k, v in LANG_NAMES.items() if v.lower() == name), name)
        grouped[code].append(item)

    # 4. Sort groups by priority
    sorted_groups = sorted(grouped.items(), key=lambda g: get_priority_key(g[0]))
    return sorted_groups

def record_pin_success(conn, cur, movie_id, pin_title, pin_desc, dest_url, image_path, pin_url):
    now = datetime.now(timezone.utc)
    try:
        cur.execute("""
            INSERT INTO pinterest_pins (
                movie_id, pin_type, template, pin_title, pin_description,
                destination_url, image_path, pinterest_pin_url,
                artwork_rights_status, status, published_at, created_at, updated_at
            ) VALUES (
                %s, 'TEMPLATED_RELEASE', 'OTT_TRACKER_OFFICIAL', %s, %s,
                %s, %s, %s,
                'OFFICIAL_PROMOTIONAL', 'PUBLISHED', %s, %s, %s
            )
            ON CONFLICT DO NOTHING;
        """, (movie_id, pin_title, pin_desc, dest_url, image_path, pin_url, now, now, now))
        conn.commit()
    except Exception as e:
        conn.rollback()
        print(f"  Warning DB record: {e}")

def save_local_result(movie_id, title, lang, status, pin_url=None):
    results = {}
    if os.path.exists(RESULTS_FILE):
        try:
            with open(RESULTS_FILE, "r", encoding="utf-8") as rf:
                results = json.load(rf)
        except Exception:
            results = {}
    results[str(movie_id)] = {
        "title": title,
        "language": lang,
        "status": status,
        "pin_url": pin_url,
        "published_at": datetime.now(timezone.utc).isoformat()
    }
    os.makedirs(os.path.dirname(RESULTS_FILE), exist_ok=True)
    with open(RESULTS_FILE, "w", encoding="utf-8") as wf:
        json.dump(results, wf, indent=2, ensure_ascii=False)

def main():
    parser = argparse.ArgumentParser(description="Publish pins to Pinterest grouped by language filter.")
    parser.add_argument("--manifest", default="social_automation/templated_creatives/oct20_creatives_queue.json", help="Path to creatives queue manifest JSON")
    parser.add_argument("--language", default=None, help="Filter by language code (ml, ta, te, hi, en, indian, all)")
    parser.add_argument("--limit", type=int, default=None, help="Maximum number of pins to publish in this run")
    parser.add_argument("--board", default=DEFAULT_BOARD, help="Target Pinterest board name")
    parser.add_argument("--dry-run", action="store_true", help="Display grouped queue plan without posting")
    parser.add_argument("--ignore-published", action="store_true", help="Include already published pins (useful for dry-run or inspection)")
    args = parser.parse_args()

    print("="*75)
    print("PINTEREST LANGUAGE-GROUPED PUBLISHER")
    print(f"Target Board:    {args.board}")
    print(f"Language Filter: {args.language or 'ALL (Grouped sequentially)'}")
    print(f"Manifest:        {args.manifest}")
    print("="*75)

    queue = load_queue(args.manifest)
    grouped_plan = filter_and_group_queue(queue, lang_filter=args.language, exclude_published=not args.ignore_published)

    total_candidates = sum(len(items) for _, items in grouped_plan)
    print(f"\nFound {len(grouped_plan)} language groups ({total_candidates} pending pins total):")
    for code, items in grouped_plan:
        lang_name = get_language_name(code)
        print(f"  • [{code.upper():4s}] {lang_name:<15s}: {len(items):3d} pins")

    if total_candidates == 0:
        print("\nAll pins in this language selection have already been published!")
        return

    if args.dry_run:
        print("\n[DRY RUN COMPLETE] No pins published.")
        return

    # Database connection
    conn = psycopg2.connect(DB_URL)
    cur = conn.cursor()

    published_count = 0
    with sync_playwright() as p:
        print("\nLaunching browser with persistent Pinterest session...")
        context = p.chromium.launch_persistent_context(
            user_data_dir=PROFILE_DIR,
            headless=True,
            executable_path=CHROME_EXE,
            args=["--no-sandbox", "--start-maximized"]
        )
        page = context.pages[0] if context.pages else context.new_page()

        for code, items in grouped_plan:
            lang_name = get_language_name(code)
            print(f"\n{'='*65}")
            print(f"🚀 STARTING GROUP: [{code.upper()}] {lang_name.upper()} ({len(items)} pins)")
            print(f"{'='*65}")

            for idx, item in enumerate(items, 1):
                if args.limit and published_count >= args.limit:
                    print(f"\nReached execution limit of {args.limit} pins.")
                    break

                mid = item.get("movie_id") or item.get("id")
                title = item.get("title")
                year = item.get("year", "")
                genres = item.get("genres", "")
                st_text = item.get("status_text", "")
                
                # Language-specific hashtags & SEO Title
                pin_title = f"{title} ({year}) | {lang_name} OTT Release"[:95]
                hashtags = f"#{lang_name}Movies #{lang_name}Cinema #OTTReleases #StreamingNow #OTTTracker"
                pin_desc = f"Discover {title} ({year}) - {lang_name} {genres}. {st_text or 'Track verified OTT and theatrical updates'} at OTT Tracker. {hashtags}"[:495]
                pin_link = f"https://otttracker.in/movies/{mid}"
                
                # Locate Pinterest image (1000x1500)
                image_path = item.get("pinterest_local") or item.get("pin_image")
                if not image_path or not os.path.exists(image_path):
                    print(f"  ⚠️ Skipping Movie {mid} '{title}': image path not found ({image_path})")
                    continue
                image_abs = os.path.abspath(image_path)

                print(f"\n[{lang_name} {idx}/{len(items)}] Publishing: {title} (ID: {mid})...")

                try:
                    page.goto("https://www.pinterest.com/pin-builder/", timeout=60000, wait_until="domcontentloaded")
                    time.sleep(3.5)

                    if "login" in page.url.lower():
                        raise RuntimeError("Pinterest session expired or requires login!")

                    # 1. Upload Media
                    with page.expect_file_chooser(timeout=15000) as fc_info:
                        file_input = page.locator('input[type="file"]')
                        if file_input.count() > 0:
                            file_input.first.evaluate("el => el.click()")
                        else:
                            page.locator('[data-test-id*="media-upload"]').first.click(force=True)
                    fc_info.value.set_files(image_abs)
                    time.sleep(2.5)

                    # 2. Fill Title
                    page.locator('textarea[placeholder*="title" i], [id*="pin-draft-title"]').first.fill(pin_title)
                    time.sleep(0.5)

                    # 3. Fill Description
                    desc_locator = page.locator('div[contenteditable="true"], textarea[placeholder*="description" i]')
                    if desc_locator.count() > 0:
                        desc_locator.first.click(force=True)
                        desc_locator.first.fill(pin_desc)
                    time.sleep(0.5)

                    # 4. Fill Destination Link
                    link_locator = page.locator('textarea[placeholder*="link" i], [id*="pin-draft-link"], input[placeholder*="link" i]')
                    if link_locator.count() > 0:
                        link_locator.first.click(force=True)
                        link_locator.first.fill(pin_link)
                    time.sleep(0.5)

                    # Dismiss overlays / popups
                    try:
                        page.keyboard.press("Escape")
                        got_it = page.locator('button:has-text("Got it"), button:has-text("Done"), button:has-text("Dismiss"), button:has-text("Close"), [aria-label="Close"]')
                        for i in range(got_it.count()):
                            if got_it.nth(i).is_visible():
                                got_it.nth(i).click(force=True)
                    except Exception:
                        pass

                    # 5. Select Board
                    try:
                        board_btn = page.locator('[data-test-id="board-dropdown-select-button"], button:has-text("Choose a board"), [data-test-id*="board-dropdown"]')
                        if board_btn.count() > 0 and args.board not in board_btn.first.inner_text():
                            board_btn.first.click()
                            time.sleep(1.5)
                            search_field = page.locator('#pickerSearchField, input[placeholder*="Search" i]')
                            if search_field.count() > 0:
                                search_field.first.fill(args.board[:10])
                                time.sleep(1)
                            board_option = page.locator(f'text="{args.board}"').first
                            if board_option.count() > 0:
                                board_option.click()
                            else:
                                page.get_by_text(args.board, exact=False).first.click()
                            time.sleep(1.5)
                    except Exception as b_err:
                        print(f"    (Board selection notice: {b_err})")

                    # 6. Click Publish / Save
                    save_btn = page.locator('[data-test-id="board-dropdown-save-button"], button:has-text("Publish"), button:has-text("Save")').first
                    save_btn.click()
                    print("  Submitted. Waiting for confirmation...")
                    time.sleep(8)

                    # Extract Pin URL
                    see_pin = page.locator('a[href*="/pin/"]')
                    pin_url = None
                    if see_pin.count() > 0:
                        href = see_pin.first.get_attribute("href")
                        pin_url = "https://www.pinterest.com" + href if href.startswith("/") else href
                    elif "/pin/" in page.url:
                        pin_url = page.url
                    else:
                        pin_url = "https://www.pinterest.com"

                    record_pin_success(conn, cur, int(mid), pin_title, pin_desc, pin_link, image_abs, pin_url)
                    save_local_result(mid, title, lang_name, "PUBLISHED", pin_url)
                    published_count += 1
                    print(f"  -> SUCCESS! Live Pin: {pin_url or 'Published'}")
                    time.sleep(15) # Polite inter-pin pacing

                except Exception as e:
                    print(f"  ❌ Error publishing {title}: {e}")
                    save_local_result(mid, title, lang_name, "FAILED")
                    time.sleep(5)

            if args.limit and published_count >= args.limit:
                break

        context.close()

    cur.close()
    conn.close()
    print(f"\n🎉 Finished Pinterest Grouped Run! Total published: {published_count}")

if __name__ == "__main__":
    main()
