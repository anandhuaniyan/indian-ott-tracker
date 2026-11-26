import json
import os
import requests

DATA_FILE = r"social_automation\new_movies_batch_data.json"
BASE_DIR = r"social_automation\ready_for_ai"

with open(DATA_FILE, "r", encoding="utf-8") as f:
    movies = json.load(f)

for m in movies:
    slug = "".join(c if c.isalnum() else "_" for c in m["title"].lower()).strip("_")
    dir_path = os.path.join(BASE_DIR, f"{m['id']}_{slug}")
    os.makedirs(dir_path, exist_ok=True)
    img_path = os.path.join(dir_path, "source.jpg")
    manifest_path = os.path.join(dir_path, "manifest.json")
    
    with open(manifest_path, "w", encoding="utf-8") as mf:
        json.dump(m, mf, indent=2)

    if not os.path.exists(img_path) or os.path.getsize(img_path) == 0:
        url = m["poster_url"]
        try:
            r = requests.get(url, timeout=15)
            if r.status_code == 200:
                with open(img_path, "wb") as img_f:
                    img_f.write(r.content)
                print(f"Downloaded {m['id']} {m['title']} -> {img_path} ({len(r.content)} bytes)")
            else:
                print(f"Failed {m['id']}: HTTP {r.status_code}")
        except Exception as e:
            print(f"Error {m['id']}: {e}")
    else:
        print(f"Already exists: {img_path}")
