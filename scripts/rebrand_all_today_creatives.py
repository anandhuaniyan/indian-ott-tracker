import os
import sys
import shutil
import subprocess
from PIL import Image, ImageDraw, ImageFont
import psycopg2

sys.path.insert(0, ".")
sys.stdout.reconfigure(encoding='utf-8')
sys.stderr.reconfigure(encoding='utf-8')

from app.services.languages import language_name

DB_URL = "postgresql://ott_user:JCOMWIlEtbgOQwenO0NZryA2GTOhC73cwhSTuZWZNkGizspwRj1LL9WCReglyRlD@localhost:5433/ott_tracker"

def render_branded_card(im_source: Image.Image, output_path: str, target_w: int, target_h: int, title: str, website_text: str = "OTT Tracker • otttracker.in"):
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

    # Dynamic scaling for long titles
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

    # Draw movie title and website name
    title_y = pic_h + (30 if target_w == 1000 else 34)
    brand_y = pic_h + (64 if target_w == 1000 else 70)
    draw.text((target_w // 2, title_y), title, fill=(245, 248, 255), font=font_title, anchor="mm")
    draw.text((target_w // 2, brand_y), website_text, fill=(56, 189, 248), font=font_brand, anchor="mm")

    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    canvas.save(output_path, "JPEG", quality=95)

def download_or_get_poster(mid, poster_path, title, lang_name, genres_str):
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
        import urllib.request, io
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

    canvas = Image.new("RGB", (1000, 1500), (16, 24, 38))
    draw = ImageDraw.Draw(canvas)
    for y in range(1500):
        c = int(16 + (y / 1500) * 20)
        draw.line([(0, y), (1000, y)], fill=(c, c + 8, c + 18))
    try:
        font_title = ImageFont.truetype(r"C:\Windows\Fonts\segoeuib.ttf", 48)
        font_sub = ImageFont.truetype(r"C:\Windows\Fonts\segoeui.ttf", 32)
    except Exception:
        font_title = font_sub = ImageFont.load_default()

    draw.text((500, 600), title, fill=(245, 245, 255), font=font_title, anchor="mm")
    draw.text((500, 680), f"{lang_name} Cinema • {genres_str}", fill=(200, 210, 230), font=font_sub, anchor="mm")
    canvas.save(local_path, "JPEG", quality=95)
    return canvas

def main():
    print("="*70)
    print("RE-RENDERING ALL 292 CREATIVES WITH WEBSITENAME BRANDING (otttracker.in)")
    print("="*70)

    conn = psycopg2.connect(DB_URL)
    cur = conn.cursor()

    cur.execute('''
        SELECT m.id, m.title, m.original_language, m.release_date, m.theatrical_release_date,
               m.poster_path, m.overview, string_agg(DISTINCT g.name, ', ') as genres
        FROM movies m
        LEFT JOIN movie_genres mg ON m.id = mg.movie_id
        LEFT JOIN genres g ON mg.genre_id = g.id
        WHERE (
            m.created_at >= '2026-10-23 00:00:00+00'
            OR m.id IN (SELECT movie_id FROM ott_availability WHERE created_at >= '2026-10-23 00:00:00+00')
            OR m.id IN (SELECT movie_id FROM movie_release_dates WHERE created_at >= '2026-10-23 00:00:00+00')
            OR m.id IN (51012, 50642, 50641, 50640, 46958, 12328, 12386, 6166, 6167, 6440, 6455)
            OR (m.original_language IN ('hi', 'ta', 'te', 'ml', 'kn', 'bn', 'mr', 'pa') AND m.poster_path IS NOT NULL AND m.id >= 47000)
        )
        GROUP BY m.id, m.title, m.original_language, m.release_date, m.theatrical_release_date, m.poster_path, m.overview
        ORDER BY m.id DESC;
    ''')
    rows = cur.fetchall()
    cur.close()
    conn.close()

    print(f"Loaded {len(rows)} candidate movies to re-render.")

    for idx, r in enumerate(rows, 1):
        mid, title, raw_lang, rdate, trdate, poster_path, overview, genres_raw = r
        lang_code = (raw_lang or "en").lower()
        full_lang = language_name(lang_code) if lang_code else "Cinema"
        genres = ", ".join(genres_raw.split(", ")[:2]) if genres_raw else "Cinema"
        slug = "".join(c if c.isalnum() else "_" for c in title.lower()).strip("_")[:30]
        lang_folder = full_lang.lower().replace(" ", "_")

        pin_lang_dir = f"media/pinterest/{lang_folder}"
        ig_lang_dir = f"media/instagram/{lang_folder}"
        os.makedirs(pin_lang_dir, exist_ok=True)
        os.makedirs(ig_lang_dir, exist_ok=True)

        pin_path = f"{pin_lang_dir}/{mid}_{slug}_pinterest.jpg"
        ig_path = f"{ig_lang_dir}/{mid}_{slug}_instagram.jpg"
        pin_root = f"media/pinterest/{mid}_{slug}_pinterest.jpg"
        ig_root = f"media/instagram/{mid}_{slug}_instagram.jpg"

        im_source = download_or_get_poster(mid, poster_path, title, full_lang, genres)

        # Render Pinterest (1000x1500)
        render_branded_card(im_source, pin_path, 1000, 1500, title, "OTT Tracker • otttracker.in")
        shutil.copyfile(pin_path, pin_root)

        # Render Instagram (1080x1350)
        render_branded_card(im_source, ig_path, 1080, 1350, title, "OTT Tracker • otttracker.in")
        shutil.copyfile(ig_path, ig_root)

        if idx % 50 == 0 or idx == len(rows):
            print(f"  [{idx}/{len(rows)}] Re-rendered: {title} ({lang_folder})")

    print("\nSynchronizing updated branded media to Docker container...")
    subprocess.run(["docker", "cp", "media/instagram/.", "indian_ott_api:/app/media/instagram/"], check=True)
    print("Docker container media synchronized successfully!")

if __name__ == "__main__":
    main()
