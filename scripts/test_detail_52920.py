import urllib.request, json
url = 'https://otttracker.in/api/v1/movies/52920/detail'
req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
try:
    with urllib.request.urlopen(req, timeout=10) as resp:
        d = json.loads(resp.read().decode('utf-8'))
        m = d.get('movie', {})
        print("Detail for 52920:")
        for k in ['id', 'title', 'release_date', 'theatrical_release_date', 'ott_release_date', 'ott_platform', 'ott_platforms', 'rating', 'rating_source', 'vote_count', 'genres', 'overview', 'language']:
            print(f"  {k}: {m.get(k)}")
        print("Outer keys:", list(d.keys()))
        print("Outer ratings:", d.get('ratings'))
except Exception as e:
    print("Error:", e)
