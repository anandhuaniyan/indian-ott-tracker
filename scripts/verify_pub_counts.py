import psycopg2

conn = psycopg2.connect('postgresql://ott_user:JCOMWIlEtbgOQwenO0NZryA2GTOhC73cwhSTuZWZNkGizspwRj1LL9WCReglyRlD@localhost:5433/ott_tracker')
cur = conn.cursor()

cur.execute("SELECT count(*) FROM instagram_posts WHERE status = 'PUBLISHED';")
print('Total Instagram Posts Published to Date:', cur.fetchone()[0])

cur.execute("SELECT count(*) FROM pinterest_pins WHERE status = 'PUBLISHED';")
print('Total Pinterest Pins Published to Date:', cur.fetchone()[0])

ids = [
    51196, 51197, 51198, 51200, 51201, 51203, 51204, 51199, 51202, 51205,
    45641, 47685, 47305, 47773, 20210, 48415, 19616, 19944, 48905, 48438,
    31851, 31634, 31678, 31672, 31741, 31944,
    51012, 50642, 50641, 50640, 46958, 12328, 12386, 6166, 6167, 6440, 6455
]

cur.execute("""
    SELECT count(DISTINCT movie_id) FROM pinterest_pins 
    WHERE status = 'PUBLISHED' AND movie_id = ANY(%s);
""", (ids,))
pinned_count = cur.fetchone()[0]

cur.execute("""
    SELECT count(DISTINCT movie_id) FROM instagram_posts 
    WHERE status = 'PUBLISHED' AND movie_id = ANY(%s);
""", (ids,))
ig_count = cur.fetchone()[0]

print(f"Target Batch Published: Pinterest = {pinned_count}/{len(ids)}, Instagram = {ig_count}/{len(ids)}")

cur.close()
conn.close()
