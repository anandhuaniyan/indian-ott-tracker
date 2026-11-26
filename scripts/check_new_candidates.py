import sys
import psycopg2

sys.stdout.reconfigure(encoding='utf-8')
sys.stderr.reconfigure(encoding='utf-8')

conn = psycopg2.connect('postgresql://ott_user:JCOMWIlEtbgOQwenO0NZryA2GTOhC73cwhSTuZWZNkGizspwRj1LL9WCReglyRlD@localhost:5433/ott_tracker')
cur = conn.cursor()

print("=== 1. NEW OTT RELEASES / ANNOUNCEMENTS ADDED TODAY ===")
cur.execute('''
    SELECT oa.id, oa.movie_id, m.title, m.original_language, oa.provider, oa.ott_release_date, oa.country,
           (SELECT count(*) FROM pinterest_pins p WHERE p.movie_id = m.id AND p.status = 'PUBLISHED') as pinned,
           (SELECT count(*) FROM instagram_posts ig WHERE ig.movie_id = m.id AND ig.status = 'PUBLISHED') as ig_posted,
           m.poster_path IS NOT NULL as has_poster
    FROM ott_availability oa
    JOIN movies m ON oa.movie_id = m.id
    WHERE oa.created_at >= '2026-10-23 00:00:00+00'
      AND ((SELECT count(*) FROM pinterest_pins p WHERE p.movie_id = m.id AND p.status = 'PUBLISHED') = 0
           OR (SELECT count(*) FROM instagram_posts ig WHERE ig.movie_id = m.id AND ig.status = 'PUBLISHED') = 0)
    ORDER BY oa.id DESC;
''')
unposted_ott = cur.fetchall()
print(f"Total unposted/partially posted OTT announcements today: {len(unposted_ott)}")
for r in unposted_ott:
    print(f"OTT ID {r[0]}: Movie {r[1]} - '{r[2]}' ({r[3]}) -> {r[4]} [{r[5]}] ({r[6]}) | Pinned: {r[7]} | IG: {r[8]} | Poster: {r[9]}")


print("\n=== 2. NEW MOVIES ADDED TODAY (UNPOSTED TO PINTEREST & IG) ===")
cur.execute('''
    SELECT m.id, m.title, m.original_language, m.release_date, m.theatrical_release_date, m.poster_path,
           (SELECT count(*) FROM pinterest_pins p WHERE p.movie_id = m.id AND p.status = 'PUBLISHED') as pinned,
           (SELECT count(*) FROM instagram_posts ig WHERE ig.movie_id = m.id AND ig.status = 'PUBLISHED') as ig_posted
    FROM movies m
    WHERE m.created_at >= '2026-10-23 00:00:00+00'
      AND m.poster_path IS NOT NULL
      AND (SELECT count(*) FROM pinterest_pins p WHERE p.movie_id = m.id AND p.status = 'PUBLISHED') = 0
    ORDER BY m.id DESC;
''')
unposted = cur.fetchall()
print(f"Total Unposted Today (with poster): {len(unposted)}")

by_lang = {}
for r in unposted:
    by_lang.setdefault(r[2], []).append(r)

for lang, movies in by_lang.items():
    print(f"\nLanguage [{lang}] ({len(movies)} movies):")
    for m in movies[:6]:
        print(f"  - ID {m[0]}: '{m[1]}' (Release: {m[4] or m[3]})")
    if len(movies) > 6:
        print(f"    ... and {len(movies)-6} more")

print("\n=== 3. CHECK FOR ANY UNPOSTED INDIAN MOVIES IN DB ===")
cur.execute('''
    SELECT m.id, m.title, m.original_language, m.release_date, m.poster_path,
           (SELECT count(*) FROM pinterest_pins p WHERE p.movie_id = m.id AND p.status = 'PUBLISHED') as pinned,
           (SELECT count(*) FROM instagram_posts ig WHERE ig.movie_id = m.id AND ig.status = 'PUBLISHED') as ig_posted
    FROM movies m
    WHERE m.original_language IN ('hi', 'ta', 'te', 'ml', 'kn', 'bn', 'mr', 'pa')
      AND m.poster_path IS NOT NULL
      AND ((SELECT count(*) FROM pinterest_pins p WHERE p.movie_id = m.id AND p.status = 'PUBLISHED') = 0
           OR (SELECT count(*) FROM instagram_posts ig WHERE ig.movie_id = m.id AND ig.status = 'PUBLISHED') = 0)
    ORDER BY m.id DESC
    LIMIT 20;
''')
indian_unposted = cur.fetchall()
print(f"Unposted Indian language movies found: {len(indian_unposted)}")
for r in indian_unposted:
    print(f"  - ID {r[0]}: '{r[1]}' ({r[2]}) | Pinned: {r[5]} | IG: {r[6]}")

cur.close()
conn.close()
