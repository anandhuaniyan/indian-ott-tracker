import os
import glob
import json
import re
from PIL import Image, ImageDraw, ImageFont

METADATA_FILE = "social_automation/templated_creatives/metadata_for_rework.json"
OUT_IG_DIR = "social_automation/templated_creatives/instagram"
OUT_PIN_DIR = "social_automation/templated_creatives/pinterest"
MANIFEST_FILE = "social_automation/templated_creatives/repost_queue.json"

os.makedirs(OUT_IG_DIR, exist_ok=True)
os.makedirs(OUT_PIN_DIR, exist_ok=True)

with open(METADATA_FILE, "r", encoding="utf-8") as f:
    movies = json.load(f)

def render_templated_image(input_img_path, output_img_path, target_w, target_h, language, year, genres, status_text):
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
    v_height = int(target_h * 0.36)
    v_start_y = target_h - v_height
    for y in range(v_height):
        alpha = int(225 * (y / v_height) ** 1.3)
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
    draw.rounded_rectangle([b1_x, b1_y, b1_x + b1_w, b1_y + b1_h], radius=12, fill=(15, 20, 28, 215), outline=(210, 185, 140, 200), width=2)
    draw.text((target_w // 2, b1_y + b1_h // 2 - 1), b1_text, fill=(245, 245, 250), font=font_badge, anchor="mm")
    
    # Draw Badge 2
    b2_x = (target_w - b2_w) // 2
    draw.rounded_rectangle([b2_x, b2_y, b2_x + b2_w, b2_y + b2_h], radius=12, fill=(15, 20, 28, 215), outline=(210, 185, 140, 200), width=2)
    draw.text((target_w // 2, b2_y + b2_h // 2 - 1), b2_text, fill=(245, 245, 250), font=font_badge, anchor="mm")
    
    out_rgb = img.convert("RGB")
    out_rgb.save(output_img_path, "JPEG", quality=95)

queue = []
print(f"Rendering templated creatives for {len(movies)} movies...")

for idx, m in enumerate(movies, 1):
    mid = m["id"]
    title = m["title"]
    year = m["year"]
    lang = m["language"]
    genres = m["genres"]
    status_text = m["status_text"]
    
    slug = "".join(c if c.isalnum() else "_" for c in title.lower()).strip("_")
    
    # Find source image
    source_img = None
    search_paths = [
        f"media/instagram/{mid}_*.jpg",
        f"social_automation/social_creatives/pinterest/{mid}_*.jpg",
        f"social_automation/ready_for_ai/{mid}_*/source.jpg",
        f"social_automation/ready_for_ai/{mid}_*/source_poster.jpg",
        f"social_automation/generated/{mid}_*/ai_creative.jpg",
        f"media/posters/tmdb/movie-{mid}.jpg"
    ]
    for pattern in search_paths:
        matches = glob.glob(pattern)
        if matches and os.path.isfile(matches[0]):
            source_img = matches[0]
            break
            
    if not source_img:
        print(f"[{idx}/{len(movies)}] WARNING: No source image found for {title} (ID {mid})")
        continue
        
    ig_file = os.path.join(OUT_IG_DIR, f"{mid}_{slug}_instagram.jpg")
    pin_file = os.path.join(OUT_PIN_DIR, f"{mid}_{slug}_pinterest.jpg")
    
    render_templated_image(source_img, ig_file, 1080, 1350, lang, year, genres, status_text)
    render_templated_image(source_img, pin_file, 1000, 1500, lang, year, genres, status_text)
    
    clean_title = re.sub(r"[^\w]", "", title)
    clean_lang = re.sub(r"[^\w]", "", lang)
    
    ig_caption = (
        f"🎬 {title} ({year})\n\n"
        f"📌 Language: {lang}\n"
        f"🎭 Genres: {genres}\n"
        f"📺 OTT Status: {status_text}\n\n"
        f"Track official digital release dates & verified streaming updates at otttracker.in/movies/{mid} 🍿\n\n"
        f"#{clean_title} #OTTTracker #OTTRelease #IndianCinema #MovieUpdate #StreamingNow #{clean_lang}Cinema"
    )
    
    pin_title = f"{title} ({year}) — {status_text}"
    if len(pin_title) > 95:
        pin_title = f"{title[:60]} ({year}) — {status_text}"[:95]
        
    pin_desc = f"{title} ({year}) {lang} {genres} movie. Streaming status: {status_text}. Find confirmed release dates and streaming platforms on OTTTracker."
    
    queue.append({
        "id": mid,
        "title": title,
        "year": year,
        "language": lang,
        "genres": genres,
        "status_text": status_text,
        "ig_image": os.path.abspath(ig_file),
        "pin_image": os.path.abspath(pin_file),
        "ig_caption": ig_caption,
        "pin_title": pin_title,
        "pin_description": pin_desc,
        "destination_url": f"https://otttracker.in/movies/{mid}"
    })
    print(f"[{idx}/{len(movies)}] Rendered: {title} ({lang})")

with open(MANIFEST_FILE, "w", encoding="utf-8") as f:
    json.dump(queue, f, indent=2)

print(f"\nCOMPLETED: Rendered {len(queue)} movies with official template!")
print(f"Saved manifest to {MANIFEST_FILE}")
