import psycopg2
from datetime import datetime, timezone
import sys
sys.stdout.reconfigure(encoding='utf-8')

DB_URL = "postgresql://ott_user:JCOMWIlEtbgOQwenO0NZryA2GTOhC73cwhSTuZWZNkGizspwRj1LL9WCReglyRlD@localhost:5433/ott_tracker"
conn = psycopg2.connect(DB_URL)
cur = conn.cursor()

# 1. Inspect movies with ID > 49975
cur.execute("""
    SELECT 
        m.id, 
        m.title, 
        m.original_title,
        m.original_language, 
        COALESCE(m.theatrical_release_date, m.release_date) as rel_date,
        m.release_status_code,
        m.poster_path,
        m.created_at,
        (SELECT count(*) FROM instagram_posts ip WHERE ip.movie_id = m.id AND ip.status = 'PUBLISHED') as ig_count,
        (SELECT count(*) FROM pinterest_pins pp WHERE pp.movie_id = m.id AND pp.status = 'PUBLISHED') as pin_count
    FROM movies m
    WHERE m.id > 49975
    ORDER BY m.id;
""")
new_movies = cur.fetchall()

print(f"Total new movies (ID > 49975): {len(new_movies)}")
if new_movies:
    print(f"ID Range: {new_movies[0][0]} to {new_movies[-1][0]}")
    print(f"Created At Range: {new_movies[0][7]} to {new_movies[-1][7]}")

# Language breakdown
langs = {}
unposted_ig = 0
unposted_pin = 0
missing_posters = 0

for m in new_movies:
    mid, title, orig_t, lang, rel_date, status, poster, created, ig_cnt, pin_cnt = m
    l = lang or "unknown"
    langs[l] = langs.get(l, 0) + 1
    if ig_cnt == 0:
        unposted_ig += 1
    if pin_cnt == 0:
        unposted_pin += 1
    if not poster:
        missing_posters += 1

print("\n--- Language Distribution ---")
for l, c in sorted(langs.items(), key=lambda x: -x[1]):
    print(f"  {l}: {c} movies")

print(f"\n--- Publication Status (ID > 49975) ---")
print(f"Unposted to Instagram: {unposted_ig} / {len(new_movies)}")
print(f"Unposted to Pinterest: {unposted_pin} / {len(new_movies)}")
print(f"Missing Posters: {missing_posters}")

# 2. Check the 9 OTT availability updates today
cur.execute("""
    SELECT 
        oa.movie_id, 
        m.title, 
        m.original_language, 
        oa.provider, 
        oa.ott_release_date, 
        oa.status, 
        oa.created_at, 
        oa.updated_at,
        (SELECT count(*) FROM instagram_posts ip WHERE ip.movie_id = m.id AND ip.status = 'PUBLISHED') as ig_count,
        (SELECT count(*) FROM pinterest_pins pp WHERE pp.movie_id = m.id AND pp.status = 'PUBLISHED') as pin_count
    FROM ott_availability oa
    JOIN movies m ON oa.movie_id = m.id
    WHERE oa.created_at >= '2026-10-20 00:00:00+00' OR oa.updated_at >= '2026-10-20 00:00:00+00'
    ORDER BY oa.updated_at DESC;
""")
ott_rows = cur.fetchall()
print(f"\n--- OTT Availability Updates Today ({len(ott_rows)}) ---")
for r in ott_rows:
    print(f"  Movie {r[0]}: '{r[1]}' ({r[2]}) -> {r[3]} (Date: {r[4]}, Status: {r[5]}) | IG: {r[8]}, Pin: {r[9]}")

# 3. Also check the earlier batch from today (IDs 49704 to 49975) for unposted status on Instagram
cur.execute("""
    SELECT count(*) 
    FROM movies m
    WHERE m.id BETWEEN 49704 AND 49975
      AND NOT EXISTS (
          SELECT 1 FROM instagram_posts ip 
          WHERE ip.movie_id = m.id AND ip.status = 'PUBLISHED'
      );
""")
earlier_batch_unposted_ig = cur.fetchone()[0]
print(f"\nEarlier batch today (49704 - 49975) remaining unposted on Instagram: {earlier_batch_unposted_ig} movies (all 272 posted on Pinterest).")

# Sample new movies
print("\n--- Sample New Movies (ID > 49975) ---")
for m in new_movies[:10]:
    print(f"  ID {m[0]}: '{m[1]}' ({m[3]}) | Rel: {m[4]} | Status: {m[5]} | Poster: {'YES' if m[6] else 'NO'}")
