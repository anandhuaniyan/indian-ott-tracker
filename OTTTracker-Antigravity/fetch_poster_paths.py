"""Fetch correct TMDB poster_path for each CineGuess movie from the production DB."""
import re
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault("DATABASE_URL", "")

from app.database.connection import SessionLocal
from app.models.movie import Movie
from sqlalchemy import func

TITLES = [
    "Manjummel Boys", "Aavesham", "Drishyam", "Premalu", "Bramayugam",
    "Kumbalangi Nights", "Lucifer", "Minnal Murali", "Thallumaala", "2018",
    "Aadujeevitham", "Nna Thaan Case Kodu", "RRR", "Baahubali: The Beginning",
    "Pushpa: The Rise", "Kalki 2898 AD", "Hanu-Man", "Sita Ramam", "Eega",
    "Arjun Reddy", "Uppena", "Maharshi", "Vikram", "Leo", "Jailer", "Kaithi",
    "Ponniyin Selvan: I", "Master", "96", "Pariyerum Perumal", "Vada Chennai",
    "Meyaadha Maan", "Jawan", "Stree 2", "12th Fail", "3 Idiots", "Dangal",
    "Andhadhun", "Tumbbad", "Gangs of Wasseypur", "Sholay", "Article 15",
    "Piku", "Brahmastra: Part One \u2013 Shiva", "K.G.F: Chapter 1", "Kantara",
    "777 Charlie", "Ulidavaru Kandanthe", "Garuda Gamana Vrishabha Vahana",
    "Gangs of Wasseypur \u2013 Part 2", "Dil Chahta Hai", "Lagaan",
    "Taare Zameen Par", "Queen", "Vikramarkudu", "Jersey", "Mahanati",
    "Angamaly Diaries", "Malik", "How Old Are You",
]

db = SessionLocal()
print("TMDB poster paths from production DB:\n")
not_found = []
for title in TITLES:
    movie = (
        db.query(Movie)
        .filter(func.lower(Movie.title) == title.lower())
        .order_by(Movie.vote_count.desc().nulls_last())
        .first()
    )
    if movie and movie.poster_path:
        print(f'  "{title}": "{movie.poster_path}",')
    else:
        # Try partial match
        movie2 = (
            db.query(Movie)
            .filter(Movie.title.ilike(f"%{title.split(':')[0].strip()}%"))
            .order_by(Movie.vote_count.desc().nulls_last())
            .first()
        )
        if movie2 and movie2.poster_path:
            print(f'  "{title}" (matched as {movie2.title!r}): "{movie2.poster_path}",')
        else:
            print(f'  "{title}": NOT FOUND')
            not_found.append(title)

db.close()
print(f"\nNot found: {len(not_found)}")
for t in not_found:
    print(f"  - {t}")
