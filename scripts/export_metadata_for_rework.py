import json
import os
from datetime import date
from app.database.connection import SessionLocal
from app.models.movie import Movie
from app.models.ott_availability import OttAvailability
from app.services.languages import language_name

REWORK_IDS = [
    6305, 3907, 47991, 47809, 7568, 48182, 48280,
    48371, 6310, 45034, 6165, 45961, 6466, 44228, 12348, 6303, 12327,
    48382, 48381, 48279, 48277, 48278, 16079, 15836, 15597, 15498, 14801,
    14566, 14532, 14521, 47722, 16785,
    12471, 12510, 12967, 7008, 12311, 12333, 12340, 8909, 9304, 7959, 12509
]

seen = set()
unique_ids = [x for x in REWORK_IDS if not (x in seen or seen.add(x))]

db = SessionLocal()
today = date(2026, 10, 15)
tomorrow = date(2026, 10, 16)

items = []
for mid in unique_ids:
    movie = db.get(Movie, mid)
    if not movie:
        continue
        
    year = str(movie.release_date.year) if movie.release_date else "2026"
    lang = language_name(movie.original_language) or (movie.original_language.upper() if movie.original_language else "Indian")
    genres = ", ".join([g.name for g in movie.genres[:2]]) if movie.genres else "Drama"
    
    if movie.theatrical_release_date == tomorrow:
        status_text = "In Theatres Tomorrow"
    elif movie.theatrical_release_date and movie.theatrical_release_date > today:
        status_text = f"In Theatres {movie.theatrical_release_date.strftime('%b %d')}"
    else:
        avails = db.query(OttAvailability).filter_by(movie_id=movie.id).all()
        if avails:
            prov = avails[0].provider
            for a in avails:
                if a.provider and a.status in ("available", "confirmed"):
                    prov = a.provider
                    break
            status_text = f"Now Streaming on {prov}"
        else:
            status_text = "Coming Soon to OTT"
            
    items.append({
        "id": movie.id,
        "title": movie.title,
        "year": year,
        "language": lang,
        "genres": genres,
        "status_text": status_text
    })

db.close()

print("METADATA_JSON_START")
print(json.dumps(items, indent=2))
print("METADATA_JSON_END")
