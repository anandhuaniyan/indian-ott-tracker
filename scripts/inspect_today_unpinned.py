import sys
import psycopg2
from collections import Counter

sys.path.insert(0, ".")
sys.stdout.reconfigure(encoding='utf-8')

from app.services.languages import language_name

DB_URL = "postgresql://ott_user:JCOMWIlEtbgOQwenO0NZryA2GTOhC73cwhSTuZWZNkGizspwRj1LL9WCReglyRlD@localhost:5433/ott_tracker"

def main():
    conn = psycopg2.connect(DB_URL)
    cur = conn.cursor()

    cur.execute('''
        SELECT m.id, m.title, m.original_language, m.release_date, m.poster_path, m.overview,
               string_agg(DISTINCT g.name, ', ') as genres
        FROM movies m
        LEFT JOIN movie_genres mg ON m.id = mg.movie_id
        LEFT JOIN genres g ON mg.genre_id = g.id
        WHERE m.created_at >= '2026-10-24 00:00:00+00'
          AND m.poster_path IS NOT NULL
          AND m.poster_path != ''
          AND (SELECT count(*) FROM pinterest_pins p WHERE p.movie_id = m.id AND p.status = 'PUBLISHED') = 0
        GROUP BY m.id, m.title, m.original_language, m.release_date, m.poster_path, m.overview
        ORDER BY m.id DESC;
    ''')
    rows = cur.fetchall()

    print(f"Total unpinned movies added today with poster: {len(rows)}")
    by_lang = Counter((r[2] or "unknown").lower() for r in rows)
    for lang, count in by_lang.most_common():
        print(f"  {language_name(lang)} ({lang}): {count}")

    print("\nSample candidates:")
    for r in rows[:15]:
        print(f"  ID {r[0]}: {r[1]} ({r[2]}) - {r[3]} | poster: {r[4]}")

    cur.close()
    conn.close()

if __name__ == "__main__":
    main()
