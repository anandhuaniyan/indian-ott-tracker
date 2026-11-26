import psycopg2
from psycopg2.extras import RealDictCursor
from app.config.settings import settings

DATABASE_URL = settings.DATABASE_URL.replace("postgresql+psycopg://", "postgresql://").replace("@postgres:5432", "@localhost:5433")

def run():
    conn = psycopg2.connect(DATABASE_URL)
    cur = conn.cursor(cursor_factory=RealDictCursor)
    
    # Check BackfillRecords for the 2013-2518 range
    cur.execute("""
        SELECT status, COUNT(*) 
        FROM backfill_records 
        WHERE operation = 'operations.ott_catalogue_audit'
          AND entity_id BETWEEN 2013 AND 2518
        GROUP BY status;
    """)
    print("--- BACKFILL RECORD STATUS ---")
    print(cur.fetchall())

    # Look for movies that were NOT 'DONE' or had some specific detail
    cur.execute("""
        SELECT entity_id, status, last_error, updated_at
        FROM backfill_records
        WHERE operation = 'operations.ott_catalogue_audit'
          AND entity_id BETWEEN 2013 AND 2518
          AND status != 'DONE'
        LIMIT 10;
    """)
    print("\n--- NON-DONE RECORDS ---")
    for row in updated: # Wait, I used 'updated' variable from previous thought? No, I'll just print directly.
        pass
    results = cur.fetchall()
    for row in results:
        print(row)

    cur.close()
    conn.close()

if __name__ == "__main__":
    run()
