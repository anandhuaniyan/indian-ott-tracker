import sys
import os
import psycopg2
from datetime import datetime, date

sys.stdout.reconfigure(encoding='utf-8')
sys.stderr.reconfigure(encoding='utf-8')

conn = psycopg2.connect('postgresql://ott_user:JCOMWIlEtbgOQwenO0NZryA2GTOhC73cwhSTuZWZNkGizspwRj1LL9WCReglyRlD@localhost:5433/ott_tracker')
cur = conn.cursor()

# Get column names
cur.execute("SELECT column_name FROM information_schema.columns WHERE table_name = 'ott_availability';")
ott_cols = [r[0] for r in cur.fetchall()]
print('ott_availability columns:', ott_cols)

cur.execute("SELECT column_name FROM information_schema.columns WHERE table_name = 'movie_release_dates';")
mrd_cols = [r[0] for r in cur.fetchall()]
print('movie_release_dates columns:', mrd_cols)

# 1. Movies added today (2026-10-23)
cur.execute('''
    SELECT m.id, m.title, m.original_language, m.release_date, m.theatrical_release_date, m.poster_path, m.overview,
           (SELECT count(*) FROM pinterest_pins p WHERE p.movie_id = m.id AND p.status = 'PUBLISHED') as pinned,
           (SELECT count(*) FROM instagram_posts ig WHERE ig.movie_id = m.id AND ig.status = 'PUBLISHED') as ig_posted
    FROM movies m
    WHERE m.created_at >= '2026-10-23 00:00:00+00'
    ORDER BY m.id DESC;
''')
movies_today = cur.fetchall()

print(f"\n=======================================================")
print(f"1. MOVIES ADDED TODAY (2026-10-23): {len(movies_today)}")
print(f"=======================================================")
for m in movies_today:
    mid, title, lang, rdate, trdate, poster, overview, pinned, ig = m
    status_social = []
    if pinned: status_social.append(f"Pinned ({pinned})")
    if ig: status_social.append(f"IG ({ig})")
    social_str = ", ".join(status_social) if status_social else "UNPOSTED"
    print(f"[{social_str}] ID {mid}: {title} | Lang: {lang} | Rel: {trdate or rdate} | Poster: {bool(poster)}")

# 2. OTT Availability updates added today
cur.execute('''
    SELECT oa.id, oa.movie_id, m.title, m.original_language, oa.provider, oa.ott_release_date, oa.country, oa.status,
           (SELECT count(*) FROM pinterest_pins p WHERE p.movie_id = m.id AND p.status = 'PUBLISHED') as pinned,
           (SELECT count(*) FROM instagram_posts ig WHERE ig.movie_id = m.id AND ig.status = 'PUBLISHED') as ig_posted
    FROM ott_availability oa
    JOIN movies m ON oa.movie_id = m.id
    WHERE oa.created_at >= '2026-10-23 00:00:00+00'
    ORDER BY oa.id DESC;
''')
ott_today = cur.fetchall()

print(f"\n=======================================================")
print(f"2. OTT AVAILABILITY / STREAMING ANNOUNCEMENTS ADDED TODAY: {len(ott_today)}")
print(f"=======================================================")
for r in ott_today:
    oaid, mid, title, lang, plat, adate, country, oastatus, pinned, ig = r
    status_social = []
    if pinned: status_social.append(f"Pinned ({pinned})")
    if ig: status_social.append(f"IG ({ig})")
    social_str = ", ".join(status_social) if status_social else "UNPOSTED"
    print(f"[{social_str}] Movie {mid}: {title} ({lang}) -> {plat} on {adate} ({country}) [Status: {oastatus}]")

# 3. Release dates added today
rd_date_col = 'release_date' if 'release_date' in mrd_cols else mrd_cols[1]
cur.execute(f'''
    SELECT mrd.id, mrd.movie_id, m.title, m.original_language, mrd.{rd_date_col},
           (SELECT count(*) FROM pinterest_pins p WHERE p.movie_id = m.id AND p.status = 'PUBLISHED') as pinned,
           (SELECT count(*) FROM instagram_posts ig WHERE ig.movie_id = m.id AND ig.status = 'PUBLISHED') as ig_posted
    FROM movie_release_dates mrd
    JOIN movies m ON mrd.movie_id = m.id
    WHERE mrd.created_at >= '2026-10-23 00:00:00+00'
    ORDER BY mrd.id DESC;
''')
rd_today = cur.fetchall()
print(f"\n=======================================================")
print(f"3. THEATRICAL / RELEASE DATES ADDED TODAY: {len(rd_today)}")
print(f"=======================================================")
for r in rd_today:
    rdid, mid, title, lang, rdate, pinned, ig = r
    status_social = []
    if pinned: status_social.append(f"Pinned ({pinned})")
    if ig: status_social.append(f"IG ({ig})")
    social_str = ", ".join(status_social) if status_social else "UNPOSTED"
    print(f"[{social_str}] Movie {mid}: {title} ({lang}) -> {rdate}")

# 4. Also check yesterday (2026-10-22) just in case timezone difference:
cur.execute('''
    SELECT count(*),
           sum(CASE WHEN (SELECT count(*) FROM pinterest_pins p WHERE p.movie_id = m.id AND p.status = 'PUBLISHED') = 0 THEN 1 ELSE 0 END) as unpinned
    FROM movies m
    WHERE m.created_at >= '2026-10-22 00:00:00+00' AND m.created_at < '2026-10-23 00:00:00+00';
''')
yesterday_stats = cur.fetchone()
print(f"\n=======================================================")
print(f"4. MOVIES ADDED ON OCT 22 (PAST 24-36 HOURS): Total: {yesterday_stats[0]} | Unpinned: {yesterday_stats[1]}")
print(f"=======================================================")

cur.close()
conn.close()
