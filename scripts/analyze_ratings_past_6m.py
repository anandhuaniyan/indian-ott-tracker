import psycopg2

DB_URL = 'postgresql://ott_user:JCOMWIlEtbgOQwenO0NZryA2GTOhC73cwhSTuZWZNkGizspwRj1LL9WCReglyRlD@localhost:5433/ott_tracker'
conn = psycopg2.connect(DB_URL)
cur = conn.cursor()

# Let's list public tables
cur.execute("SELECT table_name FROM information_schema.tables WHERE table_schema = 'public' ORDER BY table_name;")
tables = [r[0] for r in cur.fetchall()]
print(f"Tables in DB: {tables}")

# Check movies table columns
cur.execute("SELECT column_name, data_type FROM information_schema.columns WHERE table_name = 'movies';")
cols = cur.fetchall()
print("Movies columns:")
for c in cols:
    print(f"  {c[0]} ({c[1]})")



