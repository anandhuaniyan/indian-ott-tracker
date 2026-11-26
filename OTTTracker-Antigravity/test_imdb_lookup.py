#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Test IMDb rating lookup via OMDb API."""

import requests
import sys

sys.stdout.reconfigure(encoding='utf-8')

from app.config.settings import settings
OMDB_API_KEY = next((value.strip() for value in settings.OMDB_API_KEYS.split(',') if value.strip()), None)
OMDB_URL = 'https://www.omdbapi.com/'

imdb_ids = [
    'tt39664733', 'tt43023105', 'tt37537473', 'tt43620682', 'tt32378175',
    'tt43696902', 'tt36853476', 'tt43595281', 'tt41868337', 'tt41110859',
    'tt12345678', 'tt00000001', 'tt1234567',
]

for imdb_id in imdb_ids:
    url = f'{OMDB_URL}?i={imdb_id}&apikey={OMDB_API_KEY}'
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
            print(f"OK: {imdb_id} -> {result}")
        else:
            print(f"NO RESULT: {imdb_id} -> {data}")
    except Exception as e:
        print(f"ERROR: {imdb_id} -> {e}")
