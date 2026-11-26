import os
import sys
sys.path.insert(0, '/app')
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '.'))
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker
from app.config.settings import settings

# Use the forwarded port
DATABASE_URL = settings.DATABASE_URL.replace('@postgres:5432', '@localhost:5433')
engine = create_engine(DATABASE_URL)
Session = sessionmaker(bind=engine)
session = Session()

# Test connection
try:
    result = session.execute(text("SELECT 1")).scalar()
    print(f"Connection test: {result}")
except Exception as e:
    print(f"Connection error: {e}")
    exit(1)

# Count total movies
total = session.execute(text("SELECT COUNT(*) FROM movies")).scalar()
print(f"Total movies: {total}")

# Count movies with valid IMDb ID
with_imdb_id = session.execute(text("""
    SELECT COUNT(DISTINCT movie_id)
    FROM external_ids
    WHERE provider = 'imdb' AND external_id ~ '^tt[0-9]{7,10}$'
""")).scalar()
print(f"Movies with valid IMDb ID: {with_imdb_id}")

# Count movies without valid IMDb ID but with TMDB ID
without_imdb_with_tmdb = session.execute(text("""
    SELECT COUNT(*)
    FROM movies
    WHERE tmdb_id IS NOT NULL
      AND id NOT IN (
          SELECT movie_id
          FROM external_ids
          WHERE provider = 'imdb' AND external_id ~ '^tt[0-9]{7,10}$'
      )
""")).scalar()
print(f"Movies without IMDb ID but with TMDB ID: {without_imdb_with_tmdb}")

# Count movies with IMDb rating
with_imdb_rating = session.execute(text("""
    SELECT COUNT(DISTINCT movie_id)
    FROM movie_ratings
    WHERE LOWER(source) = 'imdb'
""")).scalar()
print(f"Movies with IMDb rating: {with_imdb_rating}")

session.close()
