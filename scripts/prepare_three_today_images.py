import os
import sys
import urllib.request
import io
from PIL import Image

HOST_MEDIA_DIR = r"media/instagram"
os.makedirs(HOST_MEDIA_DIR, exist_ok=True)

def resize_cover(img, target_w=1080, target_h=1350):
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
        "name": "7568_honey_bee_instagram.jpg",
        "url": "https://image.tmdb.org/t/p/original/vdmoOY1S7wTXAyXeLhyTHzy5ATC.jpg"
    },
    {
        "id": 48182,
        "name": "48182_haindava_instagram.jpg",
        "local": r"media/posters/tmdb/movie-48182.jpg"
    },
    {
        "id": 48280,
        "name": "48280_who_is_martin_mull_instagram.jpg",
        "url": "https://image.tmdb.org/t/p/original/gQjXr8XxVpskubxVACnRLHx5xIS.jpg"
    }
]

for t in TARGETS:
    dest = os.path.join(HOST_MEDIA_DIR, t["name"])
    print(f"Generating creative for {t['name']}...")
    if "local" in t and os.path.exists(t["local"]):
        im = Image.open(t["local"])
    else:
        req = urllib.request.Request(t["url"], headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req) as resp:
            data = resp.read()
        im = Image.open(io.BytesIO(data))
    
    im_rgb = im.convert("RGB")
    out = resize_cover(im_rgb, 1080, 1350)
    out.save(dest, format="JPEG", quality=95)
    print(f"Saved: {dest} ({out.size}, {os.path.getsize(dest)} bytes)")
