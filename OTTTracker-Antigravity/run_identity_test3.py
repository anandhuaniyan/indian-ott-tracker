"""20-movie identity resolution test - optimized."""
import os
import sys
import re
import time
import subprocess
import json
import requests

os.environ['PYTHONIOENCODING'] = 'utf-8'

TMDB_API_KEY = os.getenv('TMDB_API_KEY')
OMDB_API_KEYS = os.getenv('OMDB_API_KEYS', '').split(',')
OMDB_URL = 'http://www.omdbapi.com/'
IMDB_ID_PATTERN = re.compile(r'^tt\d{7,10}$')
TAVILY_API_KEY = os.getenv('TAVILY_API_KEY')

def get_movies_from_db(limit=20, year=None, languages=None, min_popularity=None):
    """Get movies missing IMDb IDs using psql directly."""
    conditions = []
    if year:
        conditions.append(f"EXTRACT(YEAR FROM m.release_date) = {year}")
    if languages:
        lang_list = ', '.join(f"'{l}'" for l in languages)
        conditions.append(f"m.original_language = ANY(ARRAY[{lang_list}])")
    if min_popularity is not None:
        conditions.append(f"m.popularity >= {min_popularity}")
    
    where_clause = ""
    if conditions:
        where_clause = "AND " + " AND ".join(conditions)
    
    sql = f"""
        SELECT m.id, m.title, m.tmdb_id, m.release_date, m.original_language
        FROM movies m
        WHERE m.tmdb_id IS NOT NULL
          AND NOT EXISTS (
              SELECT 1 FROM external_ids eid
              WHERE eid.movie_id = m.id
                AND eid.provider = 'imdb'
                AND eid.external_id ~ '^tt[0-9]{{7,10}}'
          )
          {where_clause}
        ORDER BY m.popularity DESC NULLS LAST, m.release_date DESC NULLS LAST, m.id
        LIMIT {limit}
    """
    result = subprocess.run(
        ['docker', 'exec', '-i', 'indian_ott_postgres', 'psql', '-U', 'ott_user', '-d', 'ott_tracker', '-t', '-A', '-F', '|'],
        input=sql, capture_output=True, text=True, timeout=30
    )
    movies = []
    for line in result.stdout.strip().split('\n'):
        parts = line.split('|')
        if len(parts) >= 5:
            movies.append({
                'id': int(parts[0]),
                'title': parts[1],
                'tmdb_id': int(parts[2]),
                'release_date': parts[3],
                'original_language': parts[4],
            })
    return movies

def tmdb_find_imdb_id(tmdb_id):
    try:
        r = requests.get(
            f'https://api.themoviedb.org/3/movie/{tmdb_id}/external_ids',
            params={'api_key': TMDB_API_KEY},
            timeout=10
        )
        data = r.json()
        imdb_id = data.get('imdb_id')
        if imdb_id and IMDB_ID_PATTERN.match(imdb_id):
            return imdb_id
        # Debug: log what we got
        if imdb_id:
            print(f'   [TMDB debug: imdb_id={imdb_id} but pattern match failed]', flush=True)
    except Exception as e:
        print(f'   [TMDB error: {e}]', flush=True)
    return None

def omdb_title_search(title, year):
    for api_key in OMDB_API_KEYS[1:]:
        for y in [year, year - 1, year + 1]:
            params = {'s': title, 'y': y, 'type': 'movie', 'apikey': api_key}
            try:
                response = requests.get(OMDB_URL, params=params, timeout=8)
                data = response.json()
                if data.get('Response') == 'True' and data.get('Search'):
                    for item in data['Search']:
                        imdb_id = item.get('imdbID', '')
                        if IMDB_ID_PATTERN.match(imdb_id):
                            return imdb_id
            except Exception:
                pass
    return None

def omdb_get_by_id(imdb_id, api_key):
    params = {'i': imdb_id, 'apikey': api_key, 'plot': 'short'}
    try:
        response = requests.get(OMDB_URL, params=params, timeout=8)
        data = response.json()
        return data if data.get('Response') == 'True' else None
    except Exception:
        return None

def tavily_search(query):
    if not TAVILY_API_KEY:
        return []
    try:
        response = requests.post('https://api.tavily.com/search', json={
            'api_key': TAVILY_API_KEY,
            'query': query,
            'max_results': 5,
            'search_depth': 'advanced',
            'include_answer': True,
            'include_raw_content': True,
        }, timeout=5)
        result = response.json()
        if 'results' in result:
            return result['results']
    except Exception:
        pass
    return []

def extract_imdb_id(text):
    matches = re.findall(r'(tt\d{7,10})', text)
    for match in matches:
        if IMDB_ID_PATTERN.match(match):
            return match
    return None

def main():
    print('Fetching 20 movies from DB...', flush=True)
    movies = get_movies_from_db(limit=20, languages=['ml', 'ta', 'te', 'hi', 'kn'])
    print(f'Testing {len(movies)} movies\n', flush=True)
    
    resolved = 0
    for i, movie in enumerate(movies, 1):
        title = movie['title']
        tmdb_id = movie['tmdb_id']
        year = movie['release_date'][:4] if movie['release_date'] else None
        lang = movie['original_language']
        print(f'{i}. {title} ({year}) [TMDB:{tmdb_id}, lang:{lang}]', flush=True)
        
        # Step 1: TMDB external_ids
        imdb_id = tmdb_find_imdb_id(tmdb_id)
        method = 'TMDB'
        
        if not imdb_id:
            # Step 2: OMDb title search
            imdb_id = omdb_title_search(title, int(year) if year else None)
            method = 'OMDb'
        
        if not imdb_id:
            # Step 3: Tavily web search
            results = tavily_search(f'{title} {year} {lang} film imdb')
            for r in results:
                content = r.get('content', '') + ' ' + r.get('title', '') + ' ' + r.get('url', '')
                match = extract_imdb_id(content)
                if match:
                    imdb_id = match
                    method = 'Tavily'
                    break
        
        if imdb_id:
            resolved += 1
            print(f'   -> RESOLVED via {method}: {imdb_id}', flush=True)
        else:
            print(f'   -> NOT FOUND', flush=True)
        
        time.sleep(0.05)
    
    yield_pct = resolved / len(movies) * 100 if movies else 0
    print(f'\n=== Yield: {resolved}/{len(movies)} resolved ({yield_pct:.0f}%) ===', flush=True)
    return resolved >= 8

if __name__ == '__main__':
    success = main()
    sys.exit(0 if success else 1)
