#!/usr/bin/env python
"""Cleanup empty 'IMDb' rows."""

import sys
sys.path.insert(0, '/app')

from sqlalchemy import func, and_
from app.database.connection import SessionLocal
from app.models.movie import Movie
from app.models.movie_metadata import MovieRating, ExternalId

db = SessionLocal()

print("=== CLEANING UP EMPTY IMDb ROWS ===\n")

# Find movies with both 'imdb' (valid) and 'IMDb' (empty) rows
movies_with_empty_imdb = db.query(MovieRating).filter(
    MovieRating.source == 'IMDb',
    MovieRating.rating.is_(None),
    MovieRating.movie_id.in_(db.query(MovieRating.movie_id).filter(
        MovieRating.source == 'imdb',
        MovieRating.rating.isnot(None),
        MovieRating.rating > 0,
        MovieRating.rating <= 10
    ))
).all()

print(f"Empty 'IMDb' rows to delete: {len(movies_with_empty_imdb)}")

deleted = 0
for row in movies_with_empty_imdb:
    db.delete(row)
    deleted += 1

if deleted > 0:
    db.commit()
    print(f"Deleted: {deleted} rows")
else:
    db.close()
    print("Nothing to delete")

# Verify
db = SessionLocal()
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

missing = total_movies - with_imdb_rating

# Count empty IMDb rows remaining
empty_remaining = db.query(MovieRating).filter(
    MovieRating.source == 'IMDb',
    MovieRating.rating.is_(None)
).count()

print(f"\nAFTER CLEANUP:")
print(f"TOTAL_MOVIES: {total_movies}")
print(f"WITH_IMDB_RATING: {with_imdb_rating}")
print(f"MISSING_IMDB_RATING: {missing}")
print(f"EMPTY 'IMDb' ROWS REMAINING: {empty_remaining}")

db.close()
print("\n=== CLEANUP COMPLETE ===")