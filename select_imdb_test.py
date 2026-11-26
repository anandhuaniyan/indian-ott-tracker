#!/usr/bin/env python
"""Select 20 test movies for IMDb identity resolution."""

from sqlalchemy import func, or_, and_
from app.database.connection import SessionLocal
from app.models.movie import Movie
from app.models.movie_metadata import MovieRating, ExternalId

db = SessionLocal()

# Select 20 movies: IMDb ID missing, TMDB ID exists, rating missing
# Prefer 2026 and Indian languages

print("=== SELECTING 20 TEST MOVIES FOR IMDb IDENTITY RESOLUTION ===\n")

# Find movies missing IMDb ID but with TMDB ID
movies_missing_imdb_id = (
    db.query(Movie)
    .filter(
        Movie.tmdb_id.isnot(None),
        ~Movie.id.in_(db.query(ExternalId.movie_id).filter(
            and_(
                func.lower(ExternalId.provider) == 'imdb',
                ExternalId.external_id.op('~')(r'^tt[0-9]{7,10}$')
            )
        ))
    )
    .order_by(
        func.coalesce(Movie.theatrical_release_date, Movie.release_date).desc()
    )
    .limit(20)
    .all()
)

print(f"SELECTED {len(movies_missing_imdb_id)} movies:\n")
for m in movies_missing_imdb_id:
    year = m.release_date.year if m.release_date else 'Unknown'
    print(f"Movie_ID: {m.id}")
    print(f"  Title: {m.title}")
    print(f"  Year: {year}")
    print(f"  Language: {m.original_language}")
    print(f"  TMDB_ID: {m.tmdb_id}")

# Save to JSON for processing
import json
import os

test_movies = []
for m in movies_missing_imdb_id:
    test_movies.append({
        'movie_id': m.id,
        'title': m.title,
        'original_title': m.original_title,
        'year': m.release_date.year if m.release_date else None,
        'language': m.original_language,
        'tmdb_id': m.tmdb_id
    })

with open('imdb_identity_20_test.json', 'w', encoding='utf-8') as f:
    json.dump(test_movies, f, ensure_ascii=False, indent=2)

print(f"\nSaved {len(test_movies)} movies to imdb_identity_20_test.json")

db.close()