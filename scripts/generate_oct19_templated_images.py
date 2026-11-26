import os
import sys
sys.path.insert(0, ".")
sys.stdout.reconfigure(encoding='utf-8')
sys.stderr.reconfigure(encoding='utf-8')
import re
import io
import json
import time
import urllib.request
from datetime import date
from PIL import Image, ImageDraw, ImageFont
import psycopg2
from psycopg2.extras import RealDictCursor
from app.config.settings import settings

DB_URL = "postgresql://ott_user:JCOMWIlEtbgOQwenO0NZryA2GTOhC73cwhSTuZWZNkGizspwRj1LL9WCReglyRlD@localhost:5433/ott_tracker"

OUT_IG_DIR = "social_automation/templated_creatives/instagram"
OUT_PIN_DIR = "social_automation/templated_creatives/pinterest"
MEDIA_IG_DIR = "media/instagram"
MEDIA_PIN_DIR = "media/pinterest"
MANIFEST_FILE = "social_automation/templated_creatives/oct19_creatives_queue.json"

for d in [OUT_IG_DIR, OUT_PIN_DIR, MEDIA_IG_DIR, MEDIA_PIN_DIR]:
    os.makedirs(d, exist_ok=True)

LANGUAGE_NAMES = {
    'hi': 'Hindi', 'ta': 'Tamil', 'te': 'Telugu', 'ml': 'Malayalam',
    'kn': 'Kannada', 'bn': 'Bengali', 'mr': 'Marathi', 'pa': 'Punjabi',
    'gu': 'Gujarati', 'en': 'English', 'ko': 'Korean', 'ja': 'Japanese',
    'es': 'Spanish', 'fr': 'French', 'zh': 'Chinese', 'de': 'German',
    'it': 'Italian', 'ru': 'Russian', 'pt': 'Portuguese'
}

def language_name(code):
    if not code:
        return 'Cinema'
    return LANGUAGE_NAMES.get(code.lower(), code.upper())

def _get_fonts(target_w: int):
    win_reg = r"C:\Windows\Fonts\segoeui.ttf"
    win_bold = r"C:\Windows\Fonts\segoeuib.ttf"
    badge_size = 25 if target_w == 1000 else 27
    footer_size = 23 if target_w == 1000 else 25

    if os.path.exists(win_reg) and os.path.exists(win_bold):
        font_badge = ImageFont.truetype(win_reg, badge_size)
        font_footer = ImageFont.truetype(win_bold, footer_size)
    else:
        try:
            font_badge = ImageFont.truetype("DejaVuSans.ttf", badge_size)
            font_footer = ImageFont.truetype("DejaVuSans-Bold.ttf", footer_size)
        except Exception:
            font_badge = ImageFont.load_default()
            font_footer = ImageFont.load_default()

    return font_badge, font_footer

def render_templated_image(im_source, output_img_path, target_w, target_h, language, year, genres, status_text=None):
    img = im_source.copy().convert("RGBA")
    
    # 1. Aspect ratio crop & resize (LANCZOS)
    src_w, src_h = img.size
    target_ratio = target_w / target_h
    src_ratio = src_w / src_h
    
    if src_ratio > target_ratio:
        new_w = int(src_h * target_ratio)
        left = (src_w - new_w) // 2
        img = img.crop((left, 0, left + new_w, src_h))
    else:
        new_h = int(src_w / target_ratio)
        top = (src_h - new_h) // 2
        img = img.crop((0, top, src_w, top + new_h))
        
    img = img.resize((target_w, target_h), Image.Resampling.LANCZOS)
    
    # 2. Gradient overlay
    overlay = Image.new("RGBA", (target_w, target_h), (0, 0, 0, 0))
    ov_draw = ImageDraw.Draw(overlay)
    
    grad_h = int(target_h * 0.38)
    grad_top = target_h - grad_h
    for y in range(grad_h):
        t = y / float(grad_h)
        alpha = int((t ** 1.6) * 230)
        ov_draw.line([(0, grad_top + y), (target_w, grad_top + y)], fill=(8, 12, 18, alpha))
        
    img = Image.alpha_composite(img, overlay)
    
    # 3. Framing Border (8px)
    draw = ImageDraw.Draw(img)
    border_w = 8
    draw.rectangle([(0, 0), (target_w, border_w)], fill=(200, 175, 130, 255))
    draw.rectangle([(0, target_h - border_w), (target_w, target_h)], fill=(200, 175, 130, 255))
    draw.rectangle([(0, 0), (border_w, target_h)], fill=(200, 175, 130, 255))
    draw.rectangle([(target_w - border_w, 0), (target_w, target_h)], fill=(200, 175, 130, 255))
    
    # 4. Footer Bar
    font_badge, font_footer = _get_fonts(target_w)
    footer_h = 44 if target_w == 1000 else 48
    draw.rectangle([(0, target_h - footer_h), (target_w, target_h)], fill=(12, 16, 22, 255))
    draw.text((target_w // 2, target_h - footer_h // 2), "OTT Tracker • otttracker.in", fill=(240, 245, 255), font=font_footer, anchor="mm")
    
    # 5. Badges
    b1_text = f"[ {language} • {year} • {genres} ]"
    
    try:
        b1_bbox = font_badge.getbbox(b1_text)
        b1_w = b1_bbox[2] - b1_bbox[0] + 32
        b1_h = b1_bbox[3] - b1_bbox[1] + 16
    except Exception:
        b1_w, b1_h = 320, 36

    b1_x = (target_w - b1_w) // 2

    if status_text:
        b2_text = f"[ {status_text} ]"
        try:
            b2_bbox = font_badge.getbbox(b2_text)
            b2_w = b2_bbox[2] - b2_bbox[0] + 32
            b2_h = b2_bbox[3] - b2_bbox[1] + 16
        except Exception:
            b2_w, b2_h = 240, 36
        
        b2_y = target_h - footer_h - 42
        b1_y = b2_y - b1_h - 12
        b2_x = (target_w - b2_w) // 2
        
        # Draw Badge 1
        draw.rounded_rectangle([b1_x, b1_y, b1_x + b1_w, b1_y + b1_h], radius=12, fill=(15, 20, 28, 215), outline=(210, 185, 140, 200), width=2)
        draw.text((target_w // 2, b1_y + b1_h // 2 - 1), b1_text, fill=(245, 245, 250), font=font_badge, anchor="mm")
        
        # Draw Badge 2
        draw.rounded_rectangle([b2_x, b2_y, b2_x + b2_w, b2_y + b2_h], radius=12, fill=(15, 20, 28, 215), outline=(210, 185, 140, 200), width=2)
        draw.text((target_w // 2, b2_y + b2_h // 2 - 1), b2_text, fill=(245, 245, 250), font=font_badge, anchor="mm")
    else:
        # Only single badge centered above the footer bar
        b1_y = target_h - footer_h - 45
        draw.rounded_rectangle([b1_x, b1_y, b1_x + b1_w, b1_y + b1_h], radius=12, fill=(15, 20, 28, 215), outline=(210, 185, 140, 200), width=2)
        draw.text((target_w // 2, b1_y + b1_h // 2 - 1), b1_text, fill=(245, 245, 250), font=font_badge, anchor="mm")
        
    out_rgb = img.convert("RGB")
    out_rgb.save(output_img_path, "JPEG", quality=95)

def get_status_text(m):
    t_date = m.get('theatrical_release_date')
    rel_date = m.get('release_date')
    providers = m.get('providers')
    ott_status = m.get('ott_status')
    
    today = date(2026, 10, 19)
    
    if providers and ott_status in ('available', 'confirmed'):
        first_prov = providers.split(',')[0].strip()
        return f"Now Streaming on {first_prov}"
        
    if t_date and t_date >= today:
        if t_date == today:
            return "In Theatres Today"
        else:
            return f"In Theatres {t_date.strftime('%b %d')}"
            
    if rel_date and rel_date >= today:
        if rel_date == today:
            return "Releasing Today"
        else:
            return f"Releasing {rel_date.strftime('%b %d')}"
        
    # If no release date or date in past, no coming soon badge
    return None

def main():
    conn = psycopg2.connect(DB_URL)
    cur = conn.cursor(cursor_factory=RealDictCursor)

    cur.execute('''
        SELECT m.id, m.title, m.original_language, m.release_date, m.theatrical_release_date,
               m.poster_path, m.backdrop_path, m.tmdb_id,
               string_agg(DISTINCT g.name, ', ') as genres,
               string_agg(DISTINCT oa.provider, ', ') as providers,
               MAX(oa.status) as ott_status
        FROM movies m
        LEFT JOIN movie_genres mg ON m.id = mg.movie_id
        LEFT JOIN genres g ON mg.genre_id = g.id
        LEFT JOIN ott_availability oa ON m.id = oa.movie_id
        WHERE m.id > 49341 AND m.poster_path IS NOT NULL
        GROUP BY m.id, m.title, m.original_language, m.release_date, m.theatrical_release_date, m.poster_path, m.backdrop_path, m.tmdb_id
        ORDER BY m.id ASC;
    ''')
    movies = cur.fetchall()
    conn.close()

    print(f"Total candidates with poster in this batch: {len(movies)}")
    tmdb_key = settings.TMDB_API_KEY
    results = []

    for idx, m in enumerate(movies, 1):
        mid = m['id']
        title = m['title']
        poster = m['poster_path']
        tmdb_id = m['tmdb_id']
        
        im_source = None
        # Attempt 1: Fetch from local server
        poster_url = f"https://otttracker.in{poster}" if poster.startswith('/') else f"https://otttracker.in/media/{poster}"
        try:
            req = urllib.request.Request(poster_url, headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(req, timeout=8) as resp:
                im_source = Image.open(io.BytesIO(resp.read()))
        except Exception:
            im_source = None

        # Attempt 2: Fetch directly from TMDB CDN
        if not im_source and tmdb_id:
            try:
                turl = f"https://api.themoviedb.org/3/movie/{tmdb_id}?api_key={tmdb_key}"
                req = urllib.request.Request(turl, headers={"User-Agent": "Mozilla/5.0"})
                with urllib.request.urlopen(req, timeout=5) as resp:
                    tdata = json.loads(resp.read().decode())
                    tposter = tdata.get('poster_path')
                    if tposter:
                        cdn_url = f"https://image.tmdb.org/t/p/w780{tposter}"
                        req2 = urllib.request.Request(cdn_url, headers={"User-Agent": "Mozilla/5.0"})
                        with urllib.request.urlopen(req2, timeout=8) as resp2:
                            im_source = Image.open(io.BytesIO(resp2.read()))
            except Exception:
                im_source = None

        if not im_source:
            print(f"[{idx}/{len(movies)}] Skipping {title} (ID: {mid}) - Could not download poster")
            continue

        year = str(m['release_date'].year) if m['release_date'] else "N/A"
        lang_full = language_name(m['original_language'])
        genres = m['genres'] if m['genres'] else "Cinema"
        genres_short = ", ".join(genres.split(", ")[:2])
        status_text = get_status_text(m)

        # Pure ASCII filename slug for bulletproof Meta Graph API compatibility
        clean_slug = re.sub(r"[^a-zA-Z0-9]+", "_", title.lower()).strip("_")
        if not clean_slug:
            clean_slug = f"movie_{mid}"
        ig_filename = f"{mid}_{clean_slug}_instagram.jpg"
        pin_filename = f"{mid}_{clean_slug}_pinterest.jpg"

        ig_path = os.path.join(OUT_IG_DIR, ig_filename)
        pin_path = os.path.join(OUT_PIN_DIR, pin_filename)
        media_ig_path = os.path.join(MEDIA_IG_DIR, ig_filename)
        media_pin_path = os.path.join(MEDIA_PIN_DIR, pin_filename)

        render_templated_image(im_source, ig_path, 1080, 1350, lang_full, year, genres_short, status_text)
        render_templated_image(im_source, pin_path, 1000, 1500, lang_full, year, genres_short, status_text)
        render_templated_image(im_source, media_ig_path, 1080, 1350, lang_full, year, genres_short, status_text)
        render_templated_image(im_source, media_pin_path, 1000, 1500, lang_full, year, genres_short, status_text)

        clean_title = re.sub(r"[^\w]", "", title)
        clean_lang = re.sub(r"[^\w]", "", lang_full)
        status_line = f"📺 Status: {status_text}\n" if status_text else ""
        
        ig_caption = (
            f"🎬 {title} ({year})\n\n"
            f"📌 Language: {lang_full}\n"
            f"🎭 Genres: {genres_short}\n"
            f"{status_line}\n"
            f"Track official digital release dates & verified streaming updates at otttracker.in/movies/{mid} 🍿\n\n"
            f"#{clean_title} #OTTTracker #OTTRelease #IndianCinema #MovieUpdate #StreamingNow #{clean_lang}Cinema"
        )
        
        pin_title = f"{title} ({year}) — {status_text}" if status_text else f"{title} ({year}) | OTT Tracker"
        if len(pin_title) > 95:
            pin_title = pin_title[:95]
            
        status_desc = f"Streaming status: {status_text}. " if status_text else ""
        pin_desc = f"{title} ({year}) {lang_full} {genres_short} movie. {status_desc}Find confirmed release dates and streaming platforms on OTTTracker."

        results.append({
            "id": mid,
            "title": title,
            "year": year,
            "language": lang_full,
            "genres": genres_short,
            "status_text": status_text,
            "ig_filename": ig_filename,
            "ig_image": os.path.abspath(ig_path),
            "pin_image": os.path.abspath(pin_path),
            "ig_caption": ig_caption,
            "pin_title": pin_title,
            "pin_description": pin_desc,
            "destination_url": f"https://otttracker.in/movies/{mid}"
        })
        print(f"[{idx}/{len(movies)}] Rendered: {title} ({lang_full}) -> status: {status_text or 'Single Badge'}")

    with open(MANIFEST_FILE, "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2)

    print(f"\nSUCCESS! Rendered {len(results)} templated creative pairs.")
    print(f"Manifest written to: {MANIFEST_FILE}")

if __name__ == "__main__":
    main()
