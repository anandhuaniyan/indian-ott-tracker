import json
from app.services.tmdb.movie_service import TMDbMovieService

svc = TMDbMovieService()

QUERIES = [
    ("Uyir",), ("Sathyathil Sambhavichathu",), ("Pongala",), ("Swasam",),
    ("Kattalan",), ("Aroopi",), ("Envazhi Thanivazhi",), ("Amoeba",),
    ("Pluto 2026",), ("I Nobody",), ("Lurk",), ("Angam Attahasam",),
    ("Kenjira",), ("Ottamaram",), ("Ananthan Kaadu",), ("Pagida Kali",),
    ("Unmadham",), ("Varavu",), ("Thudakkam",), ("Bethlehem Kudumba Unit",),
    ("Corona Dhavan",), ("Pyaar Prema Kalyanam",), ("Sweety Naughty Crazy",),
    ("Jana Nayagan",), ("DC 2026 Arun Matheswaran",), ("GDN 2026 Madhavan",),
    ("Vishwanath And Sons",), ("Hi 2026 Nayanthara",), ("Lenin",),
    ("Oh Sukumari",), ("Vadala",), ("Mr Work From Home",),
    ("Mister Middle Class",), ("Srinivasa Mangapuram",), ("Chennai Love Story",),
    ("Raja The Raja",), ("Newton's 3rd Law",), ("Aakalirajyam",), ("Harudu",),
    ("Korean Kanakaraju",), ("Cocktail 2",), ("Bharat Bhhagya Viddhaata",),
    ("Welcome To The Jungle",), ("The Great Grand Superhero",), ("Gandhari",),
    ("Dhamaal 4",), ("Ghamasaan",), ("Lust Stories 3",), ("Cocaine 2026 Hindi",),
    ("September 21",), ("Karavali",), ("Awarapan 2",),
]

out = []
for q in QUERIES:
    query = q[0]
    try:
        data = svc.search_movie(query)
        results = (data or {}).get("results", [])[:4]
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