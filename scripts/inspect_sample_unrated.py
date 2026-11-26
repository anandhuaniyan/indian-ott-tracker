import psycopg2
import sys
sys.stdout.reconfigure(encoding='utf-8')

DB_URL = "postgresql://ott_user:JCOMWIlEtbgOQwenO0NZryA2GTOhC73cwhSTuZWZNkGizspwRj1LL9WCReglyRlD@localhost:5433/ott_tracker"
conn = psycopg2.connect(DB_URL)
cur = conn.cursor()

cur.execute("""
    SELECT 
        m.id, m.title, m.release_date, m.theatrical_release_date,
        ext.external_id as imdb_id,
        mr.status, mr.rating
    FROM movies m
    LEFT JOIN external_ids ext ON m.id = ext.movie_id AND LOWER(ext.provider) = 'imdb' AND ext.external_id ~ '^tt[0-9]{7,10}$'
    LEFT JOIN movie_ratings mr ON m.id = mr.movie_id AND LOWER(mr.source) = 'imdb'
    WHERE (mr.rating IS NULL OR mr.rating <= 0 OR mr.rating > 10)
      AND (
        COALESCE(m.theatrical_release_date, m.release_date) >= CURRENT_DATE - INTERVAL '180 days'
        OR EXISTS (
            SELECT 1 FROM ott_availability oa 
            WHERE oa.movie_id = m.id 
              AND (oa.ott_release_date >= CURRENT_DATE - INTERVAL '180 days' OR oa.created_at >= NOW() - INTERVAL '180 days')
        )
      )
    ORDER BY m.id
    LIMIT 20;
""")
print("Sample past 6m movies without rating:")
for r in cur.fetchall():
    print(f"Movie {r[0]}: '{r[1]}' | Rel: {r[2]} | Theatrical: {r[3]} | IMDb ID: {r[4]} | Status: {r[5]}")
