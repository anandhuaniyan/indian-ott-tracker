from sqlalchemy import func, case
from app.database.connection import SessionLocal
from app.models.movie import Movie
from app.models.movie_metadata import MovieRating, ExternalId

db = SessionLocal()

print("--- 1. MovieRating sources ---")
sources = (
    db.query(
        MovieRating.source,
        func.count(MovieRating.id),
        func.sum(case((MovieRating.rating.isnot(None), 1), else_=0)),
        func.sum(case(((MovieRating.rating > 0) & (MovieRating.rating <= 10), 1), else_=0)),
    )
    .group_by(MovieRating.source)
    .all()
)
for src, total, non_null, valid in sources:
    print(f"SOURCE: {src!r} | TOTAL: {total} | NON_NULL: {non_null} | VALID_0_10: {valid}")

print("\n--- 2. Counts with different definitions ---")
total_movies = db.query(func.count(Movie.id)).scalar()
print("TOTAL_MOVIES:", total_movies)

# Definition A: any valid rating row
with_rating_a = (
    db.query(func.count(func.distinct(MovieRating.movie_id)))
    .filter(MovieRating.rating > 0, MovieRating.rating <= 10)
    .scalar()
)
print("A_ANY_VALID_RATING_ROW WITH_RATING:", with_rating_a, "MISSING:", total_movies - with_rating_a)

# Definition B: exact source 'IMDb'
with_rating_b = (
    db.query(func.count(func.distinct(MovieRating.movie_id)))
    .filter(MovieRating.source == 'IMDb', MovieRating.rating > 0, MovieRating.rating <= 10)
    .scalar()
)
print("B_EXACT_SOURCE_IMDb WITH_RATING:", with_rating_b, "MISSING:", total_movies - with_rating_b)

# Definition C: case-insensitive imdb
with_rating_c = (
    db.query(func.count(func.distinct(MovieRating.movie_id)))
    .filter(func.lower(MovieRating.source) == 'imdb', MovieRating.rating > 0, MovieRating.rating <= 10)
    .scalar()
)
print("C_CASE_INSENSITIVE_IMDB WITH_RATING:", with_rating_c, "MISSING:", total_movies - with_rating_c)

# Definition D: app admin definition (func.lower(MovieRating.source) == "imdb", MovieRating.rating.is_not(None))
with_rating_d = (
    db.query(func.count(func.distinct(MovieRating.movie_id)))
    .filter(func.lower(MovieRating.source) == 'imdb', MovieRating.rating.is_not(None))
    .scalar()
)
print("D_APPLICATION_CANONICAL_IMDB WITH_RATING:", with_rating_d, "MISSING:", total_movies - with_rating_d)

print("\n--- 3. Checking discrepancy samples between C and B ---")
discrepancy_rows = (
    db.query(MovieRating)
    .filter(func.lower(MovieRating.source) == 'imdb', MovieRating.source != 'IMDb')
    .limit(25)
    .all()
)
print(f"Rows where lower(source) == 'imdb' but source != 'IMDb': {len(discrepancy_rows)}")
for r in discrepancy_rows:
    print(f"movie_id={r.movie_id}, source={r.source!r}, rating={r.rating}, votes={r.vote_count}")

print("\n--- 4. Checking duplicate/multiple rating rows ---")
multi_rows = (
    db.query(MovieRating.movie_id, func.count(MovieRating.id))
    .filter(func.lower(MovieRating.source) == 'imdb')
    .group_by(MovieRating.movie_id)
    .having(func.count(MovieRating.id) > 1)
    .all()
)
print(f"MOVIES_WITH_MULTIPLE_IMDB_RATING_ROWS: {len(multi_rows)}")

db.close()
