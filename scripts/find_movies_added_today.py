import sys
import psycopg2
from collections import Counter
from datetime import datetime

sys.path.insert(0, ".")
sys.stdout.reconfigure(encoding='utf-8')

from app.services.languages import language_name

DB_URL = "postgresql://ott_user:JCOMWIlEtbgOQwenO0NZryA2GTOhC73cwhSTuZWZNkGizspwRj1LL9WCReglyRlD@localhost:5433/ott_tracker"

def main():
    conn = psycopg2.connect(DB_URL)
    cur = conn.cursor()

    cur.execute('''
        SELECT m.id, m.title, m.original_language, m.release_date, m.poster_path, m.created_at,
               (SELECT provider FROM ott_availability o WHERE o.movie_id = m.id ORDER BY o.id DESC LIMIT 1) as ott,
               (SELECT rating FROM movie_ratings mr WHERE mr.movie_id = m.id AND mr.source = 'IMDb' LIMIT 1) as imdb,
               (SELECT count(*) FROM pinterest_pins p WHERE p.movie_id = m.id AND p.status = 'PUBLISHED') as pin_cnt,
               (SELECT count(*) FROM instagram_posts ig WHERE ig.movie_id = m.id AND ig.status = 'PUBLISHED') as ig_cnt
        FROM movies m
        WHERE m.created_at >= '2026-10-24 00:00:00+00'
        ORDER BY m.id DESC;
    ''')
    rows = cur.fetchall()

    print(f"Total movies added today (Oct 24, 2026): {len(rows)}")

    by_lang = Counter((r[2] or "unknown").lower() for r in rows)
    has_poster = sum(1 for r in rows if r[4] and r[4].strip())
    no_poster = len(rows) - has_poster
    has_ott = sum(1 for r in rows if r[6])
    has_imdb = sum(1 for r in rows if r[7])
    pinned = sum(1 for r in rows if r[8] > 0)
    ig_posted = sum(1 for r in rows if r[9] > 0)

    print(f"Has authentic poster: {has_poster} | Missing poster: {no_poster}")
    print(f"Has OTT availability: {has_ott} | Has IMDb rating: {has_imdb}")
    print(f"Already pinned to Pinterest: {pinned} | Already posted to Instagram: {ig_posted}")
    print("\nLanguage breakdown:")
    for lang, count in by_lang.most_common():
        name = language_name(lang) if lang != "unknown" else "Unknown"
        print(f"  - {name} ({lang}): {count} movies")

    print("\nSample of newest movies added today:")
    for r in rows[:35]:
        mid, title, lang, rdate, poster, created_at, ott, imdb, p_cnt, i_cnt = r
        lang_str = language_name(lang) if lang else "Cinema"
        poster_flag = "✓ Poster" if (poster and poster.strip()) else "✗ No Poster"
        ott_str = f"OTT: {ott}" if ott else "No OTT yet"
        imdb_str = f"IMDb {imdb}★" if imdb else "No IMDb"
        posted_str = []
        if p_cnt > 0: posted_str.append("Pinterest")
        if i_cnt > 0: posted_str.append("Instagram")
        status_tag = f"[{', '.join(posted_str)}]" if posted_str else "[Unposted]"

        print(f"  ID {mid:5d} | {title[:32]:32s} | {lang_str:12s} | {str(rdate):10s} | {poster_flag} | {ott_str:18s} | {imdb_str:10s} | {status_tag}")

    cur.close()
    conn.close()

if __name__ == "__main__":
    main()
