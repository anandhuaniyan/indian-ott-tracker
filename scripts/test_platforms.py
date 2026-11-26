import urllib.request, json
url = 'https://otttracker.in/api/v1/discover?page=1&page_size=50&section=recent-ott'
req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
with urllib.request.urlopen(req, timeout=10) as resp:
    d = json.loads(resp.read().decode('utf-8'))
    items = d.get('items', [])
    platforms = set()
    for it in items:
        p = it.get('ott_platform')
        if p: platforms.add(p)
        print(f"ID: {it.get('id')} | {it.get('title')} | Platform: {p} | Lang: {it.get('language')}")
    print("\nDistinct platforms found:", platforms)
