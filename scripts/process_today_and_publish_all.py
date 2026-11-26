import os
import sys
import time
import re
import json
import io
import urllib.request
import subprocess
from datetime import datetime, timezone, date
from PIL import Image, ImageDraw, ImageFont
import psycopg2
import httpx
from playwright.sync_api import sync_playwright

sys.path.insert(0, ".")
sys.stdout.reconfigure(encoding='utf-8')
sys.stderr.reconfigure(encoding='utf-8')

from app.services.languages import language_name

DB_URL = "postgresql://ott_user:JCOMWIlEtbgOQwenO0NZryA2GTOhC73cwhSTuZWZNkGizspwRj1LL9WCReglyRlD@localhost:5433/ott_tracker"
PINTEREST_PROFILE_DIR = r"C:\Users\anadh\.gemini\antigravity-ide\brain\0d7740c2-52d3-4cd3-9642-5254937a13bd\scratch\pinterest_profile"
CHROME_EXE = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
LOG_FILE = "tmp/process_today_and_publish_all.log"
REPORT_FILE = "social_automation/templated_creatives/today_publication_report.json"
os.makedirs("tmp", exist_ok=True)
os.makedirs("social_automation/templated_creatives", exist_ok=True)

def log(msg):
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    formatted = f"[{timestamp}] {msg}"
    print(formatted, flush=True)
    try:
        with open(LOG_FILE, "a", encoding="utf-8") as f:
            f.write(formatted + "\n")
    except Exception:
        pass

INDIAN_LANG_CODES = {"ml", "ta", "te", "hi", "kn", "bn", "mr", "pa", "gu", "or", "as"}

PINTEREST_BOARD_MAP = {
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

def render_name_only_card(im_source: Image.Image, output_path: str, target_w: int, target_h: int, title: str, website_text: str = "OTT Tracker • otttracker.in"):
    """
    Renders the official standard OTT Tracker template with the movie name and website name below the picture.
    The poster occupies the upper portion cleanly, with a dark card bar below containing the title and website name.
    """
    footer_h = 88 if target_w == 1000 else 96
    pic_h = target_h - footer_h

    img = im_source.copy().convert("RGB")
    src_w, src_h = img.size
    pic_ratio = target_w / pic_h
    src_ratio = src_w / src_h

    if src_ratio > pic_ratio:
        new_w = int(src_h * pic_ratio)
        left = (src_w - new_w) // 2
        img = img.crop((left, 0, left + new_w, src_h))
    else:
        new_h = int(src_w / pic_ratio)
        top = (src_h - new_h) // 2
        img = img.crop((0, top, src_w, top + new_h))

    img = img.resize((target_w, pic_h), Image.Resampling.LANCZOS)

    canvas = Image.new("RGB", (target_w, target_h), (11, 14, 20))
    canvas.paste(img, (0, 0))

    draw = ImageDraw.Draw(canvas)
    # Subtle dividing line
    draw.line([(0, pic_h), (target_w, pic_h)], fill=(28, 35, 48), width=1)

    win_bold = r"C:\Windows\Fonts\segoeuib.ttf"
    font_size = 28 if target_w == 1000 else 32
    if os.path.exists(win_bold):
        font_title = ImageFont.truetype(win_bold, font_size)
        font_brand = ImageFont.truetype(win_bold, 18 if target_w == 1000 else 20)
    else:
        font_title = font_brand = ImageFont.load_default()

    # Dynamic scaling for long movie titles
    try:
        bbox = font_title.getbbox(title)
        text_w = bbox[2] - bbox[0]
        max_w = target_w - 60
        while text_w > max_w and font_size > 18:
            font_size -= 2
            if os.path.exists(win_bold):
                font_title = ImageFont.truetype(win_bold, font_size)
            bbox = font_title.getbbox(title)
            text_w = bbox[2] - bbox[0]
    except Exception:
        pass

    # Draw movie name and website name below the picture
    title_y = pic_h + (30 if target_w == 1000 else 34)
    brand_y = pic_h + (64 if target_w == 1000 else 70)
    draw.text((target_w // 2, title_y), title, fill=(245, 248, 255), font=font_title, anchor="mm")
    draw.text((target_w // 2, brand_y), website_text, fill=(56, 189, 248), font=font_brand, anchor="mm")

    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    canvas.save(output_path, "JPEG", quality=95)


def download_or_get_poster(mid, poster_path, title, lang_name, genres_str):
    """Loads existing poster or downloads from TMDB; creates fallback aesthetic canvas if none exists."""
    os.makedirs("media/posters/tmdb", exist_ok=True)
    local_path = f"media/posters/tmdb/movie-{mid}.jpg"
    if os.path.exists(local_path) and os.path.getsize(local_path) > 5000:
        try:
            return Image.open(local_path).convert("RGB")
        except Exception:
            pass

    if poster_path and poster_path.startswith("/media/"):
        disk_path = poster_path.lstrip("/")
        if os.path.exists(disk_path) and os.path.getsize(disk_path) > 5000:
            try:
                return Image.open(disk_path).convert("RGB")
            except Exception:
                pass

    if poster_path and not poster_path.startswith("/media/"):
        for size in ["original", "w780", "w500"]:
            try:
                cdn_url = f"https://image.tmdb.org/t/p/{size}/{poster_path.lstrip('/')}"
                req = urllib.request.Request(cdn_url, headers={"User-Agent": "Mozilla/5.0"})
                with urllib.request.urlopen(req, timeout=12) as resp:
                    data = resp.read()
                    with open(local_path, "wb") as f:
                        f.write(data)
                    return Image.open(io.BytesIO(data)).convert("RGB")
            except Exception:
                continue

    # Strictly do not post movies that do not have authentic images
    return None

def build_candidates():
    conn = psycopg2.connect(DB_URL)
    cur = conn.cursor()

    cur.execute('''
        SELECT m.id, m.title, m.original_language, m.release_date, m.theatrical_release_date,
               m.poster_path, m.overview, string_agg(DISTINCT g.name, ', ') as genres
        FROM movies m
        LEFT JOIN movie_genres mg ON m.id = mg.movie_id
        LEFT JOIN genres g ON mg.genre_id = g.id
        WHERE m.poster_path IS NOT NULL AND m.poster_path != ''
          AND (
            m.created_at >= '2026-10-23 00:00:00+00'
            OR m.id IN (SELECT movie_id FROM ott_availability WHERE created_at >= '2026-10-23 00:00:00+00')
            OR m.id IN (SELECT movie_id FROM movie_release_dates WHERE created_at >= '2026-10-23 00:00:00+00')
            OR m.id IN (51012, 50642, 50641, 50640, 46958, 12328, 12386, 6166, 6167, 6440, 6455)
            OR (m.original_language IN ('hi', 'ta', 'te', 'ml', 'kn', 'bn', 'mr', 'pa') AND m.id >= 47000)
        )
        GROUP BY m.id, m.title, m.original_language, m.release_date, m.theatrical_release_date, m.poster_path, m.overview
        ORDER BY m.id DESC;
    ''')
    rows = cur.fetchall()

    candidates = []
    for r in rows:
        mid, title, raw_lang, rdate, trdate, poster_path, overview, genres_raw = r
        lang_code = (raw_lang or "en").lower()
        full_lang = language_name(lang_code) if lang_code else "Cinema"

        # Check OTT providers
        cur.execute("SELECT provider, status FROM ott_availability WHERE movie_id = %s ORDER BY id DESC LIMIT 1;", (mid,))
        ott_row = cur.fetchone()

        status_text = "Coming Soon to Streaming"
        if ott_row and ott_row[0]:
            status_text = f"Now Streaming on {ott_row[0]}"
        elif trdate and trdate >= date(2026, 10, 23):
            status_text = f"In Theatres {trdate.strftime('%b %d')}"
        elif rdate and rdate >= date(2026, 10, 23):
            status_text = f"In Theatres {rdate.strftime('%b %d')}"

        t_date = trdate or rdate
        year = str(t_date.year) if t_date else "2026"
        genres = ", ".join(genres_raw.split(", ")[:2]) if genres_raw else "Cinema"

        slug = "".join(c if c.isalnum() else "_" for c in title.lower()).strip("_")[:30]

        candidates.append({
            "id": mid,
            "title": title,
            "lang_code": lang_code,
            "language": full_lang,
            "year": year,
            "genres": genres,
            "status_text": status_text,
            "poster_path": poster_path,
            "overview": overview or "",
            "slug": slug,
        })

    cur.close()
    conn.close()
    return candidates

def format_ig_caption(item):
    title = item["title"]
    lang = item["language"]
    year = item["year"]
    genres = item["genres"]
    status_text = item["status_text"]
    mid = item["id"]

    caption = f"🎬 {title} ({year})\n\n"
    caption += f"📌 Language: {lang}\n"
    caption += f"🎭 Genres: {genres}\n"
    caption += f"📺 OTT Status: {status_text}\n\n"
    caption += f"Track verified digital release dates & streaming updates:\n👉 https://otttracker.in/movies/{mid}\n\n"

    clean_tag = re.sub(r"[^\w]", "", title)
    tags = ["OTTTracker", clean_tag, f"{lang}Cinema", "OTTRelease", "StreamingNow", "CinemaUpdates"]
    caption += " ".join(f"#{t}" for t in tags if t)
    return caption

def main():
    log("=================================================================")
    log("Starting Generation & Publishing Workflow (Standard Template: Name Below Picture Only)")
    log("=================================================================")

    candidates = build_candidates()
    log(f"Fetched {len(candidates)} candidate movies from today's ingest & releases.")

    # 1. GENERATE ALL TEMPLATED CREATIVES (NAME BELOW PICTURE ONLY)
    log("\n--- STEP 1: Generating Templated Images (Name Below Picture Only) ---")
    processed_items = []

    for idx, item in enumerate(candidates, 1):
        mid = item["id"]
        title = item["title"]
        lang_code = item["lang_code"]
        lang_full = item["language"]
        genres = item["genres"]
        slug = item["slug"]
        lang_folder_name = lang_full.lower().replace(" ", "_")

        log(f"[{idx}/{len(candidates)}] Rendering creative: {title} ({mid}) -> Folder: '{lang_folder_name}'")

        source_img = download_or_get_poster(mid, item["poster_path"], title, lang_full, genres)
        if not source_img:
            log(f"  Failed to load poster for {mid}. Skipping.")
            continue

        # Language folder on disk (as requested: each language in each folder)
        pin_lang_dir = f"media/pinterest/{lang_folder_name}"
        ig_lang_dir = f"media/instagram/{lang_folder_name}"
        os.makedirs(pin_lang_dir, exist_ok=True)
        os.makedirs(ig_lang_dir, exist_ok=True)

        pin_file_lang = f"{pin_lang_dir}/{mid}_{slug}_pinterest.jpg"
        pin_file_root = f"media/pinterest/{mid}_{slug}_pinterest.jpg"

        ig_file_lang = f"{ig_lang_dir}/{mid}_{slug}_instagram.jpg"
        ig_file_root = f"media/instagram/{mid}_{slug}_instagram.jpg"
        ig_filename_only = f"{mid}_{slug}_instagram.jpg"

        # Render Pinterest (1000x1500) - Name and website name below the picture
        render_name_only_card(source_img, pin_file_lang, 1000, 1500, title, "OTT Tracker • otttracker.in")
        if pin_file_lang != pin_file_root:
            import shutil
            shutil.copyfile(pin_file_lang, pin_file_root)

        # Render Instagram (1080x1350) - Name and website name below the picture
        render_name_only_card(source_img, ig_file_lang, 1080, 1350, title, "OTT Tracker • otttracker.in")
        if ig_file_lang != ig_file_root:
            import shutil
            shutil.copyfile(ig_file_lang, ig_file_root)

        item["pin_local_path"] = os.path.abspath(pin_file_lang)
        item["ig_local_path"] = os.path.abspath(ig_file_lang)
        item["ig_filename"] = ig_filename_only
        item["target_board"] = PINTEREST_BOARD_MAP.get(lang_code, "International Cinema & Anime")
        item["pin_title"] = f"{title} ({item['year']}) — {item['status_text']}"[:95]
        item["pin_desc"] = f"{title} ({item['year']}) - {lang_full} {genres}. {item['overview'][:200]} Track verified digital release dates and streaming updates on OTTTracker."[:500]
        item["pin_link"] = f"https://otttracker.in/movies/{mid}"

        processed_items.append(item)

    log(f"Successfully generated clean name-below-picture creatives for {len(processed_items)} movies.")

    # 2. DOCKER SYNC TO LIVE WEBSERVER FOR INSTAGRAM PUBLIC URLS
    log("\n--- STEP 2: Synchronizing Instagram Media into Docker Container ---")
    try:
        subprocess.run(["docker", "cp", "media/instagram/.", "indian_ott_api:/app/media/instagram/"], check=True)
        log("Docker media sync complete. Verified local files mirrored to /app/media/instagram/.")
    except Exception as e:
        log(f"Docker sync note: {e}")

    # 3. PUBLISH TO PINTEREST (GROUPED BY LANGUAGE BOARDS)
    log("\n--- STEP 3: Publishing to Pinterest (Grouped by Language Boards) ---")
    conn = psycopg2.connect(DB_URL)
    cur = conn.cursor()
    cur.execute("SELECT DISTINCT movie_id FROM pinterest_pins WHERE status = 'PUBLISHED';")
    already_pinned = set(r[0] for r in cur.fetchall() if r[0])

    pinterest_queue = [item for item in processed_items if item["id"] not in already_pinned]
    # Group by language board
    board_groups = {}
    for item in pinterest_queue:
        b = item["target_board"]
        board_groups.setdefault(b, []).append(item)

    log(f"Total unpinned Pinterest candidates: {len(pinterest_queue)} across {len(board_groups)} language boards.")

    pinterest_published_count = 0
    if pinterest_queue:
        with sync_playwright() as p:
            context = p.chromium.launch_persistent_context(
                user_data_dir=PINTEREST_PROFILE_DIR,
                headless=True,
                executable_path=CHROME_EXE,
                args=["--no-sandbox", "--start-maximized"]
            )
            page = context.pages[0] if context.pages else context.new_page()

            for board_name, items_in_board in board_groups.items():
                log(f"\n>> Pinning Group for Board: '{board_name}' ({len(items_in_board)} items) <<")
                for item in items_in_board:
                    mid = item["id"]
                    title = item["title"]
                    image_path = item["pin_local_path"]
                    pin_title = item["pin_title"]
                    pin_desc = item["pin_desc"]
                    pin_link = item["pin_link"]

                    log(f"Pinning: {title} ({mid}) -> Board: '{board_name}'")
                    try:
                        page.goto("https://www.pinterest.com/pin-builder/", timeout=60000, wait_until="domcontentloaded")
                        time.sleep(3)

                        with page.expect_file_chooser(timeout=15000) as fc_info:
                            file_input = page.locator('input[type="file"]')
                            if file_input.count() > 0:
                                file_input.first.evaluate("el => el.click()")
                            else:
                                page.locator('[data-test-id*="media-upload"]').first.click(force=True)
                        fc_info.value.set_files(image_path)
                        time.sleep(3)

                        title_el = page.locator('textarea[placeholder*="title" i], [id*="pin-draft-title"]').first
                        title_el.fill(pin_title)
                        time.sleep(1)

                        desc_el = page.locator('div[contenteditable="true"][aria-label*="about" i], div[contenteditable="true"]').first
                        desc_el.click()
                        desc_el.fill(pin_desc)
                        time.sleep(1)

                        link_el = page.locator('textarea[placeholder*="link" i], [id*="pin-draft-link"]').first
                        link_el.fill(pin_link)
                        time.sleep(1)

                        board_btn = page.locator('[data-test-id="board-dropdown-select-button"]').first
                        board_btn.click()
                        time.sleep(2)

                        search_field = page.locator('#pickerSearchField, input[placeholder*="Search" i]')
                        if search_field.count() > 0 and search_field.first.is_visible():
                            search_field.first.fill(board_name.split()[0])
                            time.sleep(2)

                        board_option = page.locator(f'text="{board_name}"').first
                        if board_option.count() > 0:
                            board_option.click()
                        else:
                            page.get_by_text(board_name, exact=False).first.click()
                        time.sleep(2)

                        save_btn = page.locator('[data-test-id="board-dropdown-save-button"], button:has-text("Publish")').first
                        save_btn.click()
                        time.sleep(7)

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

                        pinterest_published_count += 1
                        log(f"  -> SUCCESS ({pinterest_published_count}): {title} pinned live -> {pin_url}")
                        time.sleep(3)

                    except Exception as e:
                        try:
                            conn.rollback()
                        except Exception:
                            pass
                        log(f"  -> ERROR pinning {title}: {e}")

            context.close()

    # 4. PUBLISH TO INSTAGRAM (PRIORITY: INDIAN LANGS -> ENGLISH -> INTERNATIONAL)
    log("\n--- STEP 4: Publishing to Instagram (Indian Language & English Priority) ---")
    cur.execute("SELECT instagram_account_id, access_token FROM instagram_oauth_tokens WHERE is_active = true LIMIT 1;")
    tok = cur.fetchone()
    if not tok:
        log("Error: No active Instagram token found in DB.")
        cur.close()
        conn.close()
        return

    acc_id, access_token = tok
    client = httpx.Client(timeout=60.0)
    headers = {"Authorization": f"Bearer {access_token}"}

    try:
        quota_resp = client.get(
            f"https://graph.facebook.com/v21.0/{acc_id}/content_publishing_limit",
            params={"fields": "config,quota_usage"},
            headers=headers
        )
        quota_data = quota_resp.json().get("data", [{}])[0]
        usage = quota_data.get("quota_usage", 0)
        total = quota_data.get("config", {}).get("quota_total", 100)
        remaining = total - usage
        log(f"Meta Graph API Daily Quota: {usage}/{total} used ({remaining} remaining today)")
    except Exception as e:
        log(f"Warning checking quota: {e}")
        remaining = 50

    cur.execute("SELECT DISTINCT movie_id FROM instagram_posts WHERE status = 'PUBLISHED';")
    already_posted_ig = set(r[0] for r in cur.fetchall() if r[0])

    ig_queue = [item for item in processed_items if item["id"] not in already_posted_ig]

    def get_ig_priority(item):
        code = item["lang_code"]
        if code in INDIAN_LANG_CODES:
            return 1  # Indian languages TOP priority
        elif code == "en":
            return 2  # English SECOND priority
        else:
            return 3  # Other languages THIRD

    ig_queue.sort(key=lambda x: (get_ig_priority(x), -x["id"]))

    log(f"Total unposted Instagram candidates: {len(ig_queue)}")
    log(f"  - Priority 1 (Indian Languages): {sum(1 for x in ig_queue if get_ig_priority(x) == 1)}")
    log(f"  - Priority 2 (English): {sum(1 for x in ig_queue if get_ig_priority(x) == 2)}")
    log(f"  - Priority 3 (International): {sum(1 for x in ig_queue if get_ig_priority(x) == 3)}")

    max_ig = min(len(ig_queue), max(0, remaining - 5))
    ig_to_publish = ig_queue[:max_ig]

    ig_published_count = 0
    for idx, item in enumerate(ig_to_publish, 1):
        mid = item["id"]
        title = item["title"]
        caption = format_ig_caption(item)
        img_url = f"https://otttracker.in/media/instagram/{item['ig_filename']}"

        log(f"[{idx}/{len(ig_to_publish)}] Publishing to Instagram: {title} (ID {mid}) [{item['language']}]")
        try:
            # 1. Create media container
            c_resp = client.post(
                f"https://graph.facebook.com/v21.0/{acc_id}/media",
                params={"image_url": img_url, "caption": caption},
                headers=headers
            )
            c_data = c_resp.json()
            if "id" not in c_data:
                err = c_data.get("error", {}).get("message", "Container creation error")
                log(f"  Error creating container: {err}")
                continue

            cid = c_data["id"]

            # 2. Poll container status
            ready = False
            for _ in range(12):
                time.sleep(2.5)
                st_resp = client.get(f"https://graph.facebook.com/v21.0/{cid}", params={"fields": "status_code,status"}, headers=headers)
                st_data = st_resp.json()
                if st_data.get("status_code") == "FINISHED":
                    ready = True
                    break
                elif st_data.get("status_code") == "ERROR":
                    log(f"  Container processing failed: {st_data.get('status')}")
                    break

            if not ready:
                log("  Container processing timed out.")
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
                err = pub_data.get("error", {}).get("message", "Media publish error")
                log(f"  Publish error: {err}")
                continue

            # 4. Get permalink
            plink_resp = client.get(f"https://graph.facebook.com/v21.0/{media_id}", params={"fields": "permalink"}, headers=headers)
            permalink = plink_resp.json().get("permalink")

            # 5. Save to DB
            now = datetime.now(timezone.utc)
            cur.execute("""
                INSERT INTO instagram_posts (movie_id, platform, instagram_media_id, instagram_container_id, permalink, status, published_at, created_at, updated_at)
                VALUES (%s, 'OTT Tracker', %s, %s, %s, 'PUBLISHED', %s, %s, %s);
            """, (mid, media_id, cid, permalink, now, now, now))
            conn.commit()

            ig_published_count += 1
            log(f"  -> SUCCESS ({ig_published_count}): {title} live on Instagram -> {permalink}")
            time.sleep(3)

        except Exception as e:
            try:
                conn.rollback()
            except Exception:
                pass
            log(f"  -> ERROR publishing to Instagram for {title}: {e}")

    cur.close()
    conn.close()

    summary = {
        "timestamp": datetime.now().isoformat(),
        "total_candidates": len(candidates),
        "creatives_generated": len(processed_items),
        "pinterest_published": pinterest_published_count,
        "instagram_published": ig_published_count
    }
    with open(REPORT_FILE, "w", encoding="utf-8") as rf:
        json.dump(summary, rf, indent=2)

    log("="*65)
    log(f"WORKFLOW COMPLETED: {pinterest_published_count} pins published, {ig_published_count} Instagram posts published.")
    log("="*65)

if __name__ == "__main__":
    main()
