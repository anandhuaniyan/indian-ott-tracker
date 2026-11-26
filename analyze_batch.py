from sqlalchemy import create_engine, text
from app.config.settings import settings

# DB connection configuration
DB_URL = settings.DATABASE_URL.replace("@postgres:5432", "@localhost:5433")

engine = create_engine(DB_URL)

def run_analysis():
    with engine.connect() as conn:
        print("Connected.")
        
        # 1. Fetch the 3 UPDATED movies
        print("Querying updated...")
        updated_query = text("SELECT id, title, updated_at FROM movies WHERE id BETWEEN 2013 AND 2518 AND audit_status = 'UPDATED';")
        updated_results = conn.execute(updated_query).fetchall()
        print(f"Updated results: {len(updated_results)}")
        for row in updated_results:
            print(dict(row._mapping))
            
        # 2. Fetch a sample of 50 NO_CHANGE movies
        print("Querying NO_CHANGE...")
        no_change_query = text("SELECT id, title, imdb_id, tmdb_id, release_date, poster_path, overview FROM movies WHERE id BETWEEN 2013 AND 2518 AND audit_status = 'NO_CHANGE' LIMIT 50;")
        no_change_results = conn.execute(no_change_query)
        columns = no_change_results.keys()
        no_change_data = [dict(zip(columns, row)) for row in no_change_results.fetchall()]
        print(f"NO_CHANGE sample results: {len(no_change_data)}")
        
        print("\nNO_CHANGE_SAMPLE_METADATA_ANALYSIS:")
        key_fields = ['imdb_id', 'tmdb_id', 'release_date', 'poster_path', 'overview']
        for record in no_change_data:
            missing = [field for field in key_fields if not record.get(field)]
            if missing:
                print(f"ID {record['id']} ({record.get('title')}): Missing {missing}")

if __name__ == "__main__":
    run_analysis()
