import json
import time
import os
import sys
from playwright.sync_api import sync_playwright

profile_dir = r"C:\Users\anadh\.gemini\antigravity-ide\brain\0d7740c2-52d3-4cd3-9642-5254937a13bd\scratch\pinterest_profile"
chrome_exe = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
target_board = "OTT Releases & Streaming Updates"
results_file = os.path.abspath(r"pinterest_all_results.json")

CANDIDATES = [
    # 1. Top High-Priority releases
    {
        "id": 6305,
        "title": "Vishwambhara",
        "pin_title": "Vishwambhara (2026) | Chiranjeevi | In Theatres Oct 16",
        "desc": "Vishwambhara (2026) Telugu Fantasy Action starring Megastar Chiranjeevi and Trisha Krishnan. In Theatres Tomorrow: Oct 16, 2026. Track official digital release dates and streaming updates on OTT Tracker.",
        "link": "https://otttracker.in/movies/6305",
        "image": os.path.abspath(r"social_automation\social_creatives\pinterest\6305_vishwambhara_pinterest.jpg")
    },
    {
        "id": 3907,
        "title": "Mayamma",
        "pin_title": "Mayamma (2026) | Streaming Now on ManoramaMAX",
        "desc": "Mayamma (2026) Malayalam Drama starring Ananya and Saiju Kurup. Now streaming on ManoramaMAX in India. Track direct OTT links and streaming details on OTT Tracker.",
        "link": "https://otttracker.in/movies/3907",
        "image": os.path.abspath(r"social_automation\social_creatives\pinterest\3907_mayamma_pinterest.jpg")
    },
    {
        "id": 47809,
        "title": "Khosla Ka Ghosla 2",
        "pin_title": "Khosla Ka Ghosla 2 (2027) | Upcoming OTT & Theatrical Release",
        "desc": "Khosla Ka Ghosla 2 (2027) Hindi Family Comedy. The saga continues! Status: Coming Soon to Streaming. Track verified streaming updates on OTT Tracker.",
        "link": "https://otttracker.in/movies/47809",
        "image": os.path.abspath(r"social_automation\social_creatives\pinterest\47809_khosla_ka_ghosla_2_pinterest.jpg")
    },
    # 2. Fresh Regional & Tomorrow's Theatricals
    {
        "id": 48371,
        "title": "Tu Meri Zindagi Hai",
        "pin_title": "Tu Meri Zindagi Hai (2026) | Hindi Romantic Drama",
        "desc": "Tu Meri Zindagi Hai (2026) Hindi Romantic Drama. Status: Coming Soon to Streaming. Track digital streaming dates and verified OTT updates on OTT Tracker.",
        "link": "https://otttracker.in/movies/48371",
        "image": os.path.abspath(r"media\instagram\48371_tu_meri_zindagi_hai_instagram.jpg")
    },
    {
        "id": 6310,
        "title": "Ranabaali",
        "pin_title": "Ranabaali (2026) | In Theatres Oct 16, 2026",
        "desc": "Ranabaali (2026) Telugu Period Action movie. In Theatres Tomorrow: Oct 16, 2026. Track OTT release dates and verified streaming updates on OTT Tracker.",
        "link": "https://otttracker.in/movies/6310",
        "image": os.path.abspath(r"media\instagram\6310_ranabaali_instagram.jpg")
    },
    {
        "id": 45034,
        "title": "Drones",
        "pin_title": "Drones (2026) | In Theatres Oct 16, 2026",
        "desc": "Drones (2026) Tamil Crime Thriller movie. In Theatres Tomorrow: Oct 16, 2026. Track verified OTT release updates on OTT Tracker.",
        "link": "https://otttracker.in/movies/45034",
        "image": os.path.abspath(r"media\instagram\45034_drones_instagram.jpg")
    },
    {
        "id": 6165,
        "title": "Seyon",
        "pin_title": "Seyon (2026) | In Theatres Oct 16, 2026",
        "desc": "Seyon (2026) Tamil Action Drama. In Theatres Tomorrow: Oct 16, 2026. Track verified release dates on OTT Tracker.",
        "link": "https://otttracker.in/movies/6165",
        "image": os.path.abspath(r"media\instagram\6165_seyon_instagram.jpg")
    },
    {
        "id": 45961,
        "title": "Crazy Kalyanam",
        "pin_title": "Crazy Kalyanam (2026) | In Theatres Oct 16, 2026",
        "desc": "Crazy Kalyanam (2026) Telugu Romantic Comedy. In Theatres Tomorrow: Oct 16, 2026. Track OTT release updates on OTT Tracker.",
        "link": "https://otttracker.in/movies/45961",
        "image": os.path.abspath(r"media\instagram\45961_crazy_kalyanam_instagram.jpg")
    },
    {
        "id": 6466,
        "title": "Prahaar",
        "pin_title": "Prahaar (2026) | In Theatres Oct 16, 2026",
        "desc": "Prahaar (2026) Hindi Action Thriller. In Theatres Tomorrow: Oct 16, 2026. Track verified OTT updates on OTT Tracker.",
        "link": "https://otttracker.in/movies/6466",
        "image": os.path.abspath(r"media\instagram\6466_prahaar_instagram.jpg")
    },
    {
        "id": 44228,
        "title": "Poniiy",
        "pin_title": "Poniiy (2026) | In Theatres Oct 16, 2026",
        "desc": "Poniiy (2026) Hindi Drama movie. In Theatres Tomorrow: Oct 16, 2026. Track streaming release dates on OTT Tracker.",
        "link": "https://otttracker.in/movies/44228",
        "image": os.path.abspath(r"media\instagram\44228_poniiy_instagram.jpg")
    },
    {
        "id": 12348,
        "title": "Nayyi Navelli",
        "pin_title": "Nayyi Navelli (2026) | In Theatres Oct 16, 2026",
        "desc": "Nayyi Navelli (2026) Hindi Drama movie. In Theatres Tomorrow: Oct 16, 2026. Track digital updates on OTT Tracker.",
        "link": "https://otttracker.in/movies/12348",
        "image": os.path.abspath(r"media\instagram\12348_nayyi_navelli_instagram.jpg")
    },
    {
        "id": 6303,
        "title": "Antha Ramuloru Chusukuntaru",
        "pin_title": "Antha Ramuloru Chusukuntaru (2026) | In Theatres Oct 16",
        "desc": "Antha Ramuloru Chusukuntaru (2026) Telugu Family Drama. In Theatres Tomorrow: Oct 16, 2026. Track official dates on OTT Tracker.",
        "link": "https://otttracker.in/movies/6303",
        "image": os.path.abspath(r"media\instagram\6303_antha_ramuloru_chusukuntaru_instagram.jpg")
    },
    {
        "id": 12327,
        "title": "VISA - Vintara Saradaga",
        "pin_title": "VISA - Vintara Saradaga (2026) | In Theatres Oct 17",
        "desc": "VISA - Vintara Saradaga (2026) Telugu Comedy Drama. In Theatres Oct 17, 2026. Track verified updates on OTT Tracker.",
        "link": "https://otttracker.in/movies/12327",
        "image": os.path.abspath(r"media\instagram\12327_visa___vintara_saradaga_instagram.jpg")
    },
    {
        "id": 48382,
        "title": "Lahukheda",
        "pin_title": "Lahukheda (2026) | Punjabi Drama Release",
        "desc": "Lahukheda (2026) Punjabi Drama film. Status: Coming Soon to Streaming. Track verified updates on OTT Tracker.",
        "link": "https://otttracker.in/movies/48382",
        "image": os.path.abspath(r"media\instagram\48382_lahukheda_instagram.jpg")
    },
    {
        "id": 48381,
        "title": "Beej",
        "pin_title": "Beej (2026) | Punjabi Drama Release",
        "desc": "Beej (2026) Punjabi Drama film. Status: Coming Soon to Streaming. Track digital release updates on OTT Tracker.",
        "link": "https://otttracker.in/movies/48381",
        "image": os.path.abspath(r"media\instagram\48381_beej_instagram.jpg")
    },
    {
        "id": 48279,
        "title": "Avedon",
        "pin_title": "Avedon (2026) | Biographical Drama | In Theatres Nov 6",
        "desc": "Avedon (2026) English Biographical Drama. Releasing Nov 6, 2026. Track official streaming dates on OTT Tracker.",
        "link": "https://otttracker.in/movies/48279",
        "image": os.path.abspath(r"media\instagram\48279_avedon_instagram.jpg")
    },
    {
        "id": 48277,
        "title": "Ray Gunn",
        "pin_title": "Ray Gunn (2026) | Sci-Fi Action | In Theatres Dec 2",
        "desc": "Ray Gunn (2026) English Sci-Fi Action. Releasing Dec 2, 2026. Track verified streaming updates on OTT Tracker.",
        "link": "https://otttracker.in/movies/48277",
        "image": os.path.abspath(r"media\instagram\48277_ray_gunn_instagram.jpg")
    },
    {
        "id": 48278,
        "title": "Therapy Done Right",
        "pin_title": "Therapy Done Right (2026) | Upcoming Comedy Drama",
        "desc": "Therapy Done Right (2026) English Comedy Drama. Track official digital release dates on OTT Tracker.",
        "link": "https://otttracker.in/movies/48278",
        "image": os.path.abspath(r"media\instagram\48278_therapy_done_right_instagram.jpg")
    },
    # 3. Fresh Streaming Availability
    {
        "id": 16079,
        "title": "The Ballad of Wallis Island",
        "pin_title": "The Ballad of Wallis Island (2026) | Streaming on Netflix",
        "desc": "The Ballad of Wallis Island (2026) English Comedy Drama. Streaming on Netflix. Track streaming details on OTT Tracker.",
        "link": "https://otttracker.in/movies/16079",
        "image": os.path.abspath(r"media\instagram\16079_the_ballad_of_wallis_island_instagram.jpg")
    },
    {
        "id": 15836,
        "title": "The Friend",
        "pin_title": "The Friend (2026) | Streaming on Netflix",
        "desc": "The Friend (2026) English Drama film starring Naomi Watts. Streaming on Netflix. Track verified updates on OTT Tracker.",
        "link": "https://otttracker.in/movies/15836",
        "image": os.path.abspath(r"media\instagram\15836_the_friend_instagram.jpg")
    },
    {
        "id": 15597,
        "title": "The Woman in the Yard",
        "pin_title": "The Woman in the Yard (2026) | Streaming on Netflix",
        "desc": "The Woman in the Yard (2026) English Mystery Thriller. Streaming on Netflix. Track updates on OTT Tracker.",
        "link": "https://otttracker.in/movies/15597",
        "image": os.path.abspath(r"media\instagram\15597_the_woman_in_the_yard_instagram.jpg")
    },
    {
        "id": 15498,
        "title": "Clown in a Cornfield",
        "pin_title": "Clown in a Cornfield (2026) | Slasher Horror",
        "desc": "Clown in a Cornfield (2026) Slasher Horror film. Streaming on Sony Pictures Channel. Track updates on OTT Tracker.",
        "link": "https://otttracker.in/movies/15498",
        "image": os.path.abspath(r"media\instagram\15498_clown_in_a_cornfield_instagram.jpg")
    },
    {
        "id": 14801,
        "title": "Mononoke the Movie: Chapter III",
        "pin_title": "Mononoke the Movie: Chapter III | Streaming on Netflix",
        "desc": "Mononoke the Movie: Chapter III (2026) Japanese Anime Fantasy. Streaming on Netflix. Track updates on OTT Tracker.",
        "link": "https://otttracker.in/movies/14801",
        "image": os.path.abspath(r"media\instagram\14801_mononoke_the_movie__chapter_iii___the_curse_of_the_serpent_instagram.jpg")
    },
    {
        "id": 14566,
        "title": "Swords of Legends: Soul and Blade",
        "pin_title": "Swords of Legends: Soul and Blade | Streaming on WeTV",
        "desc": "Swords of Legends (2026) Chinese Fantasy Action. Streaming on WeTV. Track updates on OTT Tracker.",
        "link": "https://otttracker.in/movies/14566",
        "image": os.path.abspath(r"media\instagram\14566_swords_of_legends__soul_and_blade_instagram.jpg")
    },
    {
        "id": 14532,
        "title": "That Time I Got Reincarnated as a Slime",
        "pin_title": "That Time I Got Reincarnated as a Slime | Netflix",
        "desc": "That Time I Got Reincarnated as a Slime (2026) Anime Adventure. Streaming on Netflix. Track updates on OTT Tracker.",
        "link": "https://otttracker.in/movies/14532",
        "image": os.path.abspath(r"media\instagram\14532_that_time_i_got_reincarnated_as_a_slime_the_movie__tears_of_the_azure_sea_instagram.jpg")
    },
    {
        "id": 14521,
        "title": "Assassination Classroom: Our Time",
        "pin_title": "Assassination Classroom the Movie: Our Time | Netflix",
        "desc": "Assassination Classroom the Movie (2026) Anime Comedy Action. Streaming on Netflix. Track updates on OTT Tracker.",
        "link": "https://otttracker.in/movies/14521",
        "image": os.path.abspath(r"media\instagram\14521_assassination_classroom_the_movie__our_time_instagram.jpg")
    },
    {
        "id": 47722,
        "title": "Minnie’s Midnight Massacre",
        "pin_title": "Minnie’s Midnight Massacre (2026) | Streaming on Plex",
        "desc": "Minnie’s Midnight Massacre (2026) Horror Mystery. Streaming on Plex. Track updates on OTT Tracker.",
        "link": "https://otttracker.in/movies/47722",
        "image": os.path.abspath(r"media\instagram\47722_minnie_s_midnight_massacre_instagram.jpg")
    },
    {
        "id": 16785,
        "title": "The Death of Snow White",
        "pin_title": "The Death of Snow White (2026) | Streaming on Bloodstream",
        "desc": "The Death of Snow White (2026) Korean Crime Mystery. Streaming on Bloodstream. Track updates on OTT Tracker.",
        "link": "https://otttracker.in/movies/16785",
        "image": os.path.abspath(r"media\instagram\16785_the_death_of_snow_white_instagram.jpg")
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

print(f"Starting Pinterest publishing for {len(CANDIDATES)} candidates.")

with sync_playwright() as p:
    context = p.chromium.launch_persistent_context(
        user_data_dir=profile_dir,
        headless=True,
        executable_path=chrome_exe,
        args=["--no-sandbox", "--start-maximized"]
    )
    page = context.pages[0] if context.pages else context.new_page()

    for idx, item in enumerate(CANDIDATES, 1):
        mid = str(item["id"])
        title = item["title"]

        if mid in results and results[mid].get("status") == "PUBLISHED":
            print(f"[{idx}/{len(CANDIDATES)}] {title} (ID {mid}) already PUBLISHED: {results[mid].get('pin_url')}")
            continue

        image_path = item["image"]
        if not os.path.exists(image_path):
            print(f"[{idx}/{len(CANDIDATES)}] ERROR: Image not found for {title}: {image_path}")
            results[mid] = {"title": title, "status": "FAILED", "error": "Image file not found"}
            continue

        pin_title = item["pin_title"][:95]
        pin_desc = item["desc"]
        pin_link = item["link"]

        print(f"\n[{idx}/{len(CANDIDATES)}] Publishing {title} (ID {mid})...")
        print(f"  Image: {os.path.basename(image_path)}")

        try:
            page.goto("https://www.pinterest.com/pin-builder/", timeout=60000, wait_until="domcontentloaded")
            time.sleep(4)

            # Verify session
            if "login" in page.url.lower():
                raise RuntimeError("Pinterest session expired or requires login!")

            # 1. Upload media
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
            if target_board not in board_btn.inner_text():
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

            # 6. Click Publish / Save
            save_btn = page.locator('[data-test-id="board-dropdown-save-button"], button:has-text("Publish")').first
            save_btn.click()
            time.sleep(7)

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
            print(f"  -> SUCCESS! Status: {results[mid]['status']} | Pin: {pin_url}")

        except Exception as e:
            print(f"  -> ERROR publishing {title}: {e}")
            results[mid] = {
                "title": title,
                "status": "FAILED",
                "error": str(e)
            }

        with open(results_file, "w", encoding="utf-8") as f:
            json.dump(results, f, indent=2)

        time.sleep(4)

    context.close()

print("\n" + "="*70)
print("PINTEREST BATCH PUBLISHING SUMMARY")
print("="*70)
for mid, info in results.items():
    res_str = info.get("pin_url") or info.get("error") or info.get("status")
    print(f"  [{mid}] {info.get('title')}: {info.get('status')} -> {res_str}")
print("="*70)
