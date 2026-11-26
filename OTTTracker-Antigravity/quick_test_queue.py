"""Quick test on actual movies from the queue."""
import requests
import re

OMDB_URL = 'http://www.omdbapi.com/'
from app.config.settings import settings
OMDB_API_KEYS = [value.strip() for value in settings.OMDB_API_KEYS.split(',') if value.strip()]
TMDB_API_KEY = settings.TMDB_API_KEY
IMDB_ID_PATTERN = re.compile(r'^tt\d{7,10}$')

movies = [
    ('The Dark Heaven', 2026, 'ta', 1618200),
    ('Raagu Kethu', 2025, 'ta', 1603780),
    ('Objection My Lord', 2026, 'te', 1736042),
    ('Vanaveera', 2026, 'te', 1634301),
    ('Hushar Pittalu', 2026, 'te', 1619071),
    ('Photographer', 2026, 'ta', 1625130),
    ('Sathyathil Sambhavichathu', 2026, 'ml', 1603780),
    ('The Critique', 2026, 'hi', 1634320),
    ('TWERK', 2026, 'hi', 1630684),
    ('Mukhbir: The Story of a Spy - The Movie', 2026, 'hi', 1704740),
]

print('Testing 10 movies from queue with OMDb search...\n')
resolved_count = 0

for title, year, lang, tmdb_id in movies:
    print(f'{title} ({year}) [{lang}] [TMDB:{tmdb_id}]', flush=True)
    
    # Get original title from TMDB
    orig_title = title
    try:
        r = requests.get(f'https://api.themoviedb.org/3/movie/{tmdb_id}', params={'api_key': TMDB_API_KEY, 'language': f'{lang}-IN'}, timeout=10)
        tmdb_data = r.json()
        orig_title = tmdb_data.get('original_title', title)
        print(f'  TMDB original_title: {orig_title}')
    except Exception:
        pass
    
    imdb_id = None
    
    # Check TMDB external_ids
    try:
        r = requests.get(f'https://api.themoviedb.org/3/movie/{tmdb_id}/external_ids', params={'api_key': TMDB_API_KEY}, timeout=10)
        data = r.json()
        ext_id = data.get('imdb_id')
        if ext_id and IMDB_ID_PATTERN.match(ext_id):
            imdb_id = ext_id
            print(f'  -> FOUND via TMDB external_ids: {imdb_id}')
    except Exception:
        pass
    
    if not imdb_id:
        # OMDb title search
        for search_title in [orig_title, title]:
            for api_key in OMDB_API_KEYS[1:]:
                for y in [year, year - 1, year + 1]:
                    params = {'s': search_title, 'y': y, 'type': 'movie', 'apikey': api_key}
                    try:
                        response = requests.get(OMDB_URL, params=params, timeout=8)
                        data = response.json()
                        if data.get('Response') == 'True' and data.get('Search'):
                            for item in data['Search']:
                                item_id = item.get('imdbID', '')
                                if IMDB_ID_PATTERN.match(item_id):
                                    # Get details
                                    params_get = {'i': item_id, 'apikey': api_key, 'plot': 'short'}
                                    r2 = requests.get(OMDB_URL, params=params_get, timeout=8)
                                    detail_data = r2.json()
                                    if detail_data.get('Response') == 'True':
                                        found_title = detail_data.get('Title', '').lower().replace(':', '').strip()
                                        found_year = detail_data.get('Year', '')
                                        clean_search = search_title.lower().replace(':', '').strip()
                                        
                                        is_match = (found_title == clean_search or 
                                                   found_title.startswith(clean_search) or 
                                                   clean_search.startswith(found_title))
                                        
                                        if is_match and str(y) in str(found_year):
                                            imdb_id = item_id
                                            print(f'  -> FOUND via OMDb ({search_title} {y}, key={api_key}): {imdb_id}')
                                            print(f'     Verified: Title="{detail_data.get("Title")}", Year="{found_year}"')
                                            break
                            if imdb_id:
                                break
                    except Exception:
                        pass
                if imdb_id:
                    break
            if imdb_id:
                break
    
    if imdb_id:
        resolved_count += 1
    else:
        print(f'  -> NOT FOUND')
    print()

print(f'=== Yield: {resolved_count}/{len(movies)} resolved ===')
