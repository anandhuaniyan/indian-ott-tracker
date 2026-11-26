#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Test IMDb rating lookup via OMDb API - multiple keys."""

import requests
import sys

sys.stdout.reconfigure(encoding='utf-8')

OMDB_URL = 'https://www.omdbapi.com/'
from app.config.settings import settings
OMDB_API_KEYS = [value.strip() for value in settings.OMDB_API_KEYS.split(',') if value.strip()]

imdb_ids = [
    'tt39664733', 'tt43023105', 'tt37537473', 'tt43620682', 'tt32378175',
    'tt43696902', 'tt36853476', 'tt43595281', 'tt41868337', 'tt41110859',
]

for imdb_id in imdb_ids:
    for api_key in OMDB_API_KEYS:
        url = f'{OMDB_URL}?i={imdb_id}&apikey={api_key}'
        try:
            resp = requests.get(url, timeout=10)
            data = resp.json()
            if data.get('Title'):
                result = {
                    'imdb_id': imdb_id,
                    'title': data.get('Title'),
                    'year': data.get('Year'),
                    'imdb_rating': data.get('imdbRating'),
                    'imdb_votes': data.get('imdbVotes'),
                    'genre': data.get('Genre'),
                    'director': data.get('Director'),
                    'actors': data.get('Actors'),
                    'country': data.get('Country'),
                }
                print(f"OK ({api_key}): {imdb_id} -> {result}")
                break
            elif data.get('Error') == 'Request limit reached!':
                continue
            else:
                print(f"NO RESULT ({api_key}): {imdb_id} -> {data}")
                break
        except Exception as e:
            print(f"ERROR: {imdb_id} -> {e}")
            break
    else:
        print(f"ALL KEYS LIMIT REACHED: {imdb_id}")
