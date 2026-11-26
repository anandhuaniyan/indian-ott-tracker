import json
import sys
if sys.platform == "win32":
    sys.stdout.reconfigure(encoding="utf-8")

with open("social_automation/social_creatives/social_posts_data.json", "r", encoding="utf-8") as f:
    data = json.load(f)

print(f"Total items in social_posts_data.json: {len(data)}")
for i, d in enumerate(data, 1):
    print(f"{i:2d}. Folder: {d['folder']} | Title: {d['title']} | Movie ID: {d.get('movie_id')}")
    print(f"    IG Caption: {repr(d.get('instagram_caption')[:80])}...")
