import os
import sys
import time
import argparse
import urllib.request
import psycopg2
from datetime import datetime, timezone, date, timedelta
from PIL import Image, ImageDraw, ImageFont
from playwright.sync_api import sync_playwright

sys.path.insert(0, ".")
sys.stdout.reconfigure(encoding='utf-8')
from app.services.languages import language_name

profile_dir = r"C:\Users\anadh\.gemini\antigravity-ide\brain\0d7740c2-52d3-4cd3-9642-5254937a13bd\scratch\pinterest_profile"
chrome_exe = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
LOG_FILE = "tmp/autonomous_pinterest_daemon.log"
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

def _get_fonts(target_w: int):
    win_reg = r"C:\Windows\Fonts\segoeui.ttf"
    win_bold = r"C:\Windows\Fonts\segoeuib.ttf"
    badge_size = 25 if target_w == 1000 else 27
    footer_size = 23 if target_w == 1000 else 25
    return ImageFont.truetype(win_reg, badge_size), ImageFont.truetype(win_bold, footer_size)

def render_templated_card(im_path, out_path, target_w, target_h, website_text='otttracker.in'):
    footer_h = 56 if target_w == 1000 else 64
    pic_h = target_h - footer_h

    img = Image.open(im_path).convert('RGB')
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

    canvas = Image.new('RGB', (target_w, target_h), (11, 14, 20))
    canvas.paste(img, (0, 0))

    draw = ImageDraw.Draw(canvas)
    draw.line([(0, pic_h), (target_w, pic_h)], fill=(28, 35, 48), width=1)

    win_bold = r"C:\Windows\Fonts\segoeuib.ttf"
    font = ImageFont.truetype(win_bold, 24 if target_w == 1000 else 26)
    draw.text((target_w // 2, pic_h + footer_h // 2), website_text, fill=(235, 242, 255), font=font, anchor="mm")

    canvas.save(out_path, quality=95)
    return canvas

def download_poster_if_needed(poster_path, mid):
    os.makedirs("media/posters/tmdb", exist_ok=True)
    local_path = f"media/posters/tmdb/movie-{mid}.jpg"
    if os.path.exists(local_path) and os.path.getsize(local_path) > 1000:
        return local_path
        
    clean_p = poster_path.lstrip('/')
    if os.path.exists(clean_p) and os.path.getsize(clean_p) > 1000:
        return clean_p

    if poster_path.startswith('/media/'):
        return None
        
    tmdb_url = f"https://image.tmdb.org/t/p/w780/{poster_path.lstrip('/')}"
    try:
        req = urllib.request.Request(tmdb_url, headers={'User-Agent': 'Mozilla/5.0'})
        with urllib.request.urlopen(req, timeout=15) as res, open(local_path, 'wb') as f:
            f.write(res.read())
        return local_path
    except Exception as e:
        log(f"Failed to download poster for {mid} from {tmdb_url}: {e}")
        return None

def run_single_batch(batch_size=50):
    conn = psycopg2.connect('postgresql://ott_user:JCOMWIlEtbgOQwenO0NZryA2GTOhC73cwhSTuZWZNkGizspwRj1LL9WCReglyRlD@localhost:5433/ott_tracker')
    cur = conn.cursor()

    cur.execute('''
        SELECT m.id, m.title, m.original_language, m.release_date, m.theatrical_release_date,
               m.status, m.release_status_code, m.poster_path, m.overview,
               string_agg(DISTINCT g.name, ', ') as genres
        FROM movies m
        LEFT JOIN movie_genres mg ON m.id = mg.movie_id
        LEFT JOIN genres g ON mg.genre_id = g.id
        WHERE m.created_at >= '2026-10-21 00:00:00+00'
          AND m.poster_path IS NOT NULL AND m.poster_path != ''
          AND m.id NOT IN (SELECT movie_id FROM pinterest_pins WHERE status = 'PUBLISHED')
        GROUP BY m.id, m.title, m.original_language, m.release_date, m.theatrical_release_date,
                 m.status, m.release_status_code, m.poster_path, m.overview
        ORDER BY 
            CASE 
                WHEN m.original_language IN ('ko', 'ja') THEN 1
                WHEN m.original_language IN ('ml', 'ta', 'te', 'hi', 'kn') THEN 2
                WHEN m.original_language = 'en' THEN 3
                WHEN m.original_language = 'zh' THEN 4
                WHEN m.original_language = 'es' THEN 5
                WHEN m.original_language = 'fr' THEN 6
                ELSE 7
            END,
            m.id DESC
        LIMIT %s
    ''', (batch_size,))
    
    rows = cur.fetchall()
    log(f"Fetched {len(rows)} unposted movies for batch (target: {batch_size})")

    if not rows:
        cur.close()
        conn.close()
        return 0, 0

    items_to_pin = []
    os.makedirs("media/pinterest", exist_ok=True)
    today = date(2026, 10, 22)

    for r in rows:
        mid, title, raw_lang, rdate, trdate, status, scode, ppath, overview, genres = r
        lang_full = language_name(raw_lang) if raw_lang else "Cinema"
        target_board = LANGUAGE_BOARD_MAP.get(raw_lang, "International Cinema & Anime")
        genres_str = ", ".join(genres.split(", ")[:2]) if genres else "Cinema"

        t_date = trdate or rdate
        year = str(t_date.year) if t_date else "2026"
        status_text = None
        if t_date:
            if t_date >= today:
                status_text = f"In Theatres {t_date.strftime('%b %d')}"
            else:
                status_text = "Verified Streaming"

        slug = "".join(c if c.isalnum() else "_" for c in title.lower()).strip("_")[:30]
        out_pin_path = f"media/pinterest/{mid}_{slug}_pinterest.jpg"

        local_poster = download_poster_if_needed(ppath, mid)
        if not local_poster:
            continue
        try:
            render_templated_card(local_poster, out_pin_path, 1000, 1500, website_text='otttracker.in')
        except Exception as e:
            log(f"Error rendering {mid} ({title}): {e}")
            continue

        pin_title = f"{title} ({year}) — Official {lang_full} Release"[:100]
        pin_desc = f"{title} ({year}) - {genres_str}. {overview[:200] if overview else ''} Track verified releases & streaming updates on OTTTracker."[:500]
        pin_link = f"https://otttracker.in/movies/{mid}"

        items_to_pin.append({
            "id": mid,
            "title": title,
            "target_board": target_board,
            "search_term": target_board.split()[0],
            "image_path": os.path.abspath(out_pin_path),
            "pin_title": pin_title,
            "pin_desc": pin_desc,
            "pin_link": pin_link
        })

    log(f"Ready to publish {len(items_to_pin)} cards via Playwright...")
    published_count = 0

    with sync_playwright() as p:
        context = p.chromium.launch_persistent_context(
            user_data_dir=profile_dir,
            headless=True,
            executable_path=chrome_exe,
            args=["--no-sandbox", "--start-maximized"]
        )
        page = context.pages[0]

        for idx, item in enumerate(items_to_pin, 1):
            mid = item["id"]
            title = item["title"]
            target_board = item["target_board"]
            search_term = item["search_term"]
            image_path = item["image_path"]
            pin_title = item["pin_title"]
            pin_desc = item["pin_desc"]
            pin_link = item["pin_link"]

            log(f"[{idx}/{len(items_to_pin)}] Pinning: {title} ({mid}) -> '{target_board}'")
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
                    search_field.first.fill(search_term)
                    time.sleep(2)

                board_option = page.locator(f'text="{target_board}"').first
                if board_option.count() > 0:
                    board_option.click()
                else:
                    page.get_by_text(target_board, exact=False).first.click()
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

                try:
                    now = datetime.now(timezone.utc)
                    cur.execute("""
                        INSERT INTO pinterest_pins (movie_id, pin_type, template, pin_title, pin_description, destination_url, image_path, status, published_at, created_at, updated_at)
                        VALUES (%s, 'MOVIE_DISCOVERY', 'official_template', %s, %s, %s, %s, 'PUBLISHED', %s, %s, %s)
                    """, (int(mid), pin_title, pin_desc, pin_link, image_path, now, now, now))
                    conn.commit()
                    published_count += 1
                    log(f" -> SUCCESS ({published_count}): {title} pinned -> {pin_url}")
                except Exception as db_err:
                    conn.rollback()
                    log(f"DB insert error for {mid}: {db_err}")
                time.sleep(3)

            except Exception as e:
                try:
                    conn.rollback()
                except Exception:
                    pass
                log(f"Error publishing {title}: {e}")

        context.close()

    # Query remaining unposted count
    cur.execute('''
        SELECT count(*) FROM movies m 
        WHERE m.created_at >= '2026-10-21 00:00:00+00' 
          AND m.poster_path IS NOT NULL AND m.poster_path != '' 
          AND m.id NOT IN (SELECT movie_id FROM pinterest_pins WHERE status = 'PUBLISHED')
    ''')
    remaining = cur.fetchone()[0]
    cur.close()
    conn.close()

    log(f"Batch completed: {published_count} pins published. Total remaining unposted: {remaining}")
    return published_count, remaining

def daemon_loop(batch_size=50, interval_seconds=7200):
    log("=======================================================")
    log("Starting Autonomous Pinterest Publishing Daemon")
    log(f"Batch Size: {batch_size} | Interval: {interval_seconds}s (2 hours)")
    log("=======================================================")

    batch_num = 1
    while True:
        log(f"\n>>> Starting Scheduled Batch #{batch_num} <<<")
        published, remaining = run_single_batch(batch_size)
        log(f">>> Finished Batch #{batch_num}: {published} published, {remaining} remaining in queue <<<")

        if remaining == 0:
            log("🎉 All movies in the queue have been published! Daemon finished.")
            break

        next_run = datetime.now() + timedelta(seconds=interval_seconds)
        log(f"Sleeping for {interval_seconds // 3600} hours. Next batch will trigger at {next_run.strftime('%Y-%m-%d %H:%M:%S')}")
        
        # Sleep in 15-minute chunks with logging
        sleep_elapsed = 0
        chunk = 900
        while sleep_elapsed < interval_seconds:
            time.sleep(min(chunk, interval_seconds - sleep_elapsed))
            sleep_elapsed += chunk
            mins_left = max(0, (interval_seconds - sleep_elapsed) // 60)
            if mins_left > 0 and mins_left % 30 == 0:
                log(f"Daemon sleeping... {mins_left} minutes until next batch.")

        batch_num += 1

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--batch-size", type=int, default=50)
    parser.add_argument("--interval", type=int, default=7200)
    args = parser.parse_args()
    daemon_loop(args.batch_size, args.interval)
