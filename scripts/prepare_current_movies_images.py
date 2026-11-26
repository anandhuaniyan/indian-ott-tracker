import os
import sys
import io
import re
import json
import urllib.request
import psycopg2
from datetime import datetime, timezone, date
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, ".")
sys.stdout.reconfigure(encoding='utf-8')
from app.services.languages import language_name

ARTIFACT_DIR = r"C:\Users\anadh\.gemini\antigravity-ide\brain\929434d9-d78c-4278-b588-395f48021b83"
MEDIA_IG_DIR = "media/instagram"
MEDIA_PIN_DIR = "media/pinterest"
TMDB_POSTER_DIR = "media/posters/tmdb"

for d in [MEDIA_IG_DIR, MEDIA_PIN_DIR, TMDB_POSTER_DIR]:
    os.makedirs(d, exist_ok=True)

def _get_fonts(target_w: int):
    win_reg = r"C:\Windows\Fonts\segoeui.ttf"
    win_bold = r"C:\Windows\Fonts\segoeuib.ttf"
    badge_size = 25 if target_w == 1000 else 27
    footer_size = 23 if target_w == 1000 else 25
    return ImageFont.truetype(win_reg, badge_size), ImageFont.truetype(win_bold, footer_size)

def render_templated_clean(im_path, out_path, target_w, target_h, website_text='otttracker.in'):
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

def download_poster(ppath, mid):
    local_path = os.path.join(TMDB_POSTER_DIR, f"movie-{mid}.jpg")
    if os.path.exists(local_path) and os.path.getsize(local_path) > 1000:
        return local_path
        
    clean_p = ppath.lstrip('/')
    if os.path.exists(clean_p) and os.path.getsize(clean_p) > 1000:
        return clean_p
        
    if ppath.startswith('/media/'):
        return None
        
    tmdb_url = f"https://image.tmdb.org/t/p/w780/{ppath.lstrip('/')}"
    try:
        req = urllib.request.Request(tmdb_url, headers={'User-Agent': 'Mozilla/5.0'})
        with urllib.request.urlopen(req, timeout=15) as res, open(local_path, 'wb') as f:
            f.write(res.read())
        return local_path
    except Exception as e:
        print(f"Failed to download poster for {mid} from {tmdb_url}: {e}")
        return None

def main():
    conn = psycopg2.connect('postgresql://ott_user:JCOMWIlEtbgOQwenO0NZryA2GTOhC73cwhSTuZWZNkGizspwRj1LL9WCReglyRlD@localhost:5433/ott_tracker')
    cur = conn.cursor()

    # Query movies added today (2026-10-22) with authentic posters
    cur.execute('''
        SELECT m.id, m.title, m.original_language, m.release_date, m.theatrical_release_date,
               m.status, m.release_status_code, m.poster_path, m.overview,
               string_agg(DISTINCT g.name, ', ') as genres
        FROM movies m
        LEFT JOIN movie_genres mg ON m.id = mg.movie_id
        LEFT JOIN genres g ON mg.genre_id = g.id
        WHERE m.created_at >= '2026-10-21 00:00:00+00'
          AND m.poster_path IS NOT NULL AND m.poster_path != ''
        GROUP BY m.id, m.title, m.original_language, m.release_date, m.theatrical_release_date,
                 m.status, m.release_status_code, m.poster_path, m.overview
        ORDER BY m.original_language, m.id DESC;
    ''')
    rows = cur.fetchall()
    print(f"Found {len(rows)} movies in current cycle with authentic posters.")

    processed = []
    today = date(2026, 10, 22)

    for idx, r in enumerate(rows, 1):
        mid, title, raw_lang, rdate, trdate, status, scode, ppath, overview, genres = r
        lang_full = language_name(raw_lang) if raw_lang else "Cinema"
        genres_str = ", ".join(genres.split(", ")[:2]) if genres else "Cinema"

        t_date = trdate or rdate
        year = str(t_date.year) if t_date else "2026"
        status_text = None
        if t_date:
            if t_date >= today:
                status_text = f"In Theatres {t_date.strftime('%b %d')}"
            else:
                status_text = "Verified Streaming"

        local_poster = download_poster(ppath, mid)
        if not local_poster:
            print(f"[{idx}/{len(rows)}] Skipping {title} ({mid}) - poster unavailable")
            continue

        slug = "".join(c if c.isalnum() else "_" for c in title.lower()).strip("_")[:30]
        ig_path = f"{MEDIA_IG_DIR}/{mid}_{slug}_instagram.jpg"
        pin_path = f"{MEDIA_PIN_DIR}/{mid}_{slug}_pinterest.jpg"

        # Determine badge position heuristics
        # If title is in known bottom list or special case, badge_pos='top'
        badge_pos = 'top' if mid in (50639,) else 'bottom'
        try:
            render_templated_clean(local_poster, ig_path, 1080, 1350, website_text='otttracker.in')
            render_templated_clean(local_poster, pin_path, 1000, 1500, website_text='otttracker.in')
            print(f"[{idx}/{len(rows)}] Rendered {title} ({lang_full}) -> IG: {ig_path}, Pin: {pin_path}")
            processed.append({
                "id": mid,
                "title": title,
                "language": lang_full,
                "year": year,
                "genres": genres_str,
                "status_text": status_text,
                "ig_path": ig_path,
                "pin_path": pin_path
            })
        except Exception as e:
            print(f"[{idx}/{len(rows)}] Error rendering {title} ({mid}): {e}")

    cur.close()
    conn.close()

    print(f"\nSuccessfully generated {len(processed)} pairs of Instagram & Pinterest creatives!")
    manifest_out = "social_automation/templated_creatives/today_processed_manifest.json"
    os.makedirs(os.path.dirname(manifest_out), exist_ok=True)
    with open(manifest_out, "w", encoding="utf-8") as f:
        json.dump(processed, f, indent=2)
    print(f"Manifest written to: {manifest_out}")

if __name__ == "__main__":
    main()
