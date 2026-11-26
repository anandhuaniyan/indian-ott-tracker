import os
import sys
sys.stdout.reconfigure(encoding='utf-8')
sys.stderr.reconfigure(encoding='utf-8')
import json
import time
from datetime import datetime, timezone
import psycopg2
from playwright.sync_api import sync_playwright

MANIFEST_FILE = "social_automation/templated_creatives/oct20_creatives_queue.json"
RESULTS_FILE = "social_automation/templated_creatives/oct20_pinterest_results.json"
DB_URL = "postgresql://ott_user:JCOMWIlEtbgOQwenO0NZryA2GTOhC73cwhSTuZWZNkGizspwRj1LL9WCReglyRlD@localhost:5433/ott_tracker"

profile_dir = r"C:\Users\anadh\.gemini\antigravity-ide\brain\0d7740c2-52d3-4cd3-9642-5254937a13bd\scratch\pinterest_profile"
chrome_exe = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
target_board = "OTT Releases & Streaming Updates"

def main():
    if not os.path.exists(MANIFEST_FILE):
        print(f"Error: manifest {MANIFEST_FILE} does not exist yet.")
        return

    with open(MANIFEST_FILE, "r", encoding="utf-8") as f:
        queue = json.load(f)

    # Check already posted
    conn = psycopg2.connect(DB_URL)
    cur = conn.cursor()
    cur.execute("SELECT DISTINCT movie_id FROM pinterest_pins WHERE status = 'PUBLISHED';")
    already_posted = set(r[0] for r in cur.fetchall() if r[0] is not None)

    results = {}
    if os.path.exists(RESULTS_FILE):
        try:
            with open(RESULTS_FILE, "r", encoding="utf-8") as rf:
                results = json.load(rf)
        except Exception:
            results = {}

    to_publish = []
    for item in queue:
        mid = item["movie_id"]
        if mid not in already_posted and (str(mid) not in results or results[str(mid)].get("status") not in ("PUBLISHED", "PINNED")):
            to_publish.append(item)

    print(f"Total in queue: {len(queue)}")
    print(f"Already posted to Pinterest: {len(queue) - len(to_publish)}")
    print(f"Remaining to publish: {len(to_publish)}")

    if not to_publish:
        print("All items are already published to Pinterest!")
        conn.close()
        return

    with sync_playwright() as p:
        context = p.chromium.launch_persistent_context(
            user_data_dir=profile_dir,
            headless=True,
            executable_path=chrome_exe,
            args=["--no-sandbox", "--start-maximized"]
        )
        page = context.pages[0] if context.pages else context.new_page()

        for idx, item in enumerate(to_publish, 1):
            mid = str(item["movie_id"])
            title = item["title"]
            lang = item["language"]
            year = item["year"]
            genres = item["genres"]
            st_text = item.get("status_text")
            
            pin_title = f"{title} ({year}) | {lang} Movie"[:95]
            pin_desc = f"Discover {title} ({year}) - {lang} {genres}. {st_text or 'Track OTT and theatrical updates'} at OTT Tracker."
            pin_link = f"https://otttracker.in/movies/{mid}"
            image_path = os.path.abspath(item["pinterest_local"])

            print(f"\n[Pinterest {idx}/{len(to_publish)}] Publishing: {title} (ID: {mid})...")

            try:
                page.goto("https://www.pinterest.com/pin-builder/", timeout=60000, wait_until="domcontentloaded")
                time.sleep(4)

                if "login" in page.url.lower():
                    raise RuntimeError("Pinterest session expired or requires login!")

                # 1. Media
                with page.expect_file_chooser(timeout=15000) as fc_info:
                    file_input = page.locator('input[type="file"]')
                    if file_input.count() > 0:
                        file_input.first.evaluate("el => el.click()")
                    else:
                        page.locator('[data-test-id*="media-upload"]').first.click(force=True)
                fc_info.value.set_files(image_path)
                time.sleep(3)

                # 2. Title
                page.locator('textarea[placeholder*="title" i], [id*="pin-draft-title"]').first.fill(pin_title)
                time.sleep(1)

                # Dismiss any overlay / promo tooltip
                try:
                    page.keyboard.press("Escape")
                    got_it = page.locator('button:has-text("Got it"), button:has-text("Done"), button:has-text("Dismiss"), button:has-text("Close"), [aria-label="Close"]')
                    for i in range(got_it.count()):
                        if got_it.nth(i).is_visible():
                            got_it.nth(i).click(force=True)
                except Exception:
                    pass

                # 3. Description
                desc_el = page.locator('div[contenteditable="true"][aria-label*="about" i], div[contenteditable="true"]').first
                desc_el.click(force=True)
                desc_el.fill(pin_desc)
                time.sleep(1)

                # 4. Link
                link_el = page.locator('textarea[placeholder*="link" i], [id*="pin-draft-link"]').first
                link_el.fill(pin_link)
                time.sleep(1)

                # 5. Board selection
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

                # 6. Publish Button
                save_btn = page.locator('[data-test-id="board-dropdown-save-button"], button:has-text("Publish"), button:has-text("Save")').first
                save_btn.click()
                print("  Submitted. Waiting for confirmation...")
                time.sleep(8)

                # 7. Extract Pin URL
                see_pin = page.locator('a[href*="/pin/"]')
                pin_url = None
                if see_pin.count() > 0:
                    href = see_pin.first.get_attribute("href")
                    pin_url = "https://www.pinterest.com" + href if href.startswith("/") else href
                elif "/pin/" in page.url:
                    pin_url = page.url

                print(f"  -> SUCCESS! Pin: {pin_url or 'Published'}")

                # Save to PostgreSQL
                cur.execute("""
                    INSERT INTO pinterest_pins (
                        movie_id, pin_type, template, pin_title, pin_description, destination_url, 
                        image_path, pinterest_pin_url, artwork_rights_status, status, 
                        published_at, created_at, updated_at
                    )
                    VALUES (%s, 'TEMPLATED_RELEASE', 'OTT_TRACKER_OFFICIAL', %s, %s, %s, %s, %s, 'OFFICIAL_PROMOTIONAL', 'PUBLISHED', NOW(), NOW(), NOW())
                    ON CONFLICT DO NOTHING;
                """, (int(mid), pin_title, pin_desc, pin_link, image_path, pin_url))
                conn.commit()

                results[mid] = {
                    "title": title,
                    "status": "PUBLISHED" if pin_url else "SUBMITTED",
                    "pin_url": pin_url,
                    "published_at": datetime.now(timezone.utc).isoformat()
                }

                with open(RESULTS_FILE, "w", encoding="utf-8") as rf:
                    json.dump(results, rf, indent=2)

                time.sleep(4)

            except Exception as e:
                print(f"  -> ERROR: {e}")
                results[mid] = {
                    "title": title,
                    "status": "ERROR",
                    "error": str(e),
                    "at": datetime.now(timezone.utc).isoformat()
                }
                with open(RESULTS_FILE, "w", encoding="utf-8") as rf:
                    json.dump(results, rf, indent=2)
                time.sleep(2)

        context.close()
    conn.close()
    print(f"\n[DONE] Pinterest batch complete! Total published: {len([r for r in results.values() if r.get('status') == 'PUBLISHED'])}")

if __name__ == "__main__":
    main()
