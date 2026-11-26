import psycopg2
from app.config.settings import settings

database_url = settings.DATABASE_URL.replace('postgresql+psycopg://', 'postgresql://').replace('@postgres:5432', '@localhost:5433')
conn = psycopg2.connect(database_url)
cur = conn.cursor()
cur.execute("SELECT column_name FROM information_schema.columns WHERE table_name = 'movies';")
print([row[0] for row in cur.fetchall()])
