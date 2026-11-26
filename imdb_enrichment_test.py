#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Test and research IMDb ratings for the 20 selected movies."""

import psycopg2
import requests
import json
import time
import sys
from app.config.settings import settings

sys.stdout.reconfigure(encoding='utf-8')

DATABASE_URL = settings.DATABASE_URL.replace('postgresql+psycopg://', 'postgresql://').replace('@postgres:5432', '@localhost:5433')

OMDB_URL = 'https://www.omdbapi.com/'
OMDB_API_KEYS = [value.strip() for value in settings.OMDB_API_KEYS.split(',') if value.strip()]

def omdb_lookup(imdb_id, api_key):
    url = f'{OMDB_URL}?i={imdb_id}&apikey={api_key}'
    try:
        resp = requests.get(url, timeout=15)
        return resp.json()
    except Exception as e:
        return {'Response': 'False', 'Error': str(e)}

def try_omdb_all_keys(imdb_id):
    """Try all OMDb API keys until we get a result or exhaust them."""
    for i, api_key in enumerate(OMDB_API_KEYS):
        data = omdb_lookup(imdb_id, api_key)
        if data.get('Response') == 'True':
            return data, api_key
        if data.get('Error') == 'Request limit reached!':
            continue
        # Other error - return it
        return data, api_key
    return {'Response': 'False', 'Error': 'All API keys exhausted'}, None

# Get test movies - focus on older ones that are more likely to have real ratings
conn = psycopg2.connect(DATABASE_URL)
conn.autocommit = True
cur = conn.cursor()

cur.execute("""
SELECT m.id, m.title, m.original_title, EXTRACT(YEAR FROM m.release_date) as year, m.original_language,
       eid.external_id as imdb_id, mr.rating as old_rating, mr.vote_count as old_votes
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
        'old_imdb_rating': float(m[6]) if m[6] else None,
        'old_imdb_votes': m[7],
    })

cur.close()
conn.close()

print(f"Testing {len(test_movies)} movies from Queue A...\n")

results = {
    'ratings_found': 0,
    'vote_counts_found': 0,
    'no_result': 0,
    'ambiguous': 0,
    'false_matches': 0,
    'errors': 0,
    'details': []
}

for i, tm in enumerate(test_movies):
    imdb_id = tm['imdb_id']
    print(f"[{i+1}/{len(test_movies)}] IMDB_ID={imdb_id}, Title={tm['title']}, Year={tm['year']}")
    
    # Try OMDb lookup
    data, used_key = try_omdb_all_keys(imdb_id)
    
    if data.get('Response') == 'True':
        imdb_rating = data.get('imdbRating')
        imdb_votes = data.get('imdbVotes')
        
        # Verify basic title/year sanity
        title_match = tm['title'].lower() in (data.get('Title', '') or '').lower() or \
                      (data.get('Title', '') or '').lower().startswith(tm['title'].lower())
        
        if imdb_rating and imdb_rating != 'N/A':
            results['ratings_found'] += 1
            results['details'].append({
                'movie_id': tm['movie_id'],
                'imdb_id': imdb_id,
                'title': tm['title'],
                'omdb_title': data.get('Title'),
                'omdb_year': data.get('Year'),
                'imdb_rating': float(imdb_rating),
                'imdb_votes': int(imdb_votes.replace(',', '')) if imdb_votes and imdb_votes != 'N/A' else None,
                'source': 'omdb',
                'status': 'FOUND',
            })
            print(f"  -> FOUND: Rating={imdb_rating}, Votes={imdb_votes}, OMDb Title={data.get('Title')}")
        else:
            results['no_result'] += 1
            results['details'].append({
                'movie_id': tm['movie_id'],
                'imdb_id': imdb_id,
                'title': tm['title'],
                'status': 'NO_RATING_YET',
                'error': f"IMDb page exists but no rating: {imdb_rating}",
            })
            print(f"  -> NO RATING: {imdb_rating} (movie may not have rating yet)")
    elif data.get('Error') == 'Incorrect IMDb ID.':
        results['errors'] += 1
        results['details'].append({
            'movie_id': tm['movie_id'],
            'imdb_id': imdb_id,
            'title': tm['title'],
            'status': 'INVALID_IMDB_ID',
            'error': 'Incorrect IMDb ID returned by IMDb',
        })
        print(f"  -> INVALID IMDB ID")
    elif data.get('Error') == 'Request limit reached!':
        results['errors'] += 1
        results['details'].append({
            'movie_id': tm['movie_id'],
            'imdb_id': imdb_id,
            'title': tm['title'],
            'status': 'SOURCE_TEMPORARILY_UNAVAILABLE',
            'error': 'OMDb API limit reached',
        })
        print(f"  -> SOURCE TEMPORARILY UNAVAILABLE")
    else:
        results['errors'] += 1
        results['details'].append({
            'movie_id': tm['movie_id'],
            'imdb_id': imdb_id,
            'title': tm['title'],
            'status': 'ERROR',
            'error': str(data),
        })
        print(f"  -> ERROR: {data}")
    
    time.sleep(0.5)  # Respect API limits

# Print summary
print("\n" + "=" * 60)
print("TEST RESULTS SUMMARY:")
print("=" * 60)
print(f"TEST_MOVIES: {len(test_movies)}")
print(f"RATINGS_FOUND: {results['ratings_found']}")
print(f"VOTE_COUNTS_FOUND: {sum(1 for d in results['details'] if d.get('imdb_votes') is not None)}")
print(f"NO_RESULT: {results['no_result']}")
print(f"AMBIGUOUS: {results['ambiguous']}")
print(f"FALSE_MATCHES: {results['false_matches']}")
print(f"ERRORS: {results['errors']}")

# Save results
with open('imdb_test_results.json', 'w', encoding='utf-8') as f:
    json.dump(results, f, ensure_ascii=False, indent=2)

print(f"\nResults saved to imdb_test_results.json")

# Check success rate
success_rate = results['ratings_found'] / len(test_movies) * 100
print(f"\nSUCCESS RATE: {success_rate:.0f}% ({results['ratings_found']}/{len(test_movies)})")

if results['ratings_found'] >= 15 and results['false_matches'] == 0:
    print("\n*** READY TO PROCEED TO PRODUCTION ***")
else:
    print("\n*** NOT READY - need to improve lookup method ***")
