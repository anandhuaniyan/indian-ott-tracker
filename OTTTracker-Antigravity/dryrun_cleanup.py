#!/usr/bin/env python
"""Dry-run analysis for cleaning up duplicate IMDb rating rows."""

from sqlalchemy import func, and_, or_
from app.database.connection import SessionLocal
from app.models.movie import Movie
from app.models.movie_metadata import MovieRating, ExternalId

db = SessionLocal()

print("=== DRY RUN: IMDb Duplicate Cleanup Analysis ===\n")

# Find empty 'IMDb' rows (rating/votes NULL) that have a valid 'imdb' row
empty_imdb_rows = db.query(MovieRating).filter(
    MovieRating.source == 'IMDb',
    MovieRating.rating.is_(None)
).all()

rows_to_delete = []
for row in empty_imdb_rows:
    valid_imdb = db.query(MovieRating).filter(
        MovieRating.movie_id == row.movie_id,
        func.lower(MovieRating.source) == 'imdb',
        MovieRating.rating.isnot(None),
        MovieRating.rating > 0,
        MovieRating.rating <= 10
    ).first()
    
    if valid_imdb:
        movie = db.query(Movie).filter(Movie.id == row.movie_id).first()
        ext_id = db.query(ExternalId).filter(
            ExternalId.movie_id == row.movie_id,
            ExternalId.provider == 'imdb'
        ).first()
        rows_to_delete.append({
            'movie_id': row.movie_id,
            'title': movie.title,
            'imdb_id': ext_id.external_id if ext_id else 'N/A',
            'valid_rating': valid_imdb.rating,
            'valid_votes': valid_imdb.vote_count,
            'empty_row_updated': row.updated_at,
            'empty_source': row.source,
        })

print(f"Empty 'IMDb' rows (rating NULL) to DELETE (has valid 'imdb'): {len(rows_to_delete)}")

# Show some examples
if rows_to_delete:
    print("\n--- SAMPLE MOVIES (showing first 10) ---")
    for item in rows_to_delete[:10]:
        print(f"\nMovie: {item['title']}")
        print(f"  IMDb ID: {item['imdb_id']}")
        print(f"  Valid row: source='imdb', rating={item['valid_rating']}, votes={item['valid_votes']}")
        print(f"  Empty row to delete: source={item['empty_source']}, updated={item['empty_row_updated']}")

# Check for 'IMDb' rows with actual ratings (potential conflicts)
rated_imdb_rows = db.query(MovieRating).filter(
    MovieRating.source == 'IMDb',
    MovieRating.rating.isnot(None),
    MovieRating.rating > 0,
    MovieRating.rating <= 10
).all()

print(f"\n'IMDb' rows WITH valid ratings: {len(rated_imdb_rows)}")
if rated_imdb_rows:
    conflicting_movies = []
    for row in rated_imdb_rows:
        valid_imdb = db.query(MovieRating).filter(
            MovieRating.movie_id == row.movie_id,
            func.lower(MovieRating.source) == 'imdb',
            MovieRating.source == 'imdb',
            MovieRating.rating.isnot(None),
            MovieRating.rating > 0,
            MovieRating.rating <= 10
        ).first()
        
        if valid_imdb and valid_imdb.rating != row.rating:
            movie = db.query(Movie).filter(Movie.id == row.movie_id).first()
            conflicting_movies.append({
                'movie_id': row.movie_id,
                'title': movie.title,
                'rating_row_a': valid_imdb.rating,
                'rating_row_b': row.rating,
            })
    
    print(f"Movies with ACTUAL RATING CONFLICTS (different values): {len(conflicting_movies)}")
    if conflicting_movies:
        print("\n--- SAMPLE CONFLICTS ---")
        for cm in conflicting_movies[:5]:
            print(f"Movie: {cm['title']}, 'imdb'={cm['rating_row_a']}, 'IMDb'={cm['rating_row_b']}")

# Final summary
print("\n=== FINAL COUNTS ===")

total_movies = db.query(func.count(Movie.id)).scalar()

# Movies with ANY valid IMDb rating (case-insensitive)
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

# Movies without valid IMDb ID
without_imdb_id = db.query(func.count(Movie.id)).filter(
    ~Movie.id.in_(db.query(ExternalId.movie_id)
                  .filter(
                      and_(
                          func.lower(ExternalId.provider) == 'imdb',
                          ExternalId.external_id.op('~')(r'^tt[0-9]{7,10}$')
                      )
                  )
    )
).scalar()

print(f"TOTAL_MOVIES: {total_movies}")
print(f"WITH_IMDB_RATING (case-insensitive, valid 0-10): {with_imdb_rating}")
print(f"MISSING_IMDB_RATING: {missing_imdb_rating}")
print(f"WITHOUT_VALID_IMDB_ID: {without_imdb_id}")
print(f"MISSING_RATING_WITH_VALID_IMDB_ID: {missing_rating_with_id if 'missing_rating_with_id' in dir() else 'N/A'}")

db.close()
print("\n=== DRY RUN COMPLETE ===")