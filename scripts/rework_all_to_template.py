import os
import sys
from datetime import date
from PIL import Image, ImageDraw, ImageFont
from app.database.connection import SessionLocal
from app.models.movie import Movie
from app.models.ott_availability import OttAvailability
from app.services.languages import language_name

# Target directories
OUT_IG_DIR = r"social_automation/templated_creatives/instagram"
OUT_PIN_DIR = r"social_automation/templated_creatives/pinterest"
os.makedirs(OUT_IG_DIR, exist_ok=True)
os.makedirs(OUT_PIN_DIR, exist_ok=True)

# List of all movies needing rework from today and recent batches
REWORK_IDS = [
    # Top releases & today's additions
    6305, 3907, 47991, 47809, 7568, 48182, 48280,
    # Batch 25
    48371, 6310, 45034, 6165, 45961, 6466, 44228, 12348, 6303, 12327,
    48382, 48381, 48279, 48277, 48278, 16079, 15836, 15597, 15498, 14801,
    14566, 14532, 14521, 47722, 16785,
    # Earlier non-templated releases
    12471, 12510, 12967, 7008, 12311, 12333, 12340, 8909, 9304, 7959, 12509
]

# De-duplicate while preserving order
seen = set()
unique_rework_ids = [x for x in REWORK_IDS if not (x in seen or seen.add(x))]

db = SessionLocal()

def get_status_text(movie):
    # Check theatrical release date
    today = date(2026, 10, 15)
    tomorrow = date(2026, 10, 16)
    
    if movie.theatrical_release_date == tomorrow:
        return "In Theatres Tomorrow"
    elif movie.theatrical_release_date and movie.theatrical_release_date > today:
        return f"In Theatres {movie.theatrical_release_date.strftime('%b %d')}"
        
    # Check OTT availability
    avails = db.query(OttAvailability).filter_by(movie_id=movie.id).all()
    if avails:
        # find streaming now
        for a in avails:
            if a.provider and a.status in ("available", "confirmed"):
                return f"Now Streaming on {a.provider}"
        return f"Streaming on {avails[0].provider}"
        
    return "Coming Soon to OTT"

def apply_template_to_image(input_img_path, output_img_path, target_w, target_h, language, year, genres, status_text):
    img = Image.open(input_img_path).convert("RGBA")
    
    # 1. Aspect ratio crop & resize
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
    
    # 2. Bottom gradient vignette
    vignette = Image.new("RGBA", (target_w, target_h), (0, 0, 0, 0))
    v_draw = ImageDraw.Draw(vignette)
    v_height = int(target_h * 0.35)
    v_start_y = target_h - v_height
    for y in range(v_height):
        alpha = int(220 * (y / v_height) ** 1.3)
        v_draw.line([(0, v_start_y + y), (target_w, v_start_y + y)], fill=(10, 12, 16, alpha))
        
    img = Image.alpha_composite(img, vignette)
    draw = ImageDraw.Draw(img)
    
    # 3. Fonts
    font_badge = ImageFont.truetype(r"C:\Windows\Fonts\segoeui.ttf", 25 if target_w == 1000 else 27)
    font_footer = ImageFont.truetype(r"C:\Windows\Fonts\segoeuib.ttf", 23 if target_w == 1000 else 25)
    
    # 4. Footer Bar
    footer_h = 54 if target_w == 1000 else 60
    draw.rectangle([(0, target_h - footer_h), (target_w, target_h)], fill=(12, 16, 22, 255))
    draw.text((target_w // 2, target_h - footer_h // 2), "OTT Tracker • otttracker.in", fill=(240, 245, 255), font=font_footer, anchor="mm")
    
    # 5. Badges
    b1_text = f"[ {language} • {year} • {genres} ]"
    b2_text = f"[ {status_text} ]"
    
    b1_bbox = font_badge.getbbox(b1_text)
    b1_w = b1_bbox[2] - b1_bbox[0] + 32
    b1_h = b1_bbox[3] - b1_bbox[1] + 16
    
    b2_bbox = font_badge.getbbox(b2_text)
    b2_w = b2_bbox[2] - b2_bbox[0] + 32
    b2_h = b2_bbox[3] - b2_bbox[1] + 16
    
    b2_y = target_h - footer_h - 42
    b1_y = b2_y - b1_h - 12
    
    # Draw Badge 1
    b1_x = (target_w - b1_w) // 2
    draw.rounded_rectangle([b1_x, b1_y, b1_x + b1_w, b1_y + b1_h], radius=12, fill=(15, 20, 28, 210), outline=(210, 185, 140, 200), width=2)
    draw.text((target_w // 2, b1_y + b1_h // 2 - 1), b1_text, fill=(245, 245, 250), font=font_badge, anchor="mm")
    
    # Draw Badge 2
    b2_x = (target_w - b2_w) // 2
    draw.rounded_rectangle([b2_x, b2_y, b2_x + b2_w, b2_y + b2_h], radius=12, fill=(15, 20, 28, 210), outline=(210, 185, 140, 200), width=2)
    draw.text((target_w // 2, b2_y + b2_h // 2 - 1), b2_text, fill=(245, 245, 250), font=font_badge, anchor="mm")
    
    out_rgb = img.convert("RGB")
    out_rgb.save(output_img_path, "JPEG", quality=95)

results = []
print(f"Starting creative rework for {len(unique_rework_ids)} movies...")

for idx, mid in enumerate(unique_rework_ids, 1):
    movie = db.get(Movie, mid)
    if not movie:
        print(f"[{idx}/{len(unique_rework_ids)}] Movie {mid} not found in DB!")
        continue
        
    slug = "".join(c if c.isalnum() else "_" for c in movie.title.lower()).strip("_")
    year = str(movie.release_date.year) if movie.release_date else "2026"
    lang = language_name(movie.original_language) or (movie.original_language.upper() if movie.original_language else "Indian")
    genres = ", ".join([g.name for g in movie.genres[:2]]) if movie.genres else "Drama"
    status_text = get_status_text(movie)
    
    # Locate best source image
    # Search order:
    # 1. media/instagram/{mid}_*
    # 2. social_automation/social_creatives/pinterest/{mid}_*
    # 3. media/posters/tmdb/movie-{mid}.jpg
    source_img = None
    for pattern in [f"media/instagram/{mid}_*", f"social_automation/social_creatives/pinterest/{mid}_*", f"media/posters/tmdb/movie-{mid}.jpg"]:
        import glob
        matches = glob.glob(pattern)
        if matches and os.path.isfile(matches[0]):
            source_img = matches[0]
            break
            
    if not source_img:
        print(f"[{idx}/{len(unique_rework_ids)}] No source image found for {movie.title} (ID {mid})")
        continue
        
    ig_out = os.path.join(OUT_IG_DIR, f"{mid}_{slug}_instagram.jpg")
    pin_out = os.path.join(OUT_PIN_DIR, f"{mid}_{slug}_pinterest.jpg")
    
    # Render Instagram (1080x1350)
    apply_template_to_image(source_img, ig_out, 1080, 1350, lang, year, genres, status_text)
    # Render Pinterest (1000x1500)
    apply_template_to_image(source_img, pin_out, 1000, 1500, lang, year, genres, status_text)
    
    # Prepare standard captions
    clean_title = "".join(c for c in movie.title if c.isalnum())
    clean_lang = "".join(c for c in lang if c.isalnum())
    
    ig_caption = (
        f"🎬 {movie.title} ({year})\n\n"
        f"📌 Language: {lang}\n"
        f"🎭 Genres: {genres}\n"
        f"📺 OTT Status: {status_text}\n\n"
        f"Track official digital release dates & verified streaming updates at otttracker.in/movies/{movie.id} 🍿\n\n"
        f"#{clean_title} #OTTTracker #OTTRelease #IndianCinema #MovieUpdate #StreamingNow #{clean_lang}Cinema"
    )
    
    pin_title = f"{movie.title} ({year}) — {status_text}"
    if len(pin_title) > 95:
        pin_title = f"{movie.title[:65]} ({year}) — {status_text}"[:95]
        
    pin_desc = f"{movie.title} ({year}) {lang} {genres} movie. Streaming status: {status_text}. Find confirmed release dates and streaming platforms on OTTTracker."
    
    results.append({
        "id": movie.id,
        "title": movie.title,
        "year": year,
        "language": lang,
        "genres": genres,
        "status_text": status_text,
        "ig_image": os.path.abspath(ig_out),
        "pin_image": os.path.abspath(pin_out),
        "ig_caption": ig_caption,
        "pin_title": pin_title,
        "pin_description": pin_desc,
        "destination_url": f"https://otttracker.in/movies/{movie.id}"
    })
    print(f"[{idx}/{len(unique_rework_ids)}] Reworked {movie.title} ({lang}) -> {status_text}")

import json
manifest_path = "social_automation/templated_creatives/rework_manifest.json"
with open(manifest_path, "w", encoding="utf-8") as f:
    json.dump(results, f, indent=2)

print(f"\nSUCCESS! Reworked {len(results)} movies with official website template.")
print(f"Saved manifest to {manifest_path}")

db.close()
