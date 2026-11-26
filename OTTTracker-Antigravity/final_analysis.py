#!/usr/bin/env python
"""Final cleanup analysis and verification."""

import sys
sys.path.insert(0, '/app')

from sqlalchemy import func, and_
from app.database.connection import SessionLocal
from app.models.movie import Movie
from app.models.movie_metadata import MovieRating, ExternalId

db = SessionLocal()

print("=== FINAL CLEANUP ANALYSIS ===\n")

# Check for movies with BOTH 'imdb' and 'IMDb' source rows
movies_with_both = db.query(MovieRating.movie_id).filter(
    MovieRating.source == 'imdb',
    MovieRating.movie_id.in_(db.query(MovieRating.movie_id).filter(MovieRating.source == 'IMDb'))
).all()

print(f"Movies with BOTH 'imdb' and 'IMDb' rows: {len(movies_with_both)}")

# Check for empty 'IMDb' rows
empty_imdb = db.query(MovieRating).filter(
    MovieRating.source == 'IMDb',
    MovieRating.rating.is_(None)
).count()

print(f"Empty 'IMDb' rows (rating NULL): {empty_imdb}")

# Check for 'IMDb' rows where 'imdb' with valid rating exists
valid_imdb = db.query(MovieRating).filter(
    MovieRating.source == 'imdb',
    MovieRating.rating > 0,
    MovieRating.rating <= 10
).count()

print(f"Valid 'imdb' rows: {valid_imdb}")

# Final counts
total_movies = db.query(func.count(Movie.id)).scalar()
with_imdb_rating = db.query(func.count(func.distinct(
    MovieRating.movie_id
))).filter(
    and_(
        func.lower(MovieRating.source) == 'imdb',
        MovieRating.rating.isnot(None),
        MovieRating.rating > 0,
        MovieRating.rating <= 10
    )
).scalar()

missing_imdb_rating = total_movies - with_imdb_rating

print(f"\nFINAL DATABASE STATE:")
print(f"TOTAL_MOVIES: {total_movies}")
print(f"WITH_IMDB_RATING (case-insensitive): {with_imdb_rating}")
print(f"MISSING_IMDB_RATING: {missing_imdb_rating}")

# Movies without valid IMDb ID but with TMDB ID
without_imdb_id = db.query(func.count(Movie.id)).filter(
    Movie.tmdb_id.isnot(None),
    ~Movie.id.in_(db.query(ExternalId.movie_id).filter(
        and_(
            ExternalId.provider == 'imdb',
            ExternalId.external_id.op('~')(r'^tt[0-9]{7,10}$')
        )
    ))
).scalar()

print(f"WITHOUT_IMDB_ID (have TMDB): {without_imdb_id}")

# Missing rating breakdown
missing_with_id = db.query(func.count(Movie.id)).filter(
    Movie.id.in_(db.query(ExternalId.movie_id).filter(
        and_(
            ExternalId.provider == 'imdb',
            ExternalId.external_id.op('~')(r'^tt[0-9]{7,10}$')
        )
    )),
    Movie.id.notin_(db.query(MovieRating.movie_id).filter(
        and_(
            func.lower(MovieRating.source) == 'imdb',
            MovieRating.rating.isnot(None),
            MovieRating.rating > 0,
            MovieRating.rating <= 10
        )
    ))
).scalar() or 0

print(f"MISSING_RATING_WITH_VALID_IMDB_ID: {missing_with_id}")
print(f"MISSING_RATING_WITHOUT_IMDB_ID: {without_imdb_id}")

# Check for empty 'IMDb' rows that can be cleaned
empty_imdb_to_delete = db.query(MovieRating).filter(
    MovieRating.source == 'IMDb',
    MovieRating.rating.is_(None),
    MovieRating.movie_id.in_(db.query(MovieRating.movie_id).filter(
        MovieRating.source == 'imdb',
        MovieRating.rating.isnot(None),
        MovieRating.rating > 0,
        MovieRating.rating <= 10
    ))
).count()

print(f"\nEMPTY 'IMDb' ROWS TO DELETE: {empty_imdb_to_delete}")

db.close()
print("\n=== ANALYSIS COMPLETE ===")