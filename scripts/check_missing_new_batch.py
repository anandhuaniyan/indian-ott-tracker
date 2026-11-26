import psycopg2, os
import sys
sys.stdout.reconfigure(encoding='utf-8')

DB_URL = 'postgresql://ott_user:JCOMWIlEtbgOQwenO0NZryA2GTOhC73cwhSTuZWZNkGizspwRj1LL9WCReglyRlD@localhost:5433/ott_tracker'
conn = psycopg2.connect(DB_URL)
cur = conn.cursor()

cur.execute("""
    SELECT id, title, original_language, poster_path, backdrop_path, tmdb_id, release_status_code,
           COALESCE(theatrical_release_date, release_date) as rel_date, overview
    FROM movies 
    WHERE id > 49975
    ORDER BY id;
""")
movies = cur.fetchall()

missing_on_disk = []
for m in movies:
    mid, title, lang, p_path, b_path, tmdb_id, status, rel_date, overview = m
    local_exists = False
    if p_path:
        lp = p_path.lstrip('/')
        if os.path.exists(lp):
            local_exists = True
    if not local_exists:
        missing_on_disk.append(m)

print(f"Total new movies: {len(movies)}")
print(f"Movies with valid poster on disk: {len(movies) - len(missing_on_disk)}")
print(f"Movies missing poster on disk: {len(missing_on_disk)}")

print("\nAll missing on disk:")
for m in missing_on_disk:
    print(f"  ID {m[0]}: '{m[1]}' ({m[2]}) | TMDB {m[5]} | Path: {m[3]}")
