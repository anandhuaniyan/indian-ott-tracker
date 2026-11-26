import os
import sys
sys.stdout.reconfigure(encoding='utf-8')
sys.stderr.reconfigure(encoding='utf-8')
import re
import json
import io
import urllib.request
import psycopg2
from PIL import Image, ImageDraw, ImageFont

DB_URL = "postgresql://ott_user:JCOMWIlEtbgOQwenO0NZryA2GTOhC73cwhSTuZWZNkGizspwRj1LL9WCReglyRlD@localhost:5433/ott_tracker"
MANIFEST_FILE = "social_automation/templated_creatives/new_batch_creatives_queue.json"

LANG_NAMES = {
    "ml": "Malayalam",
    "ta": "Tamil",
    "te": "Telugu",
    "hi": "Hindi",
    "kn": "Kannada",
    "bn": "Bengali",
    "mr": "Marathi",
    "pa": "Punjabi",
    "gu": "Gujarati",
    "en": "English",
    "ko": "Korean",
    "ja": "Japanese",
    "zh": "Chinese",
    "fr": "French",
    "es": "Spanish",
    "de": "German",
    "it": "Italian",
    "ru": "Russian",
    "pt": "Portuguese",
    "tr": "Turkish",
}

LANGUAGE_PRIORITY_ORDER = [
    "ml", "te", "ta", "hi", "kn", "bn", "mr", "pa", "gu",  # Indian Core
    "en",                                                 # English
    "ko", "ja", "zh",                                     # East Asian
    "fr", "es", "de", "it", "ru", "pt", "tr"              # International
]

def language_name(code: str) -> str:
    if not code:
        return "Unknown"
    return LANG_NAMES.get(code.lower(), code.capitalize())

def get_priority_key(lang_code: str) -> int:
    code = (lang_code or "").lower()
    if code in LANGUAGE_PRIORITY_ORDER:
        return LANGUAGE_PRIORITY_ORDER.index(code)
    return len(LANGUAGE_PRIORITY_ORDER) + 1

def get_status_text(m: dict) -> str:
    today_str = "2026-10-20"
    r_code = m.get('release_status_code')
    t_date = m.get('theatrical_release_date')
    d_date = m.get('release_date')
    
    if r_code == 'UPCOMING':
        if t_date and str(t_date) > today_str:
            return f"In Cinemas {t_date.strftime('%b %d, %Y')}"
        return "Coming Soon To Theatres"
    if r_code == 'ANNOUNCED':
        return "Announced / In Production"
    if r_code == 'DIRECT_TO_OTT':
        return "Digital OTT Premiere"
    if r_code == 'THEATRICALLY_RELEASED':
        if t_date and str(t_date) >= "2026-09-01":
            return "Now In Cinemas"
        return "Released In Theatres"
    return "Streaming & Theatrical Updates"

def get_fonts(target_w: int):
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
    d_overlay = ImageDraw.Draw(overlay)
    
    # Top gradient
    for y in range(int(target_h * 0.16)):
        alpha = int(170 * (1 - y / (target_h * 0.16)))
        d_overlay.line([(0, y), (target_w, y)], fill=(10, 14, 23, alpha))
        
    # Bottom gradient
    grad_start = int(target_h * 0.76)
    for y in range(grad_start, target_h):
        progress = (y - grad_start) / (target_h - grad_start)
        alpha = int(245 * (progress ** 1.3))
        d_overlay.line([(0, y), (target_w, y)], fill=(10, 14, 23, alpha))
        
    img = Image.alpha_composite(img, overlay)
    draw = ImageDraw.Draw(img)
    font_badge, font_footer = get_fonts(target_w)
    
    # 3. Badges at top
    pad_x, pad_y = int(target_w * 0.045), int(target_h * 0.038)
    badge_bg = (15, 23, 42, 220)
    badge_text_color = (255, 255, 255, 255)
    accent_color = (229, 9, 20, 255)
    
    # Left pill: Language • Year
    left_text = f"{language.upper()}  •  {year}"
    bbox_l = draw.textbbox((0, 0), left_text, font=font_badge)
    l_w = bbox_l[2] - bbox_l[0]
    l_h = bbox_l[3] - bbox_l[1]
    pill_w = l_w + 34
    pill_h = l_h + 20
    
    draw.rounded_rectangle(
        [(pad_x, pad_y), (pad_x + pill_w, pad_y + pill_h)],
        radius=pill_h // 2,
        fill=badge_bg,
        outline=(255, 255, 255, 50),
        width=1
    )
    draw.text((pad_x + 17, pad_y + 10), left_text, font=font_badge, fill=badge_text_color)
    
    # Right pill: Status
    right_text = status_text or "OTT & THEATRE UPDATES"
    bbox_r = draw.textbbox((0, 0), right_text, font=font_badge)
    r_w = bbox_r[2] - bbox_r[0]
    r_h = bbox_r[3] - bbox_r[1]
    pill_r_w = r_w + 34
    pill_r_h = r_h + 20
    r_x = target_w - pad_x - pill_r_w
    
    draw.rounded_rectangle(
        [(r_x, pad_y), (r_x + pill_r_w, pad_y + pill_r_h)],
        radius=pill_r_h // 2,
        fill=(180, 10, 20, 230),
        outline=(255, 255, 255, 70),
        width=1
    )
    draw.text((r_x + 17, pad_y + 10), right_text, font=font_badge, fill=badge_text_color)
    
    # 4. Bottom Footer & Brand Bar
    foot_y = target_h - int(target_h * 0.082)
    genres_display = f"{genres}   |   Verified OTT & Theatrical Info"
    bbox_g = draw.textbbox((0, 0), genres_display, font=font_footer)
    g_w = bbox_g[2] - bbox_g[0]
    draw.text(((target_w - g_w) // 2, foot_y - 34), genres_display, font=font_footer, fill=(203, 213, 225, 230))
    
    # Brand bar
    bar_y = target_h - int(target_h * 0.046)
    brand_text = "OTTTRACKER.IN"
    dot_text = " • "
    sub_brand = "YOUR STREAMING GUIDE"
    
    full_brand = f"{brand_text}{dot_text}{sub_brand}"
    bbox_b = draw.textbbox((0, 0), full_brand, font=font_footer)
    b_w = bbox_b[2] - bbox_b[0]
    start_bx = (target_w - b_w) // 2
    
    draw.text((start_bx, bar_y), brand_text, font=font_footer, fill=(229, 9, 20, 255))
    bx_off = draw.textbbox((0, 0), brand_text, font=font_footer)[2]
    draw.text((start_bx + bx_off, bar_y), dot_text, font=font_footer, fill=(148, 163, 184, 255))
    dot_off = draw.textbbox((0, 0), dot_text, font=font_footer)[2]
    draw.text((start_bx + bx_off + dot_off, bar_y), sub_brand, font=font_footer, fill=(255, 255, 255, 240))
    
    os.makedirs(os.path.dirname(output_img_path), exist_ok=True)
    img.convert("RGB").save(output_img_path, "JPEG", quality=94, optimize=True)

def main():
    print("="*75)
    print("GENERATING BRANDED CREATIVES FOR 294 NEW MOVIES (ORGANIZED BY LANGUAGE)")
    print("="*75)

    conn = psycopg2.connect(DB_URL)
    cur = conn.cursor()

    cur.execute("""
        SELECT 
            m.id, 
            m.title, 
            m.original_title, 
            m.original_language, 
            m.release_date, 
            m.theatrical_release_date,
            m.release_status_code, 
            m.poster_path, 
            m.backdrop_path,
            (SELECT string_agg(g.name, ', ') FROM movie_genres mg JOIN genres g ON mg.genre_id = g.id WHERE mg.movie_id = m.id) as genres
        FROM movies m
        WHERE m.id > 49975
        ORDER BY m.id;
    """)
    cols = [d[0] for d in cur.description]
    movies = [dict(zip(cols, r)) for r in cur.fetchall()]
    conn.close()

    print(f"Total new movies to render: {len(movies)}")

    # Sort movies by language priority
    movies.sort(key=lambda m: (get_priority_key(m['original_language']), m['id']))

    queue = []
    # Local public media directory (for Docker Nginx serving)
    web_media_dir = "media/instagram"
    os.makedirs(web_media_dir, exist_ok=True)

    rendered_count = 0
    for idx, m in enumerate(movies, 1):
        mid = m['id']
        raw_title = m['title'] or f"Movie_{mid}"
        clean_title = re.sub(r"[^a-zA-Z0-9]+", "_", raw_title.lower()).strip("_")
        if not clean_title:
            clean_title = f"movie_{mid}"
        slug = f"{mid}_{clean_title}"

        # Year
        year = "2026"
        if m['release_date']:
            year = str(m['release_date'].year)
        elif m['theatrical_release_date']:
            year = str(m['theatrical_release_date'].year)

        lang_code = (m['original_language'] or "en").lower()
        lang_str = language_name(lang_code)
        lang_folder = lang_str.lower()

        genres = m['genres'] or "Drama"
        if "," in genres:
            genres = ", ".join([g.strip() for g in genres.split(",")[:2]])

        status_text = get_status_text(m)

        # Locate Poster
        im_source = None
        for cand in [
            f"media/posters/tmdb/movie-{mid}.jpg",
            m['poster_path'].lstrip('/') if m['poster_path'] else None,
            f"media/posters/tmdb{m['poster_path']}" if m['poster_path'] else None,
            f"media/posters{m['poster_path']}" if m['poster_path'] else None,
            m['backdrop_path'].lstrip('/') if m['backdrop_path'] else None,
            f"media/posters/tmdb{m['backdrop_path']}" if m['backdrop_path'] else None,
        ]:
            if cand and os.path.exists(cand):
                try:
                    im_source = Image.open(cand)
                    break
                except Exception:
                    pass

        if im_source is None:
            print(f"[{idx}/{len(movies)}] ⚠️ Still missing poster for Movie {mid} ({raw_title})")
            continue

        # Language folder structure
        ig_lang_dir = f"social_automation/templated_creatives/instagram/{lang_folder}"
        pin_lang_dir = f"social_automation/templated_creatives/pinterest/{lang_folder}"
        os.makedirs(ig_lang_dir, exist_ok=True)
        os.makedirs(pin_lang_dir, exist_ok=True)

        ig_path = f"{ig_lang_dir}/{slug}.jpg"
        pin_path = f"{pin_lang_dir}/{slug}.jpg"

        # Web accessible path
        web_path = f"{web_media_dir}/{slug}.jpg"

        # 1. Instagram 1080x1350
        render_templated_image(im_source, ig_path, 1080, 1350, lang_str, year, genres, status_text)
        # Also copy to web_media_dir
        if not os.path.exists(web_path):
            with open(ig_path, "rb") as rf, open(web_path, "wb") as wf:
                wf.write(rf.read())

        # 2. Pinterest 1000x1500
        render_templated_image(im_source, pin_path, 1000, 1500, lang_str, year, genres, status_text)

        queue.append({
            "movie_id": mid,
            "title": raw_title,
            "year": year,
            "language": lang_str,
            "original_language": lang_code,
            "genres": genres,
            "status_text": status_text,
            "instagram_local": ig_path,
            "pinterest_local": pin_path,
            "image_url": f"https://otttracker.in/media/instagram/{slug}.jpg",
            "link": f"https://otttracker.in/movies/{mid}"
        })
        rendered_count += 1
        if idx % 50 == 0 or idx == len(movies):
            print(f"  Processed {idx} / {len(movies)} creative pairs (Language: {lang_str})...")

    with open(MANIFEST_FILE, "w", encoding="utf-8") as f:
        json.dump(queue, f, indent=2, ensure_ascii=False)

    print(f"\n🎉 Successfully rendered {rendered_count} creative pairs in language folders!")
    print(f"Manifest queue written to: {MANIFEST_FILE}")

if __name__ == "__main__":
    main()
