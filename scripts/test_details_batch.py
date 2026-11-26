import urllib.request, json

test_ids = [52920, 40089, 40243, 54423, 53295, 41173, 51297, 6310, 6167, 44219, 12328, 45962, 42739, 40125, 39928, 12299, 113, 12301]
for mid in test_ids:
    url = f"https://otttracker.in/api/v1/movies/{mid}/detail"
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            d = json.loads(resp.read().decode("utf-8"))
            m = d.get("movie", {})
            title = m.get("title")
            plat = m.get("ott_platform")
            m_rat = m.get("rating")
            m_src = m.get("rating_source")
            outer_rat = d.get("ratings")
            imdb_in_outer = [r for r in (outer_rat or []) if r.get("source") == "IMDb"]
            cast = [c.get("name") for c in d.get("cast", [])[:3]]
            director = [c.get("name") for c in d.get("crew", []) if c.get("job") == "Director"]
            print(f"ID {mid}: {title} | Plat: {plat} | InnerRat: {m_rat} ({m_src}) | OuterIMDb: {imdb_in_outer} | Cast: {cast} | Dir: {director}")
    except Exception as e:
        print(f"ID {mid} failed: {e}")
