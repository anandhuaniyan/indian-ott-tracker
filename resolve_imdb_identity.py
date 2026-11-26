#!/usr/bin/env python
"""IMDb Identity Resolution for 20 test movies using TMDB API."""

import re
from datetime import datetime, timezone
from sqlalchemy import func, or_, and_

from app.database.connection import SessionLocal
from app.models.movie import Movie
from app.models.movie_metadata import MovieRating, ExternalId
from app.services.tmdb.movie_service import TMDbMovieService

IMDB_ID_PATTERN = re.compile(r'^tt\d{7,10}$')

db = SessionLocal()

print("=== IMDb IDENTITY RESOLUTION TEST ===\n")

# Select older movies that are more likely to have IMDb IDs
# Priority: 2024 or earlier, Indian languages first
indian_languages = ('ml', 'ta', 'te', 'hi', 'kn')

movies = (
    db.query(Movie)
    .filter(
        Movie.tmdb_id.isnot(None),
        ~Movie.id.in_(db.query(ExternalId.movie_id).filter(
            and_(
                ExternalId.provider == 'imdb',
                ExternalId.external_id.op('~')(r'^tt[0-9]{7,10}$')
            )
        )),
        or_(
            Movie.release_date.is_(None),
            func.extract('year', Movie.release_date) <= 2024
        )
    )
    .all()
)

# Sort in Python instead of SQL
movies = sorted(movies, key=lambda m: (
    m.release_date or datetime.max,
    0 if m.original_language in indian_languages else 1,
    m.title
))[:20]

print(f"Processing {len(movies)} movies (2024 and earlier)...\n")

tmdb = TMDbMovieService()
results = {
    'resolved': [],
    'no_imdb_id': [],
    'errors': [],
    'already_has_id': []
}

for m in movies:
    if not m.tmdb_id:
        results['errors'].append({'movie_id': m.id, 'error': 'No TMDB ID'})
        print(f"Movie {m.id} ({m.title}): NO TMDB_ID - skipping")
        continue
    
    year = m.release_date.year if m.release_date else 'Unknown'
    print(f"Processing {m.title} ({year}) - TMDB: {m.tmdb_id}, Lang: {m.original_language}")
    
    try:
        external_ids = tmdb.get_movie_external_ids(m.tmdb_id)
        imdb_id = external_ids.get('imdb_id') if external_ids else None
        
        if imdb_id and IMDB_ID_PATTERN.match(str(imdb_id)):
            existing = db.query(ExternalId).filter(
                and_(
                    ExternalId.movie_id == m.id,
                    ExternalId.provider == 'imdb',
                    ExternalId.external_id == str(imdb_id)
                )
            ).first()
            
            if existing:
                results['already_has_id'].append({
                    'movie_id': m.id,
                    'title': m.title,
                    'imdb_id': imdb_id,
                    'note': 'Already linked'
                })
                print(f"  -> IMDb ID ALREADY EXISTS: {imdb_id}")
            else:
                ext_id = ExternalId(
                    movie_id=m.id,
                    provider='imdb',
                    external_id=str(imdb_id),
                    source_url=f'https://www.imdb.com/title/{imdb_id}/'
                )
                db.add(ext_id)
                db.commit()
                
                results['resolved'].append({
                    'movie_id': m.id,
                    'title': m.title,
                    'imdb_id': imdb_id
                })
                print(f"  -> RESOLVED: {imdb_id}")
        else:
            results['no_imdb_id'].append({
                'movie_id': m.id,
                'title': m.title,
                'tmdb_id': m.tmdb_id,
                'imdb_id_returned': imdb_id
            })
            print(f"  -> NO IMDB ID in TMDB: {imdb_id}")
            
    except Exception as e:
        results['errors'].append({'movie_id': m.id, 'error': str(e)})
        print(f"  -> ERROR: {e}")

# Summary
print("\n" + "="*60)
print("RESOLUTION SUMMARY:")
print("="*60)
print(f"RESOLVED: {len(results['resolved'])}")
print(f"NO_IMDB_ID: {len(results['no_imdb_id'])}")
print(f"ALREADY_HAS_ID: {len(results['already_has_id'])}")
print(f"ERRORS: {len(results['errors'])}")

print("\n--- RESOLVED MOVIES ---")
for r in results['resolved']:
    print(f"Movie_ID: {r['movie_id']}, Title: {r['title']}, IMDb_ID: {r['imdb_id']}")

print("\n--- NO IMDB ID FROM TMDB ---")
for r in results['no_imdb_id']:
    print(f"Movie_ID: {r['movie_id']}, Title: {r['title']}, TMDB_ID: {r['tmdb_id']}")

db.close()
print("\n=== COMPLETE ===")