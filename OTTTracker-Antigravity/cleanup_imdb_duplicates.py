#!/usr/bin/env python
"""Cleanup duplicate IMDb rating rows by removing empty 'IMDb' rows."""

from datetime import datetime, timezone
from sqlalchemy import func, and_
from app.database.connection import SessionLocal
from app.models.movie import Movie
from app.models.movie_metadata import MovieRating, ExternalId

db = SessionLocal()

print("=== IMDb Duplicate Cleanup - EXECUTING ===\n")

# Find empty 'IMDb' rows to delete
empty_imdb_rows = db.query(MovieRating).filter(
    MovieRating.source == 'IMDb',
    MovieRating.rating.is_(None)
).all()

deletion_count = 0
for row in empty_imdb_rows:
    valid_imdb = db.query(MovieRating).filter(
        MovieRating.movie_id == row.movie_id,
        func.lower(MovieRating.source) == 'imdb',
        MovieRating.rating.isnot(None),
        MovieRating.rating > 0,
        MovieRating.rating <= 10
    ).first()
    
    if valid_imdb:
        db.delete(row)
        deletion_count += 1

db.commit()

print(f"DELETED empty 'IMDb' rows: {deletion_count}")

# Verify final counts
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

# Source distribution after cleanup
sources = db.query(MovieRating.source, func.count(MovieRating.id)).group_by(MovieRating.source).all()
print(f"\nSource distribution after cleanup: {dict(sources)}")

# Movies without valid IMDb ID
without_imdb_id = db.query(func.count(Movie.id)).filter(
    ~Movie.id.in_(db.query(ExternalId.movie_id).filter(
        and_(
            func.lower(ExternalId.provider) == 'imdb',
            ExternalId.external_id.op('~')(r'^tt[0-9]{7,10}$')
        )
    )
)).scalar()

# Movies with valid IMDb ID but no rating
missing_rating_with_id = db.query(func.count(Movie.id)).filter(
    Movie.id.in_(db.query(ExternalId.movie_id).filter(
        and_(
            func.lower(ExternalId.provider) == 'imdb',
            ExternalId.external_id.op('~')(r'^tt[0-9]{7,10}$')
        )
    )),
    ~Movie.id.in_(db.query(MovieRating.movie_id).filter(
        and_(
            func.lower(MovieRating.source) == 'imdb',
            MovieRating.rating.isnot(None),
            MovieRating.rating > 0,
            MovieRating.rating <= 10
        )
    ))
).scalar()

print(f"\n=== FINAL COUNTS AFTER CLEANUP ===")
print(f"TOTAL_MOVIES: {total_movies}")
print(f"WITH_IMDB_RATING: {with_imdb_rating}")
print(f"MISSING_IMDB_RATING: {missing_imdb_rating}")
print(f"WITHOUT_VALID_IMDB_ID: {without_imdb_id}")
print(f"MISSING_RATING_WITH_VALID_IMDB_ID: {missing_rating_with_id}")
print(f"MISSING_RATING_WITHOUT_IMDB_ID: {without_imdb_id}")

# Verify no duplicates remain
duplicate_count = db.query(
    MovieRating.movie_id
).filter(
    func.lower(MovieRating.source) == 'imdb'
).group_by(
    MovieRating.movie_id
).having(
    func.count(MovieRating.id) > 1
).all()

print(f"\nMOVIES_WITH_MULTIPLE_IMDB_ROWS: {len(duplicate_count)}")

db.close()
print("\n=== CLEANUP COMPLETE ===")