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
    
    # Query movies added today
    movies = (
        db.query(Movie)
        .filter(func.date(Movie.created_at) == today)
        .order_by(Movie.id.desc())
        .all()
    )
    
    print(f"Total movies added to website today ({today}): {len(movies)}\n")
    
    # Language breakdown
    from collections import Counter
    lang_counter = Counter(m.original_language for m in movies)
    print("Language breakdown of movies added today:")
    for lang, count in lang_counter.most_common():
        print(f"  {lang or 'Unknown'}: {count}")

    indian_langs = {"hi", "ml", "ta", "te", "kn", "bn", "mr", "gu", "pa"}
    indian_movies = [m for m in movies if m.original_language in indian_langs]
    print(f"\nIndian movies added today: {len(indian_movies)}")
    for i, m in enumerate(indian_movies, 1):
        print(f"  {i:2d}. [ID {m.id}] \"{m.title}\" ({m.release_date}) - Lang: {m.original_language} - Poster: {m.poster_path}")
            
    print(f"Movies added today WITH active OTT availability: {len(with_ott)}")
    for i, m in enumerate(with_ott, 1):
        print(f"  {i:2d}. [ID {m['id']}] \"{m['title']}\" -> {m['ott_providers']} (Lang: {m['language']})")
        
    print(f"\nMovies added today WITHOUT OTT records (upcoming / catalog sync): {len(without_ott)}")
    print("Sample 20:")
    for i, m in enumerate(without_ott[:20], 1):
        print(f"  {i:2d}. [ID {m['id']}] \"{m['title']}\" ({m['release_date']}) (Lang: {m['language']})")
        
    db.close()

if __name__ == "__main__":
    main()
