import urllib.request, json
for mid in [12472, 6453]:
    url = f'https://otttracker.in/api/v1/movies/{mid}/detail'
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
    with urllib.request.urlopen(req, timeout=10) as resp:
        d = json.loads(resp.read().decode('utf-8'))
        m = d.get('movie', {})
        print(f"MID {mid}: title={m.get('title')}, rating={m.get('rating')}, rating_source={m.get('rating_source')}, vote_count={m.get('vote_count')}")
        print(f"MID {mid} outer ratings: {d.get('ratings')}")
