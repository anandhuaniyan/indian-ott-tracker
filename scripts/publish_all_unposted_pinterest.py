import os
import sys
sys.stdout.reconfigure(encoding='utf-8')
sys.stderr.reconfigure(encoding='utf-8')
import json
import time
import re
from datetime import datetime, timezone
from pathlib import Path
from playwright.sync_api import sync_playwright
import psycopg2

profile_dir = r"C:\Users\anadh\.gemini\antigravity-ide\brain\0d7740c2-52d3-4cd3-9642-5254937a13bd\scratch\pinterest_profile"
chrome_exe = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
target_board = "OTT Releases & Streaming Updates"
results_file = os.path.abspath(r"social_automation/templated_creatives/pinterest_published_results.json")

# 1. Collect previously published pins
already_published = set()
for fpath in ["pinterest_all_results.json", "pinterest_today_results.json", results_file]:
    if os.path.exists(fpath):
        try:
            with open(fpath, "r", encoding="utf-8") as f:
                d = json.load(f)
                for mid_str, info in d.items():
                    if info.get("status") in ("PUBLISHED", "PINNED", "SUBMITTED"):
                        already_published.add(int(mid_str))
        except Exception:
            pass

# Check database for published pins
try:
    conn = psycopg2.connect("postgresql://ott_user:JCOMWIlEtbgOQwenO0NZryA2GTOhC73cwhSTuZWZNkGizspwRj1LL9WCReglyRlD@localhost:5433/ott_tracker")
    cur = conn.cursor()
    cur.execute("SELECT DISTINCT movie_id FROM pinterest_pins WHERE status = 'PUBLISHED';")
    for r in cur.fetchall():
        if r[0]:
            already_published.add(int(r[0]))
    cur.close()
    conn.close()
except Exception as e:
    print(f"Warning DB query: {e}")

print(f"Loaded {len(already_published)} previously published movie IDs on Pinterest.")

# 2. Build Candidate Queue
queue = []
seen_ids = set()

# A. From today's catalog additions queue (169 items)
today_manifest = "social_automation/templated_creatives/today_creatives_queue.json"
if os.path.exists(today_manifest):
    with open(today_manifest, "r", encoding="utf-8") as f:
        today_items = json.load(f)
        for item in today_items:
            mid = item["id"]
            if mid not in already_published and mid not in seen_ids:
                img_path = item.get("pin_image")
                if img_path and os.path.exists(img_path):
                    queue.append({
                        "id": mid,
                        "title": item["title"],
                        "pin_title": item["pin_title"][:95],
                        "description": item["pin_description"],
                        "link": item["destination_url"],
                        "image": os.path.abspath(img_path)
                    })
                    seen_ids.add(mid)

# B. From ready_for_ai / generated packages
gen_dir = Path("social_automation/generated")
if gen_dir.exists():
    for folder in sorted(gen_dir.iterdir()):
        if folder.is_dir():
            m = re.match(r"^(\d+)_", folder.name)
            if not m:
                continue
            mid = int(m.group(1))
            if mid in already_published or mid in seen_ids:
                continue
            
            # Find image
            img_path = None
            for fname in ["pinterest.png", "pinterest.jpg"]:
                p = folder / fname
                if p.exists():
                    img_path = p
                    break
            if not img_path:
                continue
                
            report_file = folder / "generation_report.json"
            title = folder.name.split("_", 1)[-1].replace("_", " ")
            status_text = "Coming Soon to OTT"
            if report_file.exists():
                try:
                    rep = json.loads(report_file.read_text(encoding="utf-8"))
                    title = rep.get("title", title)
                    status_text = rep.get("status_text", status_text)
                except Exception:
                    pass
                    
            pin_title = f"{title} — {status_text}"[:95]
            desc = f"Watch {title} on OTT. Streaming status: {status_text}. Find confirmed release dates and streaming updates on OTT Tracker."
            link = f"https://otttracker.in/movies/{mid}"
            
            queue.append({
                "id": mid,
                "title": title,
                "pin_title": pin_title,
                "description": desc,
                "link": link,
                "image": str(img_path.resolve())
            })
            seen_ids.add(mid)

print(f"Total remaining unposted Pinterest candidates queued: {len(queue)}")

results = {}
if os.path.exists(results_file):
    try:
        with open(results_file, "r", encoding="utf-8") as f:
            results = json.load(f)
    except Exception:
        results = {}

def sync_pin_to_db(mid, title, pin_title, desc, link, img_path, pin_url):
    try:
        c = psycopg2.connect("postgresql://ott_user:JCOMWIlEtbgOQwenO0NZryA2GTOhC73cwhSTuZWZNkGizspwRj1LL9WCReglyRlD@localhost:5433/ott_tracker")
        cur = c.cursor()
        cur.execute("""
            INSERT INTO pinterest_pins (
                movie_id, pin_type, pin_title, pin_description, destination_url, 
                image_path, pinterest_pin_url, artwork_rights_status, status, 
                published_at, created_at, updated_at
            )
            VALUES (%s, 'TEMPLATED_RELEASE', %s, %s, %s, %s, %s, 'OFFICIAL_PROMOTIONAL', 'PUBLISHED', NOW(), NOW(), NOW())
            ON CONFLICT DO NOTHING;
        """, (mid, pin_title, desc, link, img_path, pin_url))
        c.commit()
        cur.close()
        c.close()
    except Exception as e:
        print(f"  [DB Sync Note] {e}")

if not queue:
    print("All pins are already published! Nothing remaining in queue.")
    sys.exit(0)

with sync_playwright() as p:
    context = p.chromium.launch_persistent_context(
        user_data_dir=profile_dir,
        headless=True,
        executable_path=chrome_exe,
        args=["--no-sandbox", "--start-maximized"]
    )
    page = context.pages[0] if context.pages else context.new_page()

    for i, item in enumerate(queue, 1):
        mid = str(item["id"])
        title = item["title"]

        if mid in results and results[mid].get("status") in ("PUBLISHED", "PINNED", "SUBMITTED"):
            print(f"[{i}/{len(queue)}] {title} (ID {mid}) already recorded as published.")
            continue

        print(f"\n[{i}/{len(queue)}] Publishing to Pinterest: {title} (ID {mid})...")
        image_path = item["image"]
        pin_title = item["pin_title"][:95]
        pin_desc = item["description"]
        pin_link = item["link"]

        try:
            page.goto("https://www.pinterest.com/pin-builder/", timeout=60000, wait_until="domcontentloaded")
            time.sleep(4)

            # Check if login required
            if "login" in page.url.lower():
                raise RuntimeError("Pinterest session expired or requires login!")

            # 1. Upload Media
            with page.expect_file_chooser(timeout=15000) as fc_info:
                file_input = page.locator('input[type="file"]')
                if file_input.count() > 0:
                    file_input.first.evaluate("el => el.click()")
                else:
                    page.locator('[data-test-id*="media-upload"]').first.click(force=True)
            fc_info.value.set_files(image_path)
            time.sleep(3)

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
            time.sleep(1)

            # 5. Select Board
            board_btn = page.locator('[data-test-id="board-dropdown-select-button"]')
            if board_btn.count() > 0 and target_board not in board_btn.inner_text():
                board_btn.click()
                time.sleep(2)
                search_field = page.locator('#pickerSearchField, input[placeholder*="Search" i]')
                if search_field.count() > 0:
                    search_field.first.fill("Streaming")
                    time.sleep(1)
                board_option = page.locator(f'text="{target_board}"').first
                if board_option.count() > 0:
                    board_option.click()
                else:
                    page.get_by_text(target_board, exact=False).first.click()
                time.sleep(2)

            # 6. Click Publish / Save Button
            save_btn = page.locator('[data-test-id="board-dropdown-save-button"], button:has-text("Publish")').first
            save_btn.click()
            time.sleep(8)

            # 7. Extract Pin URL
            see_pin = page.locator('a[href*="/pin/"]')
            pin_url = None
            if see_pin.count() > 0:
                href = see_pin.first.get_attribute("href")
                pin_url = "https://www.pinterest.com" + href if href.startswith("/") else href
            elif "/pin/" in page.url:
                pin_url = page.url

            results[mid] = {
                "title": title,
                "status": "PUBLISHED" if pin_url else "SUBMITTED",
                "pin_url": pin_url,
                "published_at": datetime.now(timezone.utc).isoformat()
            }
            print(f" -> SUCCESS: [{mid}] {title} => {results[mid]['pin_url']}")

            # Sync to DB
            sync_pin_to_db(int(mid), title, pin_title, pin_desc, pin_link, image_path, pin_url)

        except Exception as e:
            print(f" -> ERROR publishing {title}: {e}")
            results[mid] = {
                "title": title,
                "status": "FAILED",
                "error": str(e),
                "attempted_at": datetime.now(timezone.utc).isoformat()
            }

        # Save progress after every pin
        with open(results_file, "w", encoding="utf-8") as f:
            json.dump(results, f, indent=2)

        # Human-like polite pacing
        time.sleep(4)

    context.close()

print("\n" + "="*70)
print(f"PINTEREST PUBLISHING COMPLETED. Total processed: {len(queue)}")
print("="*70)
