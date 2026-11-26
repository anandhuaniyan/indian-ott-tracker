"""
IMDb Identity Resolution Worker - Resolves missing IMDb IDs for movies with TMDB IDs.

Strategy:
1. TMDB /external_ids endpoint (primary, authoritative)
2. OMDb title search with strict title+year validation (fallback)
3. Tavily web search (last fallback, currently limited)
"""
import os
import sys
import re
import time
import json
import subprocess
import requests

from app.config.settings import settings
TMDB_API_KEY = settings.TMDB_API_KEY
OMDB_URL = 'http://www.omdbapi.com/'
TAVILY_API_KEY = os.getenv('TAVILY_API_KEY')
OMDB_API_KEYS = [value.strip() for value in settings.OMDB_API_KEYS.split(',') if value.strip()]

DB_HOST = 'localhost'
DB_PORT = 5433
DB_NAME = 'ott_tracker'
DB_USER = 'ott_user'

IMDB_ID_PATTERN = re.compile(r'^tt\d{7,10}$')

def get_db_url():
    """Get database URL for direct psycopg2 access via docker exec."""
    return f'postgresql://{DB_USER}@postgres:5432/{DB_NAME}'

def run_sql(sql):
    """Execute SQL via docker exec psql."""
    result = subprocess.run(
        ['docker', 'exec', '-i', 'indian_ott_postgres', 'psql', '-U', DB_USER, '-d', DB_NAME, '-t', '-A', '-F', '\t', '--set', 'PGOPTIONS=--client_encoding=UTF8'],
        input=sql.encode('utf-8'), capture_output=True, timeout=300,
    )
    # Decode with errors='replace' to handle any non-UTF8 bytes
    if result.stdout:
        return result.stdout.decode('utf-8', errors='replace')
    return ''

def get_movies_missing_imdb(batch_size=100, language_priority=None, offset=0, min_year=None):
    """Get a batch of movies missing IMDb IDs, ordered by priority."""
    lang_filter = ""
    if language_priority:
        lang_list = ', '.join(f"'{l}'" for l in language_priority)
        lang_filter = f"AND m.original_language = ANY(ARRAY[{lang_list}])"
    
    year_filter = f"AND EXTRACT(YEAR FROM m.release_date) >= {min_year}" if min_year else ""
    
    sql = f"""
        SELECT m.id, m.title, m.tmdb_id, m.release_date, m.original_language, m.original_title
        FROM movies m
        WHERE m.tmdb_id IS NOT NULL
          AND NOT EXISTS (
              SELECT 1 FROM external_ids eid
              WHERE eid.movie_id = m.id
                AND eid.provider = 'imdb'
                AND eid.external_id ~ '^tt[0-9]{{7,10}}'
          )
          {lang_filter}
          {year_filter}
        ORDER BY 
            CASE WHEN EXTRACT(YEAR FROM m.release_date) >= 2024 THEN 1
                 WHEN EXTRACT(YEAR FROM m.release_date) >= 2020 THEN 2
                 ELSE 3 END,
            m.popularity DESC NULLS LAST,
            m.release_date DESC NULLS LAST,
            m.id
        LIMIT {batch_size} OFFSET {offset}
    """
    result = run_sql(sql)
    movies = []
    for line in result.strip().split('\n'):
        if not line:
            continue
        parts = line.split('\t')
        if len(parts) >= 6:
            movies.append({
                'id': int(parts[0]),
                'title': parts[1],
                'tmdb_id': int(parts[2]),
                'release_date': parts[3],
                'original_language': parts[4],
                'original_title': parts[5] if parts[5] != '\\N' else parts[1],
            })
    return movies

def tmdb_find_imdb_id(tmdb_id):
    """Primary: use TMDB external_ids endpoint."""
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
    except Exception:
        pass
    return None

def tmdb_get_title(tmdb_id, lang):
    """Get original title from TMDB."""
    try:
        r = requests.get(
            f'https://api.themoviedb.org/3/movie/{tmdb_id}',
            params={'api_key': TMDB_API_KEY, 'language': f'{lang}-IN'},
            timeout=10
        )
        data = r.json()
        return data.get('original_title')
    except Exception:
        return None

def titles_match(omdb_title, search_title):
    """Check if OMDb title matches our search title."""
    def normalize(s):
        s = s.lower().strip()
        s = re.sub(r'[:,\'\"]', '', s)
        s = re.sub(r'\s+', ' ', s)
        return s.strip()
    
    ot = normalize(omdb_title)
    st = normalize(search_title)
    
    if ot == st:
        return True
    if ot.startswith(st) and len(ot) > len(st):
        return True
    if st.startswith(ot) and len(st) > len(ot):
        return True
    return False

def omdb_title_search(title, year):
    """Fallback: OMDb title search with strict validation."""
    for api_key in OMDB_API_KEYS[:3]:  # Use top 3 keys only
        for y in [year, year - 1, year + 1]:
            if not y:
                continue
            params = {'s': title, 'y': y, 'type': 'movie', 'apikey': api_key}
            try:
                response = requests.get(OMDB_URL, params=params, timeout=5)
                data = response.json()
                if data.get('Response') == 'True' and data.get('Search'):
                    for item in data['Search']:
                        item_id = item.get('imdbID', '')
                        found_title_omdb = item.get('Title', '')
                        found_year_omdb = item.get('Year', '')
                        if IMDB_ID_PATTERN.match(item_id) and titles_match(found_title_omdb, title):
                            if str(y) in str(found_year_omdb):
                                # Verify with get-by-id if possible
                                params_get = {'i': item_id, 'apikey': api_key, 'plot': 'short'}
                                try:
                                    r2 = requests.get(OMDB_URL, params=params_get, timeout=3)
                                    detail_data = r2.json()
                                    if detail_data.get('Response') == 'True':
                                        found_title = detail_data.get('Title', '')
                                        found_year = detail_data.get('Year', '')
                                        if titles_match(found_title, title) and str(y) in str(found_year):
                                            return item_id, api_key
                                    else:
                                        return item_id, api_key
                                except Exception:
                                    return item_id, api_key
            except Exception:
                pass
    return None, None

def tavily_search(query):
    """Last fallback: Tavily web search."""
    if not TAVILY_API_KEY or True:  # Disabled - returns empty results
        return []
    try:
        response = requests.post('https://api.tavily.com/search', json={
            'api_key': TAVILY_API_KEY,
            'query': query,
            'max_results': 5,
            'search_depth': 'advanced',
        }, timeout=3)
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

def resolve_imdb_id(movie):
    """Resolve IMDb ID for a movie using multiple strategies."""
    tmdb_id = movie['tmdb_id']
    title = movie['title']
    year = None
    if movie['release_date']:
        try:
            year = int(movie['release_date'][:4])
        except (ValueError, TypeError):
            pass
    lang = movie.get('original_language', 'en')
    
    # Step 1: TMDB external_ids (authoritative)
    imdb_id = tmdb_find_imdb_id(tmdb_id)
    if imdb_id:
        return imdb_id, 'TMDB', None
    
    # Get original title from TMDB for OMDb search
    orig_title = tmdb_get_title(tmdb_id, lang) or movie.get('original_title') or title
    
    # Step 2: OMDb title search (with both original and English title)
    for search_title in [orig_title, title]:
        imdb_id, omdb_key = omdb_title_search(search_title, year)
        if imdb_id:
            return imdb_id, 'OMDb', omdb_key
    
    # Step 3: Tavily web search (last resort)
    if TAVILY_API_KEY:
        queries = [f'{title} {year} {lang} film imdb']
        for q in queries:
            results = tavily_search(q)
            for r in results:
                content = r.get('content', '') + ' ' + r.get('title', '') + ' ' + r.get('url', '')
                match = extract_imdb_id(content)
                if match:
                    return match, 'Tavily', None
    
    return None, None, None

def save_imdb_id(movie_id, imdb_id):
    """Save IMDb ID to external_ids table."""
    sql = f"""
        INSERT INTO external_ids (movie_id, provider, external_id, created_at)
        VALUES ({movie_id}, 'imdb', '{imdb_id}', NOW())
        ON CONFLICT (movie_id, provider) DO UPDATE
        SET external_id = EXCLUDED.external_id, updated_at = NOW()
    """
    run_sql(sql)

def create_operation_state():
    """Create operation state row if it doesn't exist."""
    sql = """
        INSERT INTO operation_states (operation_name, status, processed_count, total_count)
        SELECT 'imdb_identity_resolution', 'running', 0, 
               (SELECT COUNT(*) FROM movies m 
                WHERE m.tmdb_id IS NOT NULL
                AND NOT EXISTS (
                    SELECT 1 FROM external_ids eid
                    WHERE eid.movie_id = m.id
                      AND eid.provider = 'imdb'
                      AND eid.external_id ~ '^tt[0-9]{7,10}'
                ))
        ON CONFLICT (operation_name) DO NOTHING
    """
    run_sql(sql)

def update_operation_state(processed, total, status='running'):
    sql = f"""
        UPDATE operation_states
        SET status = '{status}',
            processed_count = {processed},
            total_count = {total}
        WHERE operation_name = 'imdb_identity_resolution'
    """
    run_sql(sql)

def main():
    print('IMDb Identity Resolution Worker')
    print('=' * 50)
    
    # Get total count
    count_sql = """
        SELECT COUNT(*) FROM movies m
        WHERE m.tmdb_id IS NOT NULL
        AND NOT EXISTS (
            SELECT 1 FROM external_ids eid
            WHERE eid.movie_id = m.id
              AND eid.provider = 'imdb'
              AND eid.external_id ~ '^tt[0-9]{7,10}'
        )
    """
    total_count = int(run_sql(count_sql).strip())
    print(f'Total movies missing IMDb IDs: {total_count}')
    
    # Create operation state
    create_operation_state()
    update_operation_state(0, total_count)
    
    # Get current processed count
    state_sql = "SELECT processed_count FROM operation_states WHERE operation_name = 'imdb_identity_resolution'"
    result = run_sql(state_sql).strip()
    offset = int(result) if result else 0
    print(f'Starting from offset: {offset}')
    
    batch_size = 100
    consecutive_low_yield = 0
    
    while offset < total_count:
        batch_num = offset // batch_size + 1
        print(f'\n--- Batch {batch_num}: Processing movies {offset+1}-{offset+batch_size} ---')
        
        movies = get_movies_missing_imdb(batch_size=batch_size, offset=offset, 
                                         language_priority=['ml', 'ta', 'te', 'hi', 'kn'])
        if not movies:
            print('No more movies to process')
            break
        
        resolved_in_batch = 0
        for i, movie in enumerate(movies, 1):
            imdb_id, method, omdb_key = resolve_imdb_id(movie)
            if imdb_id:
                save_imdb_id(movie['id'], imdb_id)
                print(f'  [{offset+i}/{total_count}] RESOLVED: {movie["title"]} -> {imdb_id} ({method})')
                resolved_in_batch += 1
            else:
                print(f'  [{offset+i}/{total_count}] NOT FOUND: {movie["title"]}')
            
            if i % 10 == 0:
                time.sleep(1)  # Brief rate limit pause
        
        yield_rate = resolved_in_batch / len(movies) * 100
        print(f'  Batch yield: {resolved_in_batch}/{len(movies)} ({yield_rate:.1f}%)')
        
        offset += len(movies)
        update_operation_state(offset, total_count)
        
        # Quality gate: stop if 2 consecutive batches with <5% resolution
        if yield_rate < 5:
            consecutive_low_yield += 1
            if consecutive_low_yield >= 2:
                print(f'\nQuality gate: 2 consecutive batches with <5% yield. Stopping.')
                update_operation_state(offset, total_count, status='paused_low_yield')
                break
        else:
            consecutive_low_yield = 0
    
    print(f'\nFinished. Processed {offset}/{total_count} movies.')
    update_operation_state(offset, total_count, status='completed')

if __name__ == '__main__':
    main()
