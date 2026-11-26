"""Direct test of worker functions."""
import sys
sys.path.insert(0, '.')
from identity_resolution_worker import resolve_imdb_id, run_sql

# Get one movie from DB
sql = """
    SELECT m.id, m.title, m.tmdb_id, m.release_date, m.original_language, m.original_title
    FROM movies m
    WHERE m.tmdb_id IS NOT NULL
      AND NOT EXISTS (
        SELECT 1 FROM external_ids eid
        WHERE eid.movie_id = m.id AND eid.provider = 'imdb' AND eid.external_id ~ '^tt[0-9]{7,10}'
      )
      AND m.original_language IN ('ml','ta','te','hi','kn')
      AND EXTRACT(YEAR FROM m.release_date) >= 2024
    ORDER BY m.popularity DESC NULLS LAST
    LIMIT 20
"""
result = run_sql(sql)
print('SQL result:')
print(result)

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

print(f'\nGot {len(movies)} movies\n')
resolved = 0
for movie in movies:
    print(f"Processing: {movie['title']} (TMDB:{movie['tmdb_id']})", flush=True)
    imdb_id, source, key = resolve_imdb_id(movie)
    if imdb_id:
        print(f"  => RESOLVED: {imdb_id} via {source}")
        resolved += 1
    else:
        print(f"  => NOT FOUND")

print(f"\n=== Yield: {resolved}/{len(movies)} resolved ===")
