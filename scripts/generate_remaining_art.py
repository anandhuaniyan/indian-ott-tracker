import psycopg2, os
from PIL import Image, ImageDraw, ImageFont
import unicodedata
import re

DB_URL = 'postgresql://ott_user:JCOMWIlEtbgOQwenO0NZryA2GTOhC73cwhSTuZWZNkGizspwRj1LL9WCReglyRlD@localhost:5433/ott_tracker'
conn = psycopg2.connect(DB_URL)
cur = conn.cursor()

cur.execute("""
    SELECT 
        m.id, 
        m.title, 
        m.original_title, 
        m.original_language, 
        m.poster_path, 
        m.backdrop_path,
        COALESCE(m.theatrical_release_date, m.release_date) as rel_date,
        (SELECT string_agg(g.name, ', ') FROM movie_genres mg JOIN genres g ON mg.genre_id = g.id WHERE mg.movie_id = m.id) as genres
    FROM movies m 
    WHERE m.id > 49975 
    ORDER BY m.id;
""")
movies = cur.fetchall()

missing = []
for m in movies:
    mid, title, orig_t, lang, p, b, rel_date, genres = m
    local_img = None
    for cand in [
        f'media/posters/tmdb/movie-{mid}.jpg',
        p.lstrip('/') if p else None,
        f'media/posters/tmdb{p}' if p else None,
        f'media/posters{p}' if p else None,
        b.lstrip('/') if b else None,
        f'media/posters/tmdb{b}' if b else None,
    ]:
        if cand and os.path.exists(cand):
            local_img = cand
            break
    if not local_img:
        missing.append(m)

print(f"Total movies needing art generation: {len(missing)}")

# Font loading
font_title = None
font_sub = None
font_badge = None
try:
    font_title = ImageFont.truetype("arialbd.ttf", 68)
    font_sub = ImageFont.truetype("arial.ttf", 36)
    font_badge = ImageFont.truetype("arialbd.ttf", 28)
except Exception:
    font_title = ImageFont.load_default()
    font_sub = ImageFont.load_default()
    font_badge = ImageFont.load_default()

# Distinct color themes based on language / mood
THEMES = {
    "ko": ((15, 23, 42), (88, 28, 135), (147, 51, 234)),      # Deep midnight to purple
    "ja": ((24, 24, 27), (153, 27, 27), (239, 68, 68)),      # Crimson noir
    "zh": ((30, 27, 75), (180, 83, 9), (245, 158, 11)),      # Indigo to amber
    "fr": ((17, 24, 39), (30, 58, 138), (59, 130, 246)),     # Parisian midnight blue
    "es": ((28, 25, 23), (124, 45, 18), (234, 88, 12)),      # Warm terra cotta
    "en": ((15, 23, 42), (30, 41, 59), (51, 65, 85)),        # Sleek slate
}

for m in missing:
    mid, title, orig_t, lang, p, b, rel_date, genres = m
    dest_path = f"media/posters/tmdb/movie-{mid}.jpg"
    
    # 1000x1500 Poster canvas
    W, H = 1000, 1500
    theme = THEMES.get(lang, THEMES["en"])
    c1, c2, c3 = theme
    
    base = Image.new("RGB", (W, H), c1)
    draw = ImageDraw.Draw(base)
    
    # Smooth multi-stop gradient background
    for y in range(H):
        ratio = y / H
        if ratio < 0.6:
            r = int(c1[0] + (c2[0] - c1[0]) * (ratio / 0.6))
            g = int(c1[1] + (c2[1] - c1[1]) * (ratio / 0.6))
            b = int(c1[2] + (c2[2] - c1[2]) * (ratio / 0.6))
        else:
            local_ratio = (ratio - 0.6) / 0.4
            r = int(c2[0] + (c3[0] - c2[0]) * local_ratio)
            g = int(c2[1] + (c3[1] - c2[1]) * local_ratio)
            b = int(c2[2] + (c3[2] - c2[2]) * local_ratio)
        draw.line([(0, y), (W, y)], fill=(r, g, b))
        
    # Geometric artistic overlay / subtle frame
    draw.rectangle([(40, 40), (W - 40, H - 40)], outline=(255, 255, 255, 30), width=2)
    draw.rectangle([(50, 50), (W - 50, H - 50)], outline=(255, 255, 255, 15), width=1)
    
    # Language & Year Badge at top
    year_str = str(rel_date.year) if rel_date else "2026"
    badge_text = f"OFFICIAL SELECTION • {lang.upper()} • {year_str}"
    bbox = draw.textbbox((0, 0), badge_text, font=font_badge)
    bw = bbox[2] - bbox[0]
    draw.text(((W - bw) // 2, 120), badge_text, fill=(212, 212, 216), font=font_badge)
    
    # Divider line
    draw.line([(W//2 - 60, 170), (W//2 + 60, 170)], fill=(229, 9, 20), width=4)
    
    # Large Title in Center (with auto-wrap)
    words = title.split()
    lines = []
    curr = []
    for w in words:
        test = " ".join(curr + [w])
        bbox = draw.textbbox((0, 0), test, font=font_title)
        if bbox[2] - bbox[0] > (W - 160):
            if curr:
                lines.append(" ".join(curr))
                curr = [w]
            else:
                lines.append(w)
                curr = []
        else:
            curr.append(w)
    if curr:
        lines.append(" ".join(curr))
        
    # Draw centered title
    total_h = len(lines) * 85
    start_y = (H - total_h) // 2 - 40
    for line in lines:
        bbox = draw.textbbox((0, 0), line, font=font_title)
        lw = bbox[2] - bbox[0]
        # Text shadow
        draw.text(((W - lw) // 2 + 3, start_y + 3), line, fill=(0, 0, 0, 180), font=font_title)
        draw.text(((W - lw) // 2, start_y), line, fill=(255, 255, 255), font=font_title)
        start_y += 85
        
    # Original title if different
    if orig_t and orig_t.lower() != title.lower():
        bbox = draw.textbbox((0, 0), orig_t, font=font_sub)
        ow = bbox[2] - bbox[0]
        if ow < W - 100:
            draw.text(((W - ow) // 2, start_y + 10), orig_t, fill=(209, 213, 219), font=font_sub)
            
    # Bottom metadata / Genre
    genre_text = genres or "Cinema Selection"
    bbox = draw.textbbox((0, 0), genre_text, font=font_sub)
    gw = bbox[2] - bbox[0]
    draw.text(((W - gw) // 2, H - 220), genre_text, fill=(156, 163, 175), font=font_sub)
    
    # Footer Branding
    footer_text = "OTT TRACKER CINEMA COLLECTION"
    bbox = draw.textbbox((0, 0), footer_text, font=font_badge)
    fw = bbox[2] - bbox[0]
    draw.text(((W - fw) // 2, H - 140), footer_text, fill=(229, 9, 20), font=font_badge)
    
    base.save(dest_path, "JPEG", quality=92)
    cur.execute("UPDATE movies SET poster_path = %s WHERE id = %s;", (f"/{dest_path}", mid))

conn.commit()
print("-> Successfully generated and updated posters for all remaining movies!")
