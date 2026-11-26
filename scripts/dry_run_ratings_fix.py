import psycopg2
import gzip
import re
import unicodedata
from collections import defaultdict
import sys
sys.stdout.reconfigure(encoding='utf-8')

def norm(value):
    if not value:
        return ""
    value = unicodedata.normalize("NFKD", str(value)).casefold()
    value = "".join(char for char in value if not unicodedata.combining(char))
    return re.sub(r"[^\w]+", " ", value, flags=re.UNICODE).strip()

DB_URL = "postgresql://ott_user:JCOMWIlEtbgOQwenO0NZryA2GTOhC73cwhSTuZWZNkGizspwRj1LL9WCReglyRlD@localhost:5433/ott_tracker"
conn = psycopg2.connect(DB_URL)
cur = conn.cursor()

# 1. Load official dataset
print("Loading official IMDb ratings dataset...")
imdb_ratings = {}
with gzip.open("output/imdb/title.ratings.tsv.gz", "rt", encoding="utf-8") as f:
    next(f)
    for line in f:
        parts = line.strip().split("\t")
        if len(parts) == 3:
            imdb_ratings[parts[0]] = (float(parts[1]), int(parts[2]))
print(f"Loaded {len(imdb_ratings)} IMDb ratings.")

# 2. Get existing IMDb IDs from DB to prevent duplicate assignments
cur.execute("SELECT external_id FROM external_ids WHERE LOWER(provider) = 'imdb';")
existing_assigned_imdb_ids = set(r[0] for r in cur.fetchall() if r[0])
print(f"Existing assigned IMDb IDs in DB: {len(existing_assigned_imdb_ids)}")

# 3. Query past 6 months movies
cur.execute("""
    SELECT 
        m.id, 
        m.title, 
        m.original_title,
        m.original_language,
        COALESCE(m.theatrical_release_date, m.release_date) as rel_date,
        EXTRACT(YEAR FROM COALESCE(m.theatrical_release_date, m.release_date))::int as rel_year,
        m.runtime_minutes,
        ext.external_id as imdb_id,
        mr.id as rating_row_id,
        mr.rating as current_rating,
        mr.vote_count as current_votes,
        mr.status as current_status
    FROM movies m
    LEFT JOIN external_ids ext ON m.id = ext.movie_id AND LOWER(ext.provider) = 'imdb' AND ext.external_id ~ '^tt[0-9]{7,10}$'
    LEFT JOIN movie_ratings mr ON m.id = mr.movie_id AND LOWER(mr.source) = 'imdb'
    WHERE COALESCE(m.theatrical_release_date, m.release_date) >= CURRENT_DATE - INTERVAL '180 days'
       OR EXISTS (
           SELECT 1 FROM ott_availability oa 
           WHERE oa.movie_id = m.id 
             AND (oa.ott_release_date >= CURRENT_DATE - INTERVAL '180 days' OR oa.created_at >= NOW() - INTERVAL '180 days')
       )
    ORDER BY m.id;
""")
past_6m_movies = cur.fetchall()
print(f"Total past 6 months movies: {len(past_6m_movies)}")

# Separate into categories
has_id_wrong_rating = []
has_id_missing_rating = []
missing_id = []
already_accurate = []
has_id_no_dataset = []

for m in past_6m_movies:
    mid, title, orig_title, lang, rel_date, year, rt, imdb_id, r_id, curr_r, curr_v, curr_status = m
    if not imdb_id:
        missing_id.append(m)
        continue
    
    data = imdb_ratings.get(imdb_id)
    if not data:
        has_id_no_dataset.append(m)
        continue
        
    ds_r, ds_v = data
    if curr_r is None or curr_r <= 0 or curr_r > 10:
        has_id_missing_rating.append((mid, title, imdb_id, r_id, ds_r, ds_v, rel_date))
    elif abs(float(curr_r) - ds_r) > 0.05 or (curr_v != ds_v and abs((curr_v or 0) - ds_v) > 5):
        has_id_wrong_rating.append((mid, title, imdb_id, r_id, curr_r, ds_r, curr_v, ds_v, rel_date))
    else:
        already_accurate.append(mid)

print(f"\n--- Direct Dataset Analysis (Past 6 Months) ---")
print(f"Already Accurate: {len(already_accurate)}")
print(f"Missing Rating (with IMDb ID): {len(has_id_missing_rating)}")
print(f"Wrong / Outdated Rating: {len(has_id_wrong_rating)}")
print(f"Missing IMDb ID: {len(missing_id)}")
print(f"Has IMDb ID but not in bulk dataset: {len(has_id_no_dataset)}")

print("\nSample Wrong Ratings to Fix:")
for x in has_id_wrong_rating[:8]:
    print(f"  Movie {x[0]}: '{x[1]}' ({x[2]}) -> Was {x[4]} ({x[6]} votes) => New {x[5]} ({x[7]} votes)")

print("\nSample Missing Ratings to Fill:")
for x in has_id_missing_rating[:8]:
    print(f"  Movie {x[0]}: '{x[1]}' ({x[2]}) -> Rating: {x[4]} ({x[5]} votes)")
