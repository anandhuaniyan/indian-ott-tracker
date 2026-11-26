import json

with open("social_automation/social_creatives/batch2_posts_data.json", "r", encoding="utf-8") as f:
    items = json.load(f)

print(f"Total items in batch2_posts_data: {len(items)}")
for i, item in enumerate(items, 1):
    print(f"{i:2d}. ID {item['id']}: '{item['title']}' ({item.get('year')}) -> {item.get('ott_providers')} | Lang: {item.get('languages')} | Genres: {item.get('genres')}")
