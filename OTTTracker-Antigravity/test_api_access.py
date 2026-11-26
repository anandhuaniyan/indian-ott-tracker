#!/usr/bin/env python
"""Test IMDb API access and alternative resolution methods."""

import sys
sys.path.insert(0, '/app')

import os
import re
from sqlalchemy import func, and_
from app.database.connection import SessionLocal
from app.models.movie import Movie
from app.models.movie_metadata import MovieRating, ExternalId

# Try to import IMDbPY or install it
try:
    from imdb import IMDb
    HAS_IMDBPY = True
except ImportError:
    HAS_IMDBPY = False

print("=== TESTING IMDB API ACCESS ===\n")
print(f"IMDbPY available: {HAS_IMDBPY}")

db = SessionLocal()

# Get a test movie from 2024 with TMDB ID
test_movie = db.query(Movie).filter(
    Movie.release_date == None,
    or_(func.extract('year', Movie.release_date) == 2024),
    Movie.tmdb_id.isnot(None),
    Movie.original_language.in_(['hi', 'ta', 'te', 'ml', 'kn']),
    ~Movie.id.in_(db.query(ExternalId.movie_id).filter(
        and_(
            ExternalId.provider == 'imdb',
            ExternalId.external_id.op('~')(r'^tt[0-9]{7,10}$')
        )
    ))
).first()

print(f"\nTest movie: {test_movie.title if test_movie else 'None'} ({test_movie.release_date.year if test_movie and test_movie.release_date else '?'})")
print(f"TMDB ID: {test_movie.tmdb_id if test_movie else 'None'}")

if test_movie:
    # Try TMDB external IDs API
    print("\n--- TMDB External IDs API ---")
    try:
        from app.services.tmdb.movie_service import TMDbMovieService
        tmdb = TMDbMovieService()
        
        external_ids = tmdb.get_movie_external_ids(test_movie.tmdb_id)
        print(f"TMDB external IDs response: {external_ids}")
        
        if external_ids and 'imdb_id' in external_ids:
            print(f"IMDb ID: {external_ids['imdb_id']}")
    except Exception as e:
        print(f"TMDB API error: {e}")

if not HAS_IMDBPY:
    print("\nIMDbPY not available for direct IMDb lookup.")
    print("Will need to use web search or TMDB external IDs.")

db.close()