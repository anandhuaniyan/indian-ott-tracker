import sys
import psycopg2
from collections import defaultdict

sys.stdout.reconfigure(encoding='utf-8')
sys.stderr.reconfigure(encoding='utf-8')

conn = psycopg2.connect('postgresql://ott_user:JCOMWIlEtbgOQwenO0NZryA2GTOhC73cwhSTuZWZNkGizspwRj1LL9WCReglyRlD@localhost:5433/ott_tracker')
cur = conn.cursor()

# 1. OTT Announcements added today (2026-10-23)
cur.execute('''
    SELECT oa.id, oa.movie_id, m.title, m.original_language, oa.provider, oa.ott_release_date, oa.country, oa.status,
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

# 2. Release dates / announcements added today (movie_release_dates)
cur.execute('''
    SELECT mrd.id, mrd.movie_id, m.title, m.original_language, mrd.release_date,
           (SELECT count(*) FROM pinterest_pins p WHERE p.movie_id = m.id AND p.status = 'PUBLISHED') as pinned,
           (SELECT count(*) FROM instagram_posts ig WHERE ig.movie_id = m.id AND ig.status = 'PUBLISHED') as ig_posted,
           m.poster_path IS NOT NULL as has_poster
    FROM movie_release_dates mrd
    JOIN movies m ON mrd.movie_id = m.id
    WHERE mrd.created_at >= '2026-10-23 00:00:00+00'
      AND ((SELECT count(*) FROM pinterest_pins p WHERE p.movie_id = m.id AND p.status = 'PUBLISHED') = 0
           OR (SELECT count(*) FROM instagram_posts ig WHERE ig.movie_id = m.id AND ig.status = 'PUBLISHED') = 0)
    ORDER BY mrd.id DESC;
''')
unposted_dates = cur.fetchall()

# 3. Movies created today in database
cur.execute('''
    SELECT m.id, m.title, m.original_language, m.release_date, m.theatrical_release_date, m.poster_path, m.overview,
           (SELECT count(*) FROM pinterest_pins p WHERE p.movie_id = m.id AND p.status = 'PUBLISHED') as pinned,
           (SELECT count(*) FROM instagram_posts ig WHERE ig.movie_id = m.id AND ig.status = 'PUBLISHED') as ig_posted
    FROM movies m
    WHERE m.created_at >= '2026-10-23 00:00:00+00'
      AND ((SELECT count(*) FROM pinterest_pins p WHERE p.movie_id = m.id AND p.status = 'PUBLISHED') = 0
           OR (SELECT count(*) FROM instagram_posts ig WHERE ig.movie_id = m.id AND ig.status = 'PUBLISHED') = 0)
    ORDER BY m.id DESC;
''')
unposted_movies = cur.fetchall()

print("="*70)
print(f"SUMMARY OF UNPOSTED CONTENT ADDED TODAY (2026-10-23)")
print("="*70)
print(f"1. New OTT Availability Announcements pending: {len(unposted_ott)}")
print(f"2. New Theatrical / Release Date Announcements pending: {len(unposted_dates)}")
print(f"3. New Movies added today pending post: {len(unposted_movies)}")

print("\n" + "="*70)
print("SECTION 1: NEW OTT AVAILABILITY ANNOUNCEMENTS ADDED TODAY")
print("="*70)
# Group by movie
ott_by_movie = defaultdict(list)
for r in unposted_ott:
    oaid, mid, title, lang, provider, adate, country, status, pinned, ig, has_poster = r
    ott_by_movie[(mid, title, lang, pinned, ig, has_poster)].append(f"{provider} ({country}) on {adate or 'TBA'}")

for (mid, title, lang, pinned, ig, has_poster), provs in ott_by_movie.items():
    print(f"• [{lang.upper()}] ID {mid}: {title} | Poster: {has_poster} | Pinned: {pinned} | IG: {ig}")
    print(f"  Platforms: {', '.join(provs)}")

print("\n" + "="*70)
print("SECTION 2: NEW THEATRICAL / RELEASE DATE ANNOUNCEMENTS ADDED TODAY")
print("="*70)
date_by_movie = defaultdict(list)
for r in unposted_dates:
    rdid, mid, title, lang, rdate, pinned, ig, has_poster = r
    date_by_movie[(mid, title, lang, pinned, ig, has_poster)].append(str(rdate))

for (mid, title, lang, pinned, ig, has_poster), dates in list(date_by_movie.items())[:15]:
    print(f"• [{lang.upper()}] ID {mid}: {title} | Rel: {', '.join(dates)} | Poster: {has_poster} | Pinned: {pinned} | IG: {ig}")

if len(date_by_movie) > 15:
    print(f"  ... and {len(date_by_movie) - 15} more date announcement movies")

print("\n" + "="*70)
print("SECTION 3: NEW MOVIES ADDED TODAY (BY LANGUAGE)")
print("="*70)
movies_by_lang = defaultdict(list)
for m in unposted_movies:
    mid, title, lang, rdate, trdate, poster, overview, pinned, ig = m
    movies_by_lang[lang].append({
        'id': mid,
        'title': title,
        'date': trdate or rdate,
        'has_poster': bool(poster),
        'pinned': pinned,
        'ig': ig
    })

for lang, mlist in sorted(movies_by_lang.items(), key=lambda x: len(x[1]), reverse=True):
    with_poster_count = sum(1 for x in mlist if x['has_poster'])
    print(f"\nLanguage: {lang.upper()} ({len(mlist)} total, {with_poster_count} with poster)")
    for m in mlist[:6]:
        p_tag = "Has Poster" if m['has_poster'] else "No Poster"
        print(f"  - [{m['id']}] {m['title']} ({m['date']}) [{p_tag}] -> Pinned: {m['pinned']} | IG: {m['ig']}")
    if len(mlist) > 6:
        print(f"    ... and {len(mlist) - 6} more")

cur.close()
conn.close()
