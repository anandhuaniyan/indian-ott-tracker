import psycopg2, os
import sys
sys.stdout.reconfigure(encoding='utf-8')

DB_URL = 'postgresql://ott_user:JCOMWIlEtbgOQwenO0NZryA2GTOhC73cwhSTuZWZNkGizspwRj1LL9WCReglyRlD@localhost:5433/ott_tracker'
conn = psycopg2.connect(DB_URL)
cur = conn.cursor()
cur.execute('SELECT id, title, original_language, poster_path, backdrop_path, tmdb_id, overview FROM movies WHERE id > 49975 ORDER BY id;')
movies = cur.fetchall()

missing = []
for m in movies:
    mid, title, lang, p, b, tmdb, overview = m
    local_img = None
    for cand in [
        f'media/posters/tmdb/movie-{mid}.jpg',
        p.lstrip('/') if p else None,
        f'media/posters/tmdb{p}' if p else None,
        f'media/posters{p}' if p else None,
        b.lstrip('/') if b else None,
        f'media/posters/tmdb{b}' if b else None,
    ]:
        if cand and os.path.exists(cand):
            local_img = cand
            break
    if not local_img:
        missing.append((mid, title, lang, tmdb, overview))

print(f"Total still missing: {len(missing)}")
for mid, title, lang, tmdb, overview in missing:
    print(f"  ID {mid}: '{title}' ({lang}) | TMDB {tmdb} | {overview[:50] if overview else 'No overview'}")
