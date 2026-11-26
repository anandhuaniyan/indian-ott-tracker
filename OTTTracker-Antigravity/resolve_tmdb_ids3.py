import json
from app.services.tmdb.movie_service import TMDbMovieService

svc = TMDbMovieService()

for q in ["DC", "DC 2026", "D.C. 2026 Tamil", "Devadas Darshan"]:
    try:
        data = svc.search_movie(q)
        rows = [
            {"id": r.get("id"), "title": r.get("title"), "rel": r.get("release_date"), "lang": r.get("original_language")}
            for r in (data or {}).get("results", [])[:6]
        ]
        print("Q:", q, json.dumps(rows, ensure_ascii=False))
    except Exception as e:
        print("Q:", q, "ERR", e)

try:
    m = svc.get_movie(385594)
    print("Amoeba385594:", json.dumps({k: m.get(k) for k in ("title", "original_title", "release_date", "original_language")}, ensure_ascii=False))
except Exception as e:
    print("Amoeba ERR", e)

IDS = [1451486,1720240,1429311,1763697,1065834,1616268,385594,1444088,1339676,1473603,1531823,752932,1326891,1753739,1545486,1542187,1506736,1508168,1020358,1538273,1629469,1235877,1489543,1408162,1314279,1408170,1592679,1733512,1749087,1732324,1577326,1443136,1734011,1740614,1757305,1423253,1392469,1351908,1169516,1653208,1355228,1303331,1372059,1451944,1763900,1747494,1215812,1444466]
out = {}
for mid in IDS:
    try:
        e = svc.get_movie_external_ids(mid)
        out[mid] = e.get("imdb_id")
    except Exception as ex:
        out[mid] = "ERR"
print(json.dumps(out))