#!/usr/bin/env python
"""Stratified 20-movie IMDb identity resolution test - focusing on 2024 and earlier."""

import sys
sys.path.insert(0, '/app')

import re
import gzip
from collections import defaultdict
from sqlalchemy import func, and_, or_
from app.database.connection import SessionLocal
from app.models.movie import Movie
from app.models.movie_metadata import MovieRating, ExternalId
from app.services.tmdb.movie_service import TMDbMovieService

IMDB_ID_PATTERN = re.compile(r'^tt\d{7,10}$')

db = SessionLocal()

# Load title.basics.tsv.gz into memory
print("Loading IMDb basics dataset...")
basics_index = {}
with gzip.open('/app/output/imdb/title.basics.tsv.gz', 'rt', encoding='utf-8') as f:
    f.readline()
    for line in f:
        parts = line.strip().split('\t')
        if len(parts) >= 5:
            tconst, title_type, primary_title, original_title, start_year = parts[:5]
            if start_year != '\\N' and title_type in ['movie', 'tvMovie', 'tvSeries', 'tvMiniSeries']:
                basics_index[(original_title.lower(), int(start_year))] = {
                    'tconst': tconst, 'startYear': int(start_year),
                    'primaryTitle': primary_title, 'originalTitle': original_title
                }
print(f"Loaded {len(basics_index)} movie entries\n")

# Get movies missing IMDb ID, 2024 or earlier (released)
movies = db.query(Movie).filter(
    Movie.tmdb_id.isnot(None),
    ~Movie.id.in_(db.query(ExternalId.movie_id).filter(
        and_(ExternalId.provider == 'imdb', ExternalId.external_id.op('~')(r'^tt[0-9]{7,10}$'))
    )),
    or_(Movie.release_date.is_(None), func.extract('year', Movie.release_date) <= 2024)
).all()

print(f"Found {len(movies)} candidates (2024 and earlier, no IMDb ID, have TMDB ID)")

# Stratified: 4 years x 5 languages = 20 movies
year_priorities = [2024, 2023, 2022, 2021]
lang_priorities = ['hi', 'ta', 'te', 'ml', 'kn', 'en']

test_movies = []
for year in year_priorities:
    for lang in lang_priorities:
        candidates = [m for m in movies if 
                     m.original_language == lang and
                     m.release_date and m.release_date.year == year]
        if candidates and len(test_movies) < 20:
            test_movies.append(candidates[0])

test_movies = test_movies[:20]

print(f"\nSelected {len(test_movies)} test movies:")
for m in test_movies:
    yr = m.release_date.year if m.release_date else 'Unknown'
    print(f"  {m.id}: {m.title} ({yr}) {m.original_language} TMDB:{m.tmdb_id}")

# Resolve
print("\n" + "="*60)
print("RESOLUTION RESULTS")
print("="*60 + "\n")

tmdb = TMDbMovieService()
resolved = []
no_match = []

for m in test_movies:
    year = m.release_date.year if m.release_date else 0
    print(f"[{m.title}] ({year}) {m.original_language}")
    
    imdb_id = None
    
    # Method 1: TMDB external IDs
    try:
        ext_ids = tmdb.get_movie_external_ids(m.tmdb_id)
        if ext_ids and 'imdb_id' in ext_ids and IMDB_ID_PATTERN.match(str(ext_ids.get('imdb_id', ''))):
            imdb_id = ext_ids['imdb_id']
    except:
        pass
    
    # Method 2: IMDb basics dataset
    if not imdb_id:
        key = (m.title.lower(), year)
        if key in basics_index:
            imdb_id = basics_index[key]['tconst']
    
    if imdb_id:
        resolved.append({'movie_id': m.id, 'title': m.title, 'year': year, 'imdb_id': imdb_id})
        print(f"  RESOLVED: {imdb_id}")
    else:
        no_match.append({'movie_id': m.id, 'title': m.title, 'tmdb_id': m.tmdb_id})
        print(f"  NO_MATCH")

print("\n" + "="*60)
print("FINAL SUMMARY")
print("="*60)
print(f"TEST_MOVIES: {len(test_movies)}")
print(f"IMDB_IDS_RESOLVED: {len(resolved)}")
print(f"NO_MATCH: {len(no_match)}")
print(f"QUALITY_GATE: {len(resolved)}/20 {'PASSED' if len(resolved) >= 12 else 'NEEDS WORK'}")

print("\nResolved movies:")
for r in resolved:
    print(f"  ID={r['movie_id']}, Title={r['title']}, IMDb_ID={r['imdb_id']}")

db.close()