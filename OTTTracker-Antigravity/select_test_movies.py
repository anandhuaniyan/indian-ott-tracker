#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Select 20 test movies for IMDb enrichment - released movies only."""

import psycopg2
import json
import sys
import os
from app.config.settings import settings

sys.stdout.reconfigure(encoding='utf-8')
os.environ['PYTHONIOENCODING'] = 'utf-8'

database_url = settings.DATABASE_URL.replace('postgresql+psycopg://', 'postgresql://').replace('@postgres:5432', '@localhost:5433')
conn = psycopg2.connect(database_url)
conn.autocommit = True
cur = conn.cursor()

# Get 20 test movies with IMDb IDs but missing ratings, ordered by year priority, only released movies
cur.execute("""
SELECT m.id, m.title, m.original_title, EXTRACT(YEAR FROM m.release_date) as year, m.original_language,
       eid.external_id as imdb_id, mr.rating as old_rating, mr.vote_count as old_votes, m.release_date
FROM movies m
JOIN external_ids eid ON eid.movie_id = m.id AND eid.provider = 'imdb'
LEFT JOIN movie_ratings mr ON mr.movie_id = m.id AND mr.source = 'imdb'
WHERE (mr.rating IS NULL OR mr.rating = 0)
AND m.release_date <= CURRENT_DATE
AND m.original_language IN ('ml', 'ta', 'te', 'hi', 'kn')
ORDER BY EXTRACT(YEAR FROM m.release_date) DESC NULLS LAST, m.original_language
LIMIT 20;
""")
movies = cur.fetchall()

test_movies = []
for m in movies:
    test_movies.append({
        'movie_id': m[0],
        'title': m[1],
        'original_title': m[2],
        'year': int(m[3]) if m[3] else None,
        'language': m[4],
        'imdb_id': m[5],
        'old_imdb_rating': m[6],
        'old_imdb_votes': m[7],
        'release_date': str(m[8]) if m[8] else None,
    })

print(f"Selected {len(test_movies)} test movies for Queue A (IMDb ID exists, rating missing, Indian languages, released):")
for tm in test_movies:
    print(f"  ID={tm['movie_id']}, Title={tm['title']}, Year={tm['year']}, Lang={tm['language']}, IMDB_ID={tm['imdb_id']}")

# Save to JSON
with open(os.path.join(os.path.dirname(__file__), 'test_movies_queue_a.json'), 'w', encoding='utf-8') as f:
    json.dump(test_movies, f, ensure_ascii=False, indent=2)

print(f"\nSaved {len(test_movies)} test movies to test_movies_queue_a.json")

cur.close()
conn.close()
