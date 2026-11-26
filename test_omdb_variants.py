"""Final test with very strict title validation - exact match or search starts with found."""
import requests
import re

OMDB_URL = 'http://www.omdbapi.com/'
from app.config.settings import settings
OMDB_API_KEYS = [value.strip() for value in settings.OMDB_API_KEYS.split(',') if value.strip()]
TMDB_API_KEY = settings.TMDB_API_KEY
IMDB_ID_PATTERN = re.compile(r'^tt\d{7,10}$')

movies = [
    ('The Dark Heaven', 2026, 'ta', 1618200),
    ('The Interview', 2020, 'hi', 850804),
    ('Tante Siska', 2023, 'hi', 1141868),
    ('Raagu Kethu', 2025, 'ta', 1603780),
    ('Lonely Girl', 2020, 'hi', 849783),
    ('Nammanna Don', 2012, 'kn', 282524),
    ('Objection My Lord', 2026, 'te', 1736042),
    ('Alias Rukmini', 2027, 'te', 1713050),
    ('Vanaveera', 2026, 'te', 1634301),
    ('Instinct', 2020, 'hi', 853609),
    ('Dear Bhargava', 2021, 'kn', 978476),
    ('Pakarnnattam', 2012, 'ml', 748869),
    ('Arulmozhi', 2022, 'ta', 987642),
    ('The Nightmare', 2020, 'ta', 764750),
    ('Makkhi', 2012, 'hi', 769588),
    ('Dola', 2021, 'ta', 829620),
    ('Who Am I?', 2023, 'hi', 1082856),
    ('Systam', 2021, 'hi', 986166),
    ('A for Apple', 2019, 'ml', 618425),
    ('Kadal Kuthiraigal', 2018, 'ta', 541145),
]

print('Testing 20 movies with very strict validation...\n')
resolved_count = 0

def titles_match(omdb_title, search_title):
    """Check if OMDb title matches our search title."""
    # Normalize: lowercase, remove punctuation, strip
    def normalize(s):
        s = s.lower().strip()
        s = re.sub(r'[:,\'\"]', '', s)
        s = re.sub(r'\s+', ' ', s)  # normalize whitespace
        return s.strip()
    
    ot = normalize(omdb_title)
    st = normalize(search_title)
    
    # Exact match
    if ot == st:
        return True
    
    # OMDb title starts with search title (e.g., "Vanaveera" starts with "Vanaveera")
    if ot.startswith(st) or st.startswith(ot):
        return True
    
    return False

for title, year, lang, tmdb_id in movies:
    tmdb_orig_title = title
    try:
        r = requests.get(f'https://api.themoviedb.org/3/movie/{tmdb_id}', params={'api_key': TMDB_API_KEY, 'language': f'{lang}-IN'}, timeout=10)
        tmdb_data = r.json()
        tmdb_orig_title = tmdb_data.get('original_title', title)
    except Exception:
        pass

    print(f'{title} ({year}) [{lang}] [TMDB:{tmdb_id}]', flush=True)
    print(f'  TMDB original_title: {tmdb_orig_title}')

    imdb_id = None
    
    # Check TMDB external_ids first (authoritative)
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
        # OMDb search with original title from TMDB and English title
        search_titles = []
        if tmdb_orig_title != title:
            search_titles = [tmdb_orig_title, title]
        else:
            search_titles = [title]
        
        for st in search_titles:
            for api_key in OMDB_API_KEYS:
                for y in [year, year - 1, year + 1]:
                    params = {'s': st, 'y': y, 'type': 'movie', 'apikey': api_key}
                    try:
                        response = requests.get(OMDB_URL, params=params, timeout=8)
                        data = response.json()
                        if data.get('Response') == 'True' and data.get('Search'):
                            for item in data['Search']:
                                item_id = item.get('imdbID', '')
                                if IMDB_ID_PATTERN.match(item_id):
                                    # Verify with get-by-id
                                    params_get = {'i': item_id, 'apikey': api_key, 'plot': 'short'}
                                    r2 = requests.get(OMDB_URL, params=params_get, timeout=8)
                                    detail_data = r2.json()
                                    if detail_data.get('Response') == 'True':
                                        found_title = detail_data.get('Title', '')
                                        found_year = detail_data.get('Year', '')
                                        
                                        # Strict title match + year match
                                        if titles_match(found_title, st) and str(y) in str(found_year):
                                            imdb_id = item_id
                                            print(f'  -> FOUND via OMDb ({st} {y}, key={api_key}): {imdb_id}')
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

    if not imdb_id:
        print(f'  -> NOT FOUND')
    else:
        resolved_count += 1
    print()

print(f'=== Yield: {resolved_count}/{len(movies)} resolved ===')
