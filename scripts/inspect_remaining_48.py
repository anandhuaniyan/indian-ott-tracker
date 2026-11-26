import json
import sys
sys.stdout.reconfigure(encoding='utf-8')

with open('social_automation/templated_creatives/missing_51_details.json', 'r', encoding='utf-8') as f:
    items = json.load(f)

langs = {}
remaining = [it for it in items if it['id'] not in (50264, 50265, 50226)]
for it in remaining:
    l = it['language']
    langs[l] = langs.get(l, 0) + 1

print(f"Remaining missing posters: {len(remaining)}")
print("By language:", langs)
print("\nTitles:")
for it in remaining:
    print(f"  [{it['language'].upper()}] ID {it['id']}: '{it['title']}' ({it.get('release_date')}) | Genres: {it.get('genres')}")
