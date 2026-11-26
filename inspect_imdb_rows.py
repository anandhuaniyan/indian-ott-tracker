#!/usr/bin/env python
"""Inspect remaining 'IMDb' source rows."""

import sys
sys.path.insert(0, '/app')

from app.database.connection import SessionLocal
from app.models.movie_metadata import MovieRating

db = SessionLocal()

print("=== INSPECTING REMAINING 'IMDb' ROWS ===\n")

# Get samples of 'IMDb' rows
imdb_rows = db.query(MovieRating).filter(
    MovieRating.source == 'IMDb'
).limit(30).all()

print(f"Sample 'IMDb' rows ({len(imdb_rows)} shown):")
for r in imdb_rows:
    print(f"  movie_id={r.movie_id}, rating={r.rating}, votes={r.vote_count}, status={r.status}, updated={r.updated_at}")

# Count by rating pattern
with_rating = db.query(MovieRating).filter(
    MovieRating.source == 'IMDb',
    MovieRating.rating.isnot(None)
).count()

null_rating = db.query(MovieRating).filter(
    MovieRating.source == 'IMDb',
    MovieRating.rating.is_(None)
).count()

zero_rating = db.query(MovieRating).filter(
    MovieRating.source == 'IMDb',
    MovieRating.rating == 0
).count()

print(f"\n'IMDb' rows breakdown:")
print(f"  WITH rating: {with_rating}")
print(f"  NULL rating: {null_rating}")
print(f"  ZERO rating: {zero_rating}")

# Get movie titles for sample
from app.models.movie import Movie
sample_movie_ids = [r.movie_id for r in imdb_rows[:5]]
movies = db.query(Movie.title, Movie.release_date).filter(Movie.id.in_(sample_movie_ids)).all()
print(f"\nSample movie titles: {[m[0] for m in movies]}")

db.close()