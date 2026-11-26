import json
import time
import os
from playwright.sync_api import sync_playwright

profile_dir = r"C:\Users\anadh\.gemini\antigravity-ide\brain\0d7740c2-52d3-4cd3-9642-5254937a13bd\scratch\pinterest_profile"
chrome_exe = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
results_file = r"C:\Users\anadh\.gemini\antigravity-ide\brain\d6ade00a-e444-44a6-bf96-5e81ad3c6190\pinterest_publishing_batch2_results.json"
target_board = "OTT Releases & Streaming Updates"

NEW_PINS = [
    {
        "id": "47991",
        "title": "Pocket Novel",
        "pin_title": "Pocket Novel (2026) | Upcoming OTT & Theatrical Release",
        "description": "Pocket Novel (2026) Tamil Crime Thriller Drama movie. Status: Coming Soon to Streaming. Track official digital release dates, direct OTT links, and verified streaming updates on OTT Tracker.",
        "link": "https://otttracker.in/movies/47991",
        "pinterest_image": os.path.abspath(r"social_automation\social_creatives\pinterest\47991_pocket_novel_pinterest.jpg")
    },
    {
        "id": "47809",
        "title": "Khosla Ka Ghosla 2",
        "pin_title": "Khosla Ka Ghosla 2 (2027) | Upcoming OTT & Theatrical Release",
        "description": "Khosla Ka Ghosla 2 (2027) Hindi Family Comedy movie. The saga continues! Status: Coming Soon to Streaming. Track official digital release dates and verified streaming updates on OTT Tracker.",
        "link": "https://otttracker.in/movies/47809",
        "pinterest_image": os.path.abspath(r"social_automation\social_creatives\pinterest\47809_khosla_ka_ghosla_2_pinterest.jpg")
    }
]

# Load existing results
results = {}
if os.path.exists(results_file):
    try:
        with open(results_file, "r", encoding="utf-8") as f:
            results = json.load(f)
    except Exception:
        results = {}

print(f"Starting Pinterest publishing for 2 new titles. Total: {len(NEW_PINS)}")

with sync_playwright() as p:
    context = p.chromium.launch_persistent_context(
        user_data_dir=profile_dir,
        headless=True,
        executable_path=chrome_exe,
        args=["--no-sandbox", "--start-maximized"]
    )
    page = context.pages[0] if context.pages else context.new_page()
    
    for i, item in enumerate(NEW_PINS, 1):
        mid = str(item["id"])
        title = item["title"]
        
        if mid in results and results[mid].get("status") == "PUBLISHED":
            print(f"[{i}/{len(NEW_PINS)}] {title} (ID {mid}) already published: {results[mid].get('pin_url')}")
            continue
            
        print(f"\n[{i}/{len(NEW_PINS)}] Publishing {title} (ID {mid})...")
        image_path = item["pinterest_image"]
        pin_title = item["pin_title"][:95]
        pin_desc = item["description"]
        pin_link = item["link"]
        
        try:
            page.goto("https://www.pinterest.com/pin-builder/", timeout=60000, wait_until="domcontentloaded")
            time.sleep(5)
            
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
            
            # 5. Select Board
            board_btn = page.locator('[data-test-id="board-dropdown-select-button"]')
            if target_board not in board_btn.inner_text():
                board_btn.click()
                time.sleep(2)
                search_field = page.locator('#pickerSearchField, input[placeholder*="Search" i]')
                if search_field.count() > 0:
                    search_field.first.fill("Streaming")
                    time.sleep(2)
                board_option = page.locator(f'text="{target_board}"').first
                if board_option.count() > 0:
                    board_option.click()
                else:
                    page.get_by_text(target_board, exact=False).first.click()
                time.sleep(2)
                
            # Click Publish / Save
            save_btn = page.locator('[data-test-id="board-dropdown-save-button"], button:has-text("Publish")').first
            save_btn.click()
            time.sleep(8)
            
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
                "pin_url": pin_url
            }
            print(f" -> SUCCESS: {results[mid]}")
            
        except Exception as e:
            print(f" -> ERROR publishing {title}: {e}")
            results[mid] = {
                "title": title,
                "status": "FAILED",
                "error": str(e)
            }
            
        with open(results_file, "w", encoding="utf-8") as f:
            json.dump(results, f, indent=2)
            
        time.sleep(4)

    context.close()
print("Finished Pinterest publishing.")
