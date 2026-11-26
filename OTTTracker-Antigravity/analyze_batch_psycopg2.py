import psycopg2
from psycopg2.extras import RealDictCursor
from app.config.settings import settings

database_url = settings.DATABASE_URL.replace("postgresql+psycopg://", "postgresql://").replace("@postgres:5432", "@localhost:5433")
conn = psycopg2.connect(database_url)
cur = conn.cursor(cursor_factory=RealDictCursor)

print("Querying updated...")
cur.execute("SELECT id, title, updated_at FROM movies WHERE id BETWEEN 2013 AND 2518 AND audit_status = 'UPDATED';")
updated_results = cur.fetchall()
print(f"Updated results: {len(updated_results)}")
for row in updated_results:
    print(row)

print("Querying NO_CHANGE...")
cur.execute("SELECT id, title, imdb_id, tmdb_id, release_date, poster_path, overview FROM movies WHERE id BETWEEN 2013 AND 2518 AND audit_status = 'NO_CHANGE' LIMIT 50;")
no_change_results = cur.fetchall()
print(f"NO_CHANGE sample results: {len(no_change_results)}")

key_fields = ['imdb_id', 'tmdb_id', 'release_date', 'poster_path', 'overview']
for record in no_change_results:
    missing = [field for field in key_fields if not record.get(field)]
    if missing:
        print(f"ID {record['id']} ({record.get('title')}): Missing {missing}")

cur.close()
conn.close()
