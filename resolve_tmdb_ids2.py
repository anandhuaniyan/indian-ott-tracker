import json
from app.services.tmdb.movie_service import TMDbMovieService

svc = TMDbMovieService()

QUERIES = [
    ("Envazhi Thanivazhi",), ("Pluto",), ("Amoeba Malayalam",),
    ("DC Tamil 2026 Arun Matheswaran",), ("GDN",), ("GDN Madhavan",),
    ("Hi",), ("Aakali Rajyam",), ("Cocaine 2026",), ("Cocaine",),
    ("Aakalirajyam",), ("Kattalan 2026",),
]

out = []
for q in QUERIES:
    query = q[0]
    try:
        data = svc.search_movie(query)
        results = (data or {}).get("results", [])[:6]
        rows = [
            {
                "id": r.get("id"),
                "title": r.get("title"),
                "orig": r.get("original_title"),
                "rel": r.get("release_date"),
                "lang": r.get("original_language"),
            }
            for r in results
        ]
        out.append({"query": query, "results": rows})
    except Exception as e:
        out.append({"query": query, "error": str(e)})

print(json.dumps(out, indent=2, ensure_ascii=False))