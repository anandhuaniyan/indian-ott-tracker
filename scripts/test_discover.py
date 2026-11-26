import urllib.request, json
url = 'https://otttracker.in/api/v1/discover?page=1&page_size=20&section=recent-ott'
req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
with urllib.request.urlopen(req, timeout=10) as resp:
    d = json.loads(resp.read().decode('utf-8'))
    items = d.get('items', [])
    print(f"Total items returned: {len(items)}")
    for it in items[:5]:
        print("Item:", it.get('id'), it.get('title'), it.get('release_year'), it.get('ott_platform'), it.get('rating'), it.get('rating_source'), it.get('language'))
