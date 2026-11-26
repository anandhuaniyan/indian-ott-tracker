import psycopg2
from psycopg2.extras import RealDictCursor
from app.config.settings import settings

DATABASE_URL = settings.DATABASE_URL.replace("postgresql+psycopg://", "postgresql://").replace("@postgres:5432", "@localhost:5433")

def run():
    conn = psycopg2.connect(DATABASE_URL)
    cur = conn.cursor(cursor_factory=RealDictCursor)
    
    # 1. Find ANY movies in the range with an OTT release date
    cur.execute("""
        SELECT m.id, m.title, oa.ott_release_date, oa.provider, oa.updated_at
        FROM movies m
        JOIN ott_availability oa ON m.id = oa.movie_id
        WHERE m.id BETWEEN 2013 AND 2518
          AND oa.ott_release_date IS NOT NULL
          AND oa.country = 'IN';
    """)
    results = cur.fetchall()
    print("--- MOVIES WITH OTT DATES ---")
    for row in results:
        print(row)
        
    # 2. Find movies updated in the last 7 days (even if no date added)
    cur.execute("""
        SELECT m.id, m.title, oa.updated_at, oa.provider, oa.source_type
        FROM movies m
        JOIN ott_availability oa ON m.id = oa.movie_id
        WHERE m.id BETWEEN 2013 AND 2518
          AND oa.updated_at > NOW() - INTERVAL '7 days'
          AND oa.country = 'IN'
        ORDER BY oa.updated_at DESC
        LIMIT 10;
    """)
    updated = cur.fetchall()
    print("\n--- RECENTLY UPDATED OTT AVAILABILITY ---")
    for row in updated:
        print(row)

    cur.close()
    conn.close()

if __name__ == "__main__":
    run()
