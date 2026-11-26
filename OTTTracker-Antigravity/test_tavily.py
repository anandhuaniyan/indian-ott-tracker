#!/usr/bin/env python
"""Test Tavily search strategies for IMDb identity resolution."""
import os
import re
import requests
import json

from dotenv import load_dotenv
load_dotenv()

TMDB_API_KEY = os.getenv('TMDB_API_KEY')
OMDB_API_KEYS = os.getenv('OMDB_API_KEYS', '').split(',')
OMDB_API_KEY = OMDB_API_KEYS[1] if len(OMDB_API_KEYS) > 1 else None
TAVILY_API_KEY = os.getenv('TAVILY_API_KEY')

IMDB_ID_PATTERN = re.compile(r'^tt\d{7,10}$')

# Test movie: Gandharva (TMDB: 1766084) original_title = ഗന്ധർവ്വ
tmdb_id = 1766084
title = 'Gandharva'
year = 2026
original_title = 'ഗന്ധർവ്വ'

# Try TMDB
url = f'https://api.themoviedb.org/3/movie/{tmdb_id}/external_ids'
r = requests.get(url, params={'api_key': TMDB_API_KEY})
print('TMDB external IDs:', r.json())

def search_tavily(query, max_results=5):
    response = requests.post('https://api.tavily.com/search', json={
        'api_key': TAVILY_API_KEY,
        'query': query,
        'max_results': max_results,
        'search_depth': 'advanced',
        'include_answer': True,
        'include_raw_content': True,
    }, timeout=30)
    result = response.json()
    if 'results' in result:
        return result['results']
    elif 'answer' in result:
        return [{'answer': result['answer'], 'content': result.get('answer', ''), 'title': 'Tavily Answer', 'url': ''}]
    elif 'detail' in result:
        print(f'  Tavily API error: {result.get("detail")}')
        return []
    return []

queries = [
    'Gandharva 2026 Malayalam film IMDB',
    'Gandharva 2026 movie',
    'Gandharva 2026 film site:imdb.com',
]

all_results = []
for q in queries:
    print(f'\nTavily query: {q}')
    results = search_tavily(q, max_results=5)
    for r2 in results[:5]:
        print(f'  URL: {r2.get("url")}')
        print(f'  Title: {r2.get("title")}')
        matches = re.findall(r'(tt\d{7,10})', r2.get('content', '') + ' ' + r2.get('title', '') + ' ' + r2.get('url', ''))
        print(f'  IMDb IDs found: {matches}')
        print(f'  Raw: {r.get("url", "")}')
        all_results.append({
            'query': q,
            'url': r2.get('url'),
            'title': r2.get('title'),
            'content': r2.get('content', ''),
            'imdb_ids': matches
        })

print('\n' + '='*60)
print('Saving detailed results to test_tavily_results.json')
with open('test_tavily_results.json', 'w') as f:
    json.dump(all_results, f, indent=2)
