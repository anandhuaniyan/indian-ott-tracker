from sqlalchemy import func, desc
from app.database.connection import SessionLocal
from app.models.movie import Movie
from app.models.movie_metadata import MovieRating, ExternalId

db = SessionLocal()

print("--- STEP 1: CORRECT DUPLICATE CLASSIFICATION ---")

# Get all movies with multiple IMDb rating rows
movie_row_counts = (
    db.query(MovieRating.movie_id, func.count(MovieRating.id))
    .filter(func.lower(MovieRating.source) == 'imdb')
    .group_by(MovieRating.movie_id)
    .having(func.count(MovieRating.id) > 1)
    .all()
)

print(f"Movies with multiple IMDb rating rows: {len(movie_row_counts)}")

# Classification counters
valid_plus_empty = 0
identical_valid = 0
same_rating_different_votes = 0
different_valid_ratings = 0
both_empty = 0
more_than_two = 0
other_patterns = 0

examples = {'different_valid': []}

for movie_id, count in movie_row_counts:
    rows = (
        db.query(MovieRating)
        .filter(MovieRating.movie_id == movie_id, func.lower(MovieRating.source) == 'imdb')
        .order_by(MovieRating.updated_at.desc())
        .all()
    )
    
    if len(rows) > 2:
        more_than_two += 1
        continue
    
    if len(rows) == 2:
        r1, r2 = rows[0], rows[1]
        
        # Check if each row has valid rating
        r1_valid = r1.rating is not None and 0 < r1.rating <= 10
        r2_valid = r2.rating is not None and 0 < r2.rating <= 10
        
        if r1_valid and not r2_valid:
            valid_plus_empty += 1
        elif r2_valid and not r1_valid:
            valid_plus_empty += 1
        elif r1_valid and r2_valid:
            if r1.rating == r2.rating and r1.vote_count == r2.vote_count:
                if r1.source != r2.source:
                    identical_valid += 1
                else:
                    other_patterns += 1
            elif r1.rating == r2.rating:
                same_rating_different_votes += 1
            else:
                different_valid_ratings += 1
                if len(examples['different_valid']) < 10:
                    examples['different_valid'].append((movie_id, [r1, r2]))
        else:  # both empty
            both_empty += 1

print(f"\nVALID_PLUS_EMPTY: {valid_plus_empty}")
print(f"IDENTICAL_VALID: {identical_valid}")
print(f"SAME_RATING_DIFFERENT_VOTES: {same_rating_different_votes}")
print(f"DIFFERENT_VALID_RATINGS: {different_valid_ratings}")
print(f"BOTH_EMPTY: {both_empty}")
print(f"MORE_THAN_TWO_ROWS: {more_than_two}")
print(f"OTHER: {other_patterns}")

# Source variations
imdb_source_counts = (
    db.query(MovieRating.source, func.count(MovieRating.id))
    .filter(func.lower(MovieRating.source) == 'imdb')
    .group_by(MovieRating.source)
    .all()
)
print(f"\nSource distribution for 'imdb': {dict(imdb_source_counts)}")

# Show different valid ratings examples
print("\n--- DIFFERENT_VALID_RATINGS EXAMPLES ---")
if examples['different_valid']:
    for movie_id, rows in examples['different_valid']:
        movie = db.query(Movie).filter(Movie.id == movie_id).first()
        ext_id = db.query(ExternalId).filter(ExternalId.movie_id == movie_id, ExternalId.provider == 'imdb').first()
        print(f"\nMovie: {movie.title if movie else movie_id} ({movie.release_date.year if movie and movie.release_date else '?'})")
        print(f"IMDb ID: {ext_id.external_id if ext_id else 'N/A'}")
        print(f"Rows: {len(rows)}")
        for i, r in enumerate(rows):
            print(f"  ROW_{i+1}: source={r.source!r}, rating={r.rating}, votes={r.vote_count}, updated={r.updated_at}")
else:
    print("No DIFFERENT_VALID_RATINGS found.")

db.close()
print("\n--- AUDIT COMPLETE ---")