import psycopg2
from datetime import datetime, timezone

DB_URL = 'postgresql://ott_user:JCOMWIlEtbgOQwenO0NZryA2GTOhC73cwhSTuZWZNkGizspwRj1LL9WCReglyRlD@localhost:5433/ott_tracker'
conn = psycopg2.connect(DB_URL)
cur = conn.cursor()

# Check total movies
cur.execute('SELECT count(*) FROM movies;')
total = cur.fetchone()[0]

# Check movies created in past 6 months
cur.execute("SELECT count(*) FROM movies WHERE created_at >= NOW() - INTERVAL '6 months';")
created_past_6m = cur.fetchone()[0]

# Check movies released in past 6 months
cur.execute("SELECT count(*) FROM movies WHERE release_date >= CURRENT_DATE - INTERVAL '6 months';")
released_past_6m = cur.fetchone()[0]

# Check movies released in 2026
cur.execute("SELECT count(*) FROM movies WHERE release_date >= '2026-01-01';")
released_2026 = cur.fetchone()[0]

# Check max created_at and min created_at
cur.execute("SELECT min(created_at), max(created_at), min(release_date), max(release_date) FROM movies;")
min_c, max_c, min_r, max_r = cur.fetchone()

print(f'Total movies: {total}')
print(f'Movies created past 6m (created_at >= NOW() - 6 mon): {created_past_6m}')
print(f'Movies released past 6m (release_date >= TODAY - 6 mon): {released_past_6m}')
print(f'Movies released in 2026+: {released_2026}')
print(f'Created range: {min_c} to {max_c}')
print(f'Release range: {min_r} to {max_r}')
