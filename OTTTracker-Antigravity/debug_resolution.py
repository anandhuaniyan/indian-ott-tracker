"""Debug identity resolution on actual DB movies."""
import requests
import re

from app.config.settings import settings
TMDB_API_KEY = settings.TMDB_API_KEY
OMDB_URL = 'http://www.omdbapi.com/'
OMDB_API_KEYS = [value.strip() for value in settings.OMDB_API_KEYS.split(',') if value.strip()]
IMDB_ID_PATTERN = re.compile(r'^tt\d{7,10}$')

# Actual movies from DB
movies = [
    (6228, 'The Dark Heaven', 1618200, '2026-09-18', 'ta'),
    (5319, 'Raagu Kethu', 1603780, '2025-08-08', 'ta'),
    (6323, 'Objection My Lord', 1736042, '2026-07-31', 'te'),
    (12405, 'Alias Rukmini', 1713050, '2027-07-15', 'te'),
    (6398, 'Vanaveera', 1634301, '2026-02-13', 'te'),
    (12336, 'Hushar Pittalu', 1742434, '2026-08-15', 'te'),
    (12311, 'Photographer', 1740942, '2026-08-07', 'ta'),
    (129, 'Sathyathil Sambhavichathu', 1720240, '2026-06-18', 'ml'),
    (12357, 'The Critique', 1759264, '2026-09-04', 'hi'),
    (5081, 'TWERK', 1552555, '2025-08-26', 'ml'),
]

print('Testing actual DB movies...\n')
resolved = 0

for movie_id, title, tmdb_id, release_date, lang in movies:
    year = int(release_date[:4]) if release_date else None
    print(f'Movie {movie_id}: {title} ({year}) [{lang}] [TMDB:{tmdb_id}]', flush=True)
    
    # Step 1: TMDB external_ids
    imdb_id = None
    try:
        r = requests.get(f'https://api.themoviedb.org/3/movie/{tmdb_id}/external_ids', params={'api_key': TMDB_API_KEY}, timeout=10)
        data = r.json()
        ext_id = data.get('imdb_id')
        if ext_id:
            print(f'  TMDB external_ids returned: {ext_id}')
        if ext_id and IMDB_ID_PATTERN.match(ext_id):
            imdb_id = ext_id
            print(f'  -> FOUND via TMDB: {imdb_id}')
    except Exception as e:
        print(f'  TMDB error: {e}')
    
    if not imdb_id:
        # Get original title from TMDB
        orig_title = title
        try:
            r = requests.get(f'https://api.themoviedb.org/3/movie/{tmdb_id}', params={'api_key': TMDB_API_KEY, 'language': f'{lang}-IN'}, timeout=10)
            tmdb_data = r.json()
            orig_title = tmdb_data.get('original_title', title)
            print(f'  TMDB original_title: {orig_title}')
        except Exception as e:
            print(f'  TMDB title error: {e}')
        
        # Step 2: OMDb search
        for search_title in [orig_title, title]:
            if imdb_id:
                break
            print(f'  Searching OMDb for: "{search_title}" ({year})')
            for api_key in OMDB_API_KEYS[1:]:
                if imdb_id:
                    break
                for y in [year, year - 1, year + 1]:
                    if not y:
                        continue
                    params = {'s': search_title, 'y': y, 'type': 'movie', 'apikey': api_key}
                    try:
                        response = requests.get(OMDB_URL, params=params, timeout=8)
                        data = response.json()
                        if data.get('Response') == 'True' and data.get('Search'):
                            print(f'    Found {len(data["Search"])} results for "{search_title}" {y}')
                            for item in data['Search'][:3]:
                                item_id = item.get('imdbID', '')
                                print(f'      - {item.get("Title", "?")} ({item.get("Year", "?")}) -> {item_id}')
                        else:
                            if data.get('Response') == 'False':
                                msg = data.get('Error', 'No results')
                                print(f'    OMDb says: {msg}')
                    except Exception as e:
                        print(f'    OMDb error: {e}')
    
    if imdb_id:
        resolved += 1
        print(f'  => RESOLVED: {imdb_id}')
    else:
        print(f'  => NOT FOUND')
    print()

print(f'=== Yield: {resolved}/{len(movies)} resolved ===')
