#!/usr/bin/env python
"""Final cleanup: process all remaining 'imdb' rows and empty placeholders."""

import sys
sys.path.insert(0, '/app')

from sqlalchemy import func, and_
from app.database.connection import SessionLocal
from app.models.movie import Movie
from app.models.movie_metadata import MovieRating, ExternalId

db = SessionLocal()

print("=== FINAL IMDb SOURCE NORMALIZATION ===\n")

# Step 1: Find and delete empty 'IMDb' placeholder rows that have valid 'IMDb' rows
print("Step 1: Cleaning empty 'IMDb' placeholders...")
empty_imdb_rows = db.query(MovieRating).filter(
    MovieRating.source == 'IMDb',
    MovieRating.rating.is_(None)
).all()

deleted_empty = 0
for row in empty_imdb_rows:
    db.delete(row)
    deleted_empty += 1

if deleted_empty > 0:
    db.commit()
print(f"Deleted empty 'IMDb' placeholders: {deleted_empty}")

# Step 2: Rename all remaining 'imdb' source rows to 'IMDb'
print("\nStep 2: Renaming 'imdb' -> 'IMDb'...")
from sqlalchemy import update
stmt = update(MovieRating).where(MovieRating.source == 'imdb').values(source='IMDb')
result = db.execute(stmt)
db.commit()
print(f"Renamed: {result.rowcount}")

# Final verification
print("\n=== FINAL VERIFICATION ===")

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

# Source distribution
sources = db.query(MovieRating.source, func.count(MovieRating.id)).group_by(MovieRating.source).all()

print(f"TOTAL_MOVIES: {total_movies}")
print(f"WITH_IMDB_RATING: {with_imdb_rating}")
print(f"MISSING_IMDB_RATING: {missing_imdb_rating}")
print(f"\nSource distribution: {dict(sources)}")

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

print(f"\nIMDb Queue Status:")
print(f"  MISSING_RATING_WITH_VALID_IMDB_ID: {missing_with_id}")
print(f"  MISSING_RATING_WITHOUT_IMDB_ID: {without_imdb_id}")

db.close()
print("\n=== NORMALIZATION COMPLETE ===")