import os
import urllib.request
import io
from PIL import Image

DEST_DIR = r"social_automation\social_creatives\pinterest"
os.makedirs(DEST_DIR, exist_ok=True)

def resize_cover(img, target_w=1000, target_h=1500):
    w, h = img.size
    target_ratio = target_w / target_h
    img_ratio = w / h
    
    if img_ratio > target_ratio:
        new_w = int(h * target_ratio)
        left = (w - new_w) // 2
        img = img.crop((left, 0, left + new_w, h))
    else:
        new_h = int(w / target_ratio)
        top = (h - new_h) // 2
        img = img.crop((0, top, w, top + new_h))
        
    return img.resize((target_w, target_h), Image.Resampling.LANCZOS)

TARGETS = [
    {
        "id": 7568,
        "name": "7568_honey_bee_pinterest.jpg",
        "url": "https://image.tmdb.org/t/p/original/vdmoOY1S7wTXAyXeLhyTHzy5ATC.jpg"
    },
    {
        "id": 48182,
        "name": "48182_haindava_pinterest.jpg",
        "local": r"media/posters/tmdb/movie-48182.jpg"
    },
    {
        "id": 48280,
        "name": "48280_who_is_martin_mull_pinterest.jpg",
        "url": "https://image.tmdb.org/t/p/original/gQjXr8XxVpskubxVACnRLHx5xIS.jpg"
    }
]

for t in TARGETS:
    dest = os.path.join(DEST_DIR, t["name"])
    print(f"Generating Pinterest creative for {t['name']}...")
    if "local" in t and os.path.exists(t["local"]):
        im = Image.open(t["local"])
    else:
        req = urllib.request.Request(t["url"], headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req) as resp:
            data = resp.read()
        im = Image.open(io.BytesIO(data))
    
    im_rgb = im.convert("RGB")
    out = resize_cover(im_rgb, 1000, 1500)
    out.save(dest, format="JPEG", quality=95)
    print(f"Saved: {dest} ({out.size}, {os.path.getsize(dest)} bytes)")
