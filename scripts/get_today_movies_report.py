import sys
sys.path.insert(0, ".")
from datetime import date
from sqlalchemy import func
from app.database.connection import SessionLocal
from app.models.movie import Movie
from app.models.ott_availability import OttAvailability

def main():
    db = SessionLocal()
    today = date(2026, 10, 14)
    movies = (
        db.query(Movie)
        .filter(func.date(Movie.created_at) == today)
        .order_by(Movie.id.desc())
        .all()
    )
    
    print(f"Total Movies Added Today ({today}): {len(movies)}")
    
    # Categorize by language family
    indian_codes = {"hi", "ml", "ta", "te", "kn", "bn", "mr", "gu", "pa"}
    indian_movies = []
    intl_movies = []
    
    for m in movies:
        item = {
            "id": m.id,
            "title": m.title,
            "original_title": m.original_title,
            "lang": m.original_language,
            "release_date": str(m.release_date),
            "poster_path": m.poster_path,
            "popularity": m.popularity,
            "genres": [g.name for g in m.genres] if m.genres else [],
            "tmdb_id": m.tmdb_id,
        }
        if m.original_language in indian_codes:
            indian_movies.append(item)
        else:
            intl_movies.append(item)
            
    print(f"\n--- INDIAN MOVIES ADDED TODAY ({len(indian_movies)}) ---")
    for m in indian_movies:
        print(f"ID {m['id']}: '{m['title']}' | Lang: {m['lang']} | Release: {m['release_date']} | Genres: {m['genres']} | Poster: {m['poster_path']}")
        
    print(f"\n--- INTERNATIONAL / OTHER MOVIES ADDED TODAY ({len(intl_movies)}) ---")
    from collections import Counter
    counts = Counter(m['lang'] for m in intl_movies)
    for lang, c in counts.most_common():
        print(f"  Language '{lang or 'Unknown'}': {c} movies")
        
    print(f"\nSample of latest 15 International additions:")
    for m in intl_movies[:15]:
        print(f"ID {m['id']}: '{m['title']}' ({m['lang']}) | Release: {m['release_date']} | Poster: {m['poster_path']}")

    db.close()

if __name__ == "__main__":
    main()
