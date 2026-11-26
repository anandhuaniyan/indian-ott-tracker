import os
import psycopg2, json
import sys
sys.stdout.reconfigure(encoding='utf-8')

DB_URL = 'postgresql://ott_user:JCOMWIlEtbgOQwenO0NZryA2GTOhC73cwhSTuZWZNkGizspwRj1LL9WCReglyRlD@localhost:5433/ott_tracker'
conn = psycopg2.connect(DB_URL)
cur = conn.cursor()

MISSING_IDS = [
    49986, 49988, 49990, 50011, 50032, 50051, 50052, 50061, 50065, 50066,
    50067, 50068, 50069, 50070, 50071, 50072, 50073, 50074, 50075, 50076,
    50077, 50078, 50079, 50080, 50081, 50082, 50083, 50100, 50116, 50118,
    50141, 50142, 50145, 50146, 50147, 50148, 50158, 50225, 50226, 50235,
    50236, 50237, 50238, 50248, 50260, 50264, 50265, 50266, 50267, 50268,
    50269
]

cur.execute("""
    SELECT 
        m.id, 
        m.title, 
        m.original_title, 
        m.original_language, 
        COALESCE(m.theatrical_release_date, m.release_date) as rel_date,
        m.overview,
        (SELECT string_agg(g.name, ', ') FROM movie_genres mg JOIN genres g ON mg.genre_id = g.id WHERE mg.movie_id = m.id) as genres,
        (SELECT string_agg(p.name, ', ') FROM movie_credits mc JOIN people p ON mc.person_id = p.id WHERE mc.movie_id = m.id AND mc.credit_type = 'cast' LIMIT 3) as cast_names,
        (SELECT p.name FROM movie_credits mc JOIN people p ON mc.person_id = p.id WHERE mc.movie_id = m.id AND mc.job = 'Director' LIMIT 1) as director
    FROM movies m
    WHERE m.id = ANY(%s)
    ORDER BY m.id;
""", (MISSING_IDS,))

rows = cur.fetchall()
details = []
for r in rows:
    details.append({
        "id": r[0],
        "title": r[1],
        "original_title": r[2],
        "language": r[3],
        "release_date": str(r[4]) if r[4] else None,
        "overview": r[5],
        "genres": r[6],
        "cast": r[7],
        "director": r[8]
    })

os.makedirs("social_automation/templated_creatives", exist_ok=True)
with open("social_automation/templated_creatives/missing_51_details.json", "w", encoding="utf-8") as f:
    json.dump(details, f, indent=2, ensure_ascii=False)

print(f"Exported details for {len(details)} movies to social_automation/templated_creatives/missing_51_details.json")

for d in details:
    if d['language'] in ('ml', 'te', 'ta', 'hi', 'kn'):
        print(f"  🇮🇳 Movie {d['id']}: {d['title']} ({d['language']}) | Dir: {d['director']} | Cast: {d['cast']} | Genres: {d['genres']}")
