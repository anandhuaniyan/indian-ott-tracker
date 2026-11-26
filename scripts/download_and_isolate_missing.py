import psycopg2, os, urllib.request
import sys
sys.stdout.reconfigure(encoding='utf-8')

DB_URL = 'postgresql://ott_user:JCOMWIlEtbgOQwenO0NZryA2GTOhC73cwhSTuZWZNkGizspwRj1LL9WCReglyRlD@localhost:5433/ott_tracker'
conn = psycopg2.connect(DB_URL)
cur = conn.cursor()

cur.execute("""
    SELECT id, title, original_language, poster_path, backdrop_path, tmdb_id, overview
    FROM movies 
    WHERE id > 49975
    ORDER BY id;
""")
movies = cur.fetchall()

missing_posters = []
downloaded_count = 0
already_local = 0

os.makedirs("media/posters/tmdb", exist_ok=True)

for m in movies:
    mid, title, lang, p_path, b_path, tmdb_id, overview = m
    local_path = None
    if p_path and p_path.startswith("/media/"):
        local_path = p_path.lstrip("/")
    elif p_path and p_path.startswith("/"):
        local_path = f"media/posters/tmdb{p_path}"
    
    if local_path and os.path.exists(local_path):
        already_local += 1
        continue
        
    # If TMDB path exists (e.g. /abc.jpg)
    if p_path and p_path.startswith("/") and not p_path.startswith("/media/"):
        tmdb_url = f"https://image.tmdb.org/t/p/w500{p_path}"
        try:
            req = urllib.request.Request(tmdb_url, headers={'User-Agent': 'Mozilla/5.0'})
            with urllib.request.urlopen(req, timeout=8) as resp:
                data = resp.read()
                os.makedirs(os.path.dirname(local_path), exist_ok=True)
                with open(local_path, "wb") as f:
                    f.write(data)
                downloaded_count += 1
                continue
        except Exception:
            pass

    # Check backdrop if poster fails
    if b_path and b_path.startswith("/") and not b_path.startswith("/media/"):
        b_local = f"media/posters/tmdb{b_path}"
        if os.path.exists(b_local):
            already_local += 1
            continue
        tmdb_b_url = f"https://image.tmdb.org/t/p/original{b_path}"
        try:
            req = urllib.request.Request(tmdb_b_url, headers={'User-Agent': 'Mozilla/5.0'})
            with urllib.request.urlopen(req, timeout=8) as resp:
                data = resp.read()
                os.makedirs(os.path.dirname(b_local), exist_ok=True)
                with open(b_local, "wb") as f:
                    f.write(data)
                downloaded_count += 1
                continue
        except Exception:
            pass

    missing_posters.append((mid, title, lang, tmdb_id, p_path, overview))

print(f"Total movies checked: {len(movies)}")
print(f"Already local: {already_local}")
print(f"Downloaded from TMDB: {downloaded_count}")
print(f"TRULY MISSING posters needing Gemini generation: {len(missing_posters)}")

print("\nMovies needing Gemini Posters:")
for mp in missing_posters:
    print(f"  ID {mp[0]}: '{mp[1]}' ({mp[2]}) | TMDB {mp[3]} | Overview: {mp[5][:60] if mp[5] else 'No overview'}")
