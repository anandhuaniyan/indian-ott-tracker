import sys, os
sys.path.insert(0, ".")
import psycopg2, urllib.request
from app.services.tmdb.client import TMDbClient

DB_URL = 'postgresql://ott_user:JCOMWIlEtbgOQwenO0NZryA2GTOhC73cwhSTuZWZNkGizspwRj1LL9WCReglyRlD@localhost:5433/ott_tracker'
conn = psycopg2.connect(DB_URL)
cur = conn.cursor()

client = TMDbClient()

MISSING_48 = [
    49986, 49988, 49990, 50011, 50032, 50051, 50052, 50061, 50065, 50066,
    50067, 50068, 50069, 50070, 50071, 50072, 50073, 50074, 50075, 50076,
    50077, 50078, 50079, 50080, 50081, 50082, 50083, 50100, 50116, 50118,
    50141, 50142, 50145, 50146, 50147, 50148, 50158, 50225, 50235, 50236,
    50237, 50238, 50248, 50260, 50266, 50267, 50268, 50269
]

cur.execute("SELECT id, title, tmdb_id FROM movies WHERE id = ANY(%s);", (MISSING_48,))
movies = cur.fetchall()

found = 0
not_found = []

for mid, title, tmdb_id in movies:
    if not tmdb_id:
        not_found.append((mid, title, None))
        continue
    try:
        res = client.get(f"/movie/{tmdb_id}/images")
        posters = res.get("posters", [])
        backdrops = res.get("backdrops", [])
        
        target_path = None
        if posters:
            target_path = posters[0]["file_path"]
        elif backdrops:
            target_path = backdrops[0]["file_path"]
            
        if target_path:
            url = f"https://image.tmdb.org/t/p/w500{target_path}"
            dest = f"media/posters/tmdb/movie-{mid}.jpg"
            req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
            with urllib.request.urlopen(req, timeout=8) as r:
                data = r.read()
                with open(dest, "wb") as f:
                    f.write(data)
            # Update DB
            cur.execute("UPDATE movies SET poster_path = %s WHERE id = %s;", (f"/{dest}", mid))
            conn.commit()
            found += 1
            print(f"  ✅ Movie {mid} '{title}': downloaded {target_path} -> {dest}")
        else:
            not_found.append((mid, title, tmdb_id))
    except Exception as e:
        not_found.append((mid, title, tmdb_id))

print(f"\nFound on TMDB images endpoint: {found}/{len(movies)}")
print(f"Remaining not found on TMDB: {len(not_found)}")
for nf in not_found:
    print(f"  ❌ Movie {nf[0]}: '{nf[1]}' (TMDB: {nf[2]})")
