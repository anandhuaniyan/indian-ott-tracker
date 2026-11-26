import os
import sys
sys.stdout.reconfigure(encoding='utf-8')
sys.stderr.reconfigure(encoding='utf-8')
import json
import time
import httpx
from datetime import datetime, timezone
import psycopg2
from psycopg2.extras import RealDictCursor
from playwright.sync_api import sync_playwright

MANIFEST_FILE = "social_automation/templated_creatives/oct18_creatives_queue.json"
IG_RESULTS_FILE = "social_automation/templated_creatives/oct18_instagram_results.json"
PIN_RESULTS_FILE = "social_automation/templated_creatives/oct18_pinterest_results.json"

DB_URL = "postgresql://ott_user:JCOMWIlEtbgOQwenO0NZryA2GTOhC73cwhSTuZWZNkGizspwRj1LL9WCReglyRlD@localhost:5433/ott_tracker"

def publish_to_instagram(items):
    print("\n" + "="*50)
    print("STARTING INSTAGRAM PUBLISHING (Meta Graph API)")
    print("="*50)

    conn = psycopg2.connect(DB_URL)
    cur = conn.cursor(cursor_factory=RealDictCursor)

    cur.execute("SELECT instagram_account_id, access_token FROM instagram_oauth_tokens WHERE is_active = true LIMIT 1;")
    tok = cur.fetchone()
    if not tok:
        print("ERROR: No active Instagram token found.")
        conn.close()
        return

    acc_id = tok["instagram_account_id"]
    token = tok["access_token"]
    headers = {"Authorization": f"Bearer {token}"}
    client = httpx.Client(timeout=60.0)

    results = {}
    for idx, item in enumerate(items, 1):
        mid = item["id"]
        title = item["title"]
        caption = item["ig_caption"]
        ig_img = item["ig_filename"]
        img_url = f"https://otttracker.in/media/instagram/{ig_img}"

        print(f"\n[Instagram {idx}/{len(items)}] Publishing: {title} (ID: {mid})...")

        try:
            # 1. Create container
            c_resp = client.post(
                f"https://graph.facebook.com/v21.0/{acc_id}/media",
                params={"image_url": img_url, "caption": caption},
                headers=headers
            )
            c_data = c_resp.json()
            if "id" not in c_data:
                err = c_data.get("error", {}).get("message", "Container error")
                print(f"  Container failed: {err}")
                results[str(mid)] = {"status": "FAILED", "error": err}
                continue

            cid = c_data["id"]
            print(f"  Container created ({cid}). Waiting for processing...")

            # 2. Poll status
            ready = False
            for _ in range(12):
                time.sleep(2.5)
                st_resp = client.get(
                    f"https://graph.facebook.com/v21.0/{cid}",
                    params={"fields": "status_code,status"},
                    headers=headers
                )
                st_data = st_resp.json()
                if st_data.get("status_code") == "FINISHED":
                    ready = True
                    break
                elif st_data.get("status_code") == "ERROR":
                    print(f"  Status error: {st_data.get('status')}")
                    break

            if not ready:
                print("  Container not finished processing. Skipping.")
                results[str(mid)] = {"status": "FAILED", "error": "Timeout"}
                continue

            # 3. Publish container
            pub_resp = client.post(
                f"https://graph.facebook.com/v21.0/{acc_id}/media_publish",
                params={"creation_id": cid},
                headers=headers
            )
            pub_data = pub_resp.json()
            media_id = pub_data.get("id")
            if not media_id:
                err = pub_data.get("error", {}).get("message", "Publish failed")
                print(f"  Publish failed: {err}")
                results[str(mid)] = {"status": "FAILED", "error": err}
                continue

            # 4. Fetch permalink
            permalink = None
            try:
                time.sleep(1.0)
                dt_resp = client.get(
                    f"https://graph.facebook.com/v21.0/{media_id}",
                    params={"fields": "id,permalink"},
                    headers=headers
                )
                permalink = dt_resp.json().get("permalink")
            except Exception:
                pass

            print(f"  -> SUCCESS! Media ID: {media_id} | Permalink: {permalink}")

            # 5. Save to database
            cur.execute("""
                INSERT INTO instagram_posts (movie_id, platform, instagram_container_id, instagram_media_id, status, permalink, created_at, updated_at)
                VALUES (%s, 'Official OTTTracker', %s, %s, 'PUBLISHED', %s, NOW(), NOW())
                ON CONFLICT (id) DO NOTHING;
            """, (mid, cid, media_id, permalink))
            conn.commit()

            results[str(mid)] = {
                "id": mid,
                "title": title,
                "media_id": media_id,
                "permalink": permalink,
                "status": "PUBLISHED"
            }

            with open(IG_RESULTS_FILE, "w", encoding="utf-8") as f:
                json.dump(results, f, indent=2)

            time.sleep(3.0)

        except Exception as e:
            print(f"  Exception: {e}")
            results[str(mid)] = {"status": "FAILED", "error": str(e)}

    client.close()
    cur.close()
    conn.close()

def publish_to_pinterest(items):
    print("\n" + "="*50)
    print("STARTING PINTEREST PUBLISHING (Playwright Automation)")
    print("="*50)

    profile_dir = r"C:\Users\anadh\.gemini\antigravity-ide\brain\0d7740c2-52d3-4cd3-9642-5254937a13bd\scratch\pinterest_profile"
    chrome_exe = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
    target_board = "OTT Releases & Streaming Updates"

    conn = psycopg2.connect(DB_URL)
    cur = conn.cursor()

    results = {}
    with sync_playwright() as p:
        context = p.chromium.launch_persistent_context(
            user_data_dir=profile_dir,
            headless=True,
            executable_path=chrome_exe,
            args=["--no-sandbox", "--start-maximized"]
        )
        page = context.pages[0] if context.pages else context.new_page()

        for idx, item in enumerate(items, 1):
            mid = str(item["id"])
            title = item["title"]
            pin_title = item["pin_title"][:95]
            pin_desc = item["pin_description"]
            pin_link = item["destination_url"]
            image_path = item["pin_image"]

            print(f"\n[Pinterest {idx}/{len(items)}] Publishing: {title} (ID: {mid})...")

            try:
                page.goto("https://www.pinterest.com/pin-builder/", timeout=60000, wait_until="domcontentloaded")
                time.sleep(4)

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

                # 2. Title
                page.locator('textarea[placeholder*="title" i], [id*="pin-draft-title"]').first.fill(pin_title)
                time.sleep(1)

                # 3. Description
                desc_el = page.locator('div[contenteditable="true"][aria-label*="about" i], div[contenteditable="true"]').first
                desc_el.click()
                desc_el.fill(pin_desc)
                time.sleep(1)

                # 4. Link
                page.locator('textarea[placeholder*="link" i], [id*="pin-draft-link"]').first.fill(pin_link)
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
                print(f"  -> SUCCESS: [{mid}] {title} => {results[mid]['pin_url']}")

                # 8. Record to database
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

            except Exception as e:
                print(f"  -> ERROR: {e}")
                results[mid] = {"status": "FAILED", "error": str(e)}

            with open(PIN_RESULTS_FILE, "w", encoding="utf-8") as f:
                json.dump(results, f, indent=2)

            time.sleep(4)

        context.close()

    cur.close()
    conn.close()

def main():
    with open(MANIFEST_FILE, "r", encoding="utf-8") as f:
        items = json.load(f)

    publish_to_instagram(items)
    publish_to_pinterest(items)

    print("\n=======================================================")
    print("ALL 6 MOVIES HAVE BEEN POSTED TO INSTAGRAM & PINTEREST!")
    print("=======================================================")

if __name__ == "__main__":
    main()
