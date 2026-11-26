#!/usr/bin/env python
"""IMDb Identity Resolution with in-container dataset loading."""

import sys
sys.path.insert(0, '/app')

import gzip
import re
from collections import defaultdict
from sqlalchemy import func, and_
from app.database.connection import SessionLocal
from app.models.movie import Movie
from app.models.movie_metadata import MovieRating, ExternalId

IMDB_ID_PATTERN = re.compile(r'^tt\d{7,10}$')

print("=== STEP 4: VERIFYING DATASET COUNTS ===\n")

# Check year distribution of movies missing IMDb ID
db = SessionLocal()

# Movies without valid IMDb ID
without_id_query = db.query(Movie).filter(
    Movie.tmdb_id.isnot(None),
    ~Movie.id.in_(db.query(ExternalId.movie_id).filter(
        and_(
            ExternalId.provider == 'imdb',
            ExternalId.external_id.op('~')(r'^tt[0-9]{7,10}$')
        )
    ))
)

all_missing = without_id_query.all()

print(f"Total movies missing IMDb ID: {len(all_missing)}")

# Year distribution
year_counts = defaultdict(int)
lang_counts = defaultdict(int)

for m in all_missing:
    if m.release_date:
        year = m.release_date.year
    else:
        year = 'UNKNOWN'
    year_counts[year] += 1
    lang_counts[m.original_language or 'unknown'] += 1

print("\nYEAR DISTRIBUTION:")
for year in sorted([k for k in year_counts.keys() if isinstance(k, int)], reverse=True):
    print(f"  {year}: {year_counts[year]}")
print(f"  UNKNOWN: {year_counts.get('UNKNOWN', 0)}")

print("\nLANGUAGE DISTRIBUTION (top 10):")
for lang, count in sorted(lang_counts.items(), key=lambda x: -x[1])[:10]:
    print(f"  {lang}: {count}")

# Stratified sample for 20-movie test
print("\n=== STEP 5: STRATIFIED 20-MOVIE TEST SELECTION ===\n")

stratified = []
year_groups = {}

for m in all_missing:
    yr = m.release_date.year if m.release_date else 2028
    if yr not in year_groups:
        year_groups[yr] = []
    year_groups[yr].append(m)

# Select ~4 from each year 2024-2026, 2022-2023, 2021 or older
target_years = [2026, 2025, 2024]
for year in target_years:
    if year in year_groups:
        movies_by_lang = defaultdict(list)
        for m in year_groups[year]:
            lang = m.original_language or 'other'
            movies_by_lang[lang].append(m)
        
        # Get 4 from top language groups
        for lang, movies in sorted(movies_by_lang.items(), key=lambda x: -len(x[1]))[:2]:
            stratified.extend(movies[:2])
        if len(stratified) < 20:
            stratified.extend(year_groups[year][:4])

# Fill remaining from 2024
for m in year_groups.get(2024, []):
    if len(stratified) < 20:
        stratified.append(m)
    else:
        break

# Ensure we have 20
stratified = stratified[:20]

print("SELECTED 20 MOVIES:")
for m in stratified:
    year = m.release_date.year if m.release_date else 'Unknown'
    print(f"Movie_ID: {m.id}, Title: {m.title}, Year: {year}, Lang: {m.original_language}, TMDB_ID: {m.tmdb_id}")

db.close()
print(f"\n=== TOTAL COUNT IN STRATIFIED SAMPLE: {len(stratified)} ===")