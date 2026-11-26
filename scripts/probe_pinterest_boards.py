import sys
sys.stdout.reconfigure(encoding='utf-8')
from playwright.sync_api import sync_playwright
import time

profile_dir = r"C:\Users\anadh\.gemini\antigravity-ide\brain\0d7740c2-52d3-4cd3-9642-5254937a13bd\scratch\pinterest_profile"
chrome_exe = r"C:\Program Files\Google\Chrome\Application\chrome.exe"

with sync_playwright() as p:
    ctx = p.chromium.launch_persistent_context(user_data_dir=profile_dir, headless=True, executable_path=chrome_exe)
    page = ctx.pages[0] if ctx.pages else ctx.new_page()
    page.goto("https://www.pinterest.com/pin-builder/", wait_until="domcontentloaded")
    time.sleep(4)
    # Check current board selector
    board_btn = page.locator('button:has-text("Choose a board"), button:has-text("OTT Releases"), [data-test-id*="board-dropdown"]')
    if board_btn.count() > 0:
        board_btn.first.click()
        time.sleep(2)
        elements = page.locator('[role="option"], [role="listitem"], [data-test-id*="board"]').all_text_contents()
        clean = [e.strip() for e in elements if e.strip() and not e.strip().startswith("Save")]
        print("Available boards:", clean[:20])
    else:
        print("Could not find board button")
    ctx.close()
