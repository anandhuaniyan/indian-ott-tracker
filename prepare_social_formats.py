import os
import json
from PIL import Image

BASE_DIR = r"social_automation\ready_for_ai"
PIN_DIR = r"social_automation\social_creatives\pinterest"
IG_DIR = r"social_automation\social_creatives\instagram"
DATA_FILE = r"social_automation\new_movies_batch_data.json"
POSTS_FILE = r"social_automation\social_creatives\batch2_posts_data.json"

with open(DATA_FILE, "r", encoding="utf-8") as f:
    movies = json.load(f)

movies_by_id = {m["id"]: m for m in movies}

def resize_cover(img, target_w, target_h):
    w, h = img.size
    target_ratio = target_w / target_h
    img_ratio = w / h
    
    if img_ratio > target_ratio:
        # crop width
        new_w = int(h * target_ratio)
        left = (w - new_w) // 2
        img = img.crop((left, 0, left + new_w, h))
    else:
        # crop height
        new_h = int(w / target_ratio)
        top = (h - new_h) // 2
        img = img.crop((0, top, w, top + new_h))
        
    return img.resize((target_w, target_h), Image.Resampling.LANCZOS)

posts_data = []

for folder in os.listdir(BASE_DIR):
    folder_path = os.path.join(BASE_DIR, folder)
    if not os.path.isdir(folder_path):
        continue
    gen_path = os.path.join(folder_path, "generated_poster.jpg")
    if not os.path.exists(gen_path) or os.path.getsize(gen_path) == 0:
        continue
        
    # extract id
    mid = int(folder.split("_")[0])
    m = movies_by_id.get(mid)
    if not m:
        continue
        
    slug = "".join(c if c.isalnum() else "_" for c in m["title"].lower()).strip("_")
    
    # Process images
    pin_filename = f"{mid}_{slug}_pinterest.jpg"
    ig_filename = f"{mid}_{slug}_instagram.jpg"
    pin_dest = os.path.join(PIN_DIR, pin_filename)
    ig_dest = os.path.join(IG_DIR, ig_filename)
    
    with Image.open(gen_path) as im:
        im_rgb = im.convert("RGB")
        # Pinterest: 1000 x 1500 (2:3)
        pin_im = resize_cover(im_rgb, 1000, 1500)
        pin_im.save(pin_dest, quality=92)
        
        # Instagram: 1080 x 1350 (4:5)
        ig_im = resize_cover(im_rgb, 1080, 1350)
        ig_im.save(ig_dest, quality=92)
        
    providers_str = ", ".join(m["ott_providers"])
    langs_str = ", ".join(m["languages"])
    genres_str = ", ".join(m["genres"])
    
    # Pinterest title must be strictly < 100 chars
    pin_title = f"{m['title']} ({m['year']}) | OTT Release"
    if len(pin_title) > 95:
        pin_title = f"{m['title'][:80]} | OTT Release"
        
    desc = (
        f"Watch {m['title']} ({m['year']}) streaming now on {providers_str}! "
        f"Languages: {langs_str}. Genres: {genres_str}. "
        f"Track streaming availability, direct OTT links, and release dates on OTT Tracker."
    )
    
    item = {
        "id": m["id"],
        "title": m["title"],
        "year": m["year"],
        "pin_title": pin_title,
        "description": desc,
        "link": f"https://otttracker.in/movies/{m['id']}",
        "pinterest_image": os.path.abspath(pin_dest),
        "instagram_image": os.path.abspath(ig_dest),
        "ott_providers": m["ott_providers"],
        "languages": m["languages"],
        "genres": m["genres"],
    }
    posts_data.append(item)
    print(f"Prepared social creative for [{m['id']}] {m['title']}")

with open(POSTS_FILE, "w", encoding="utf-8") as f:
    json.dump(posts_data, f, indent=2)

print(f"\nSuccessfully prepared {len(posts_data)} social packages in {POSTS_FILE}")
