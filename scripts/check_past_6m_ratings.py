import psycopg2
import gzip
import re

DB_URL = "postgresql://ott_user:JCOMWIlEtbgOQwenO0NZryA2GTOhC73cwhSTuZWZNkGizspwRj1LL9WCReglyRlD@localhost:5433/ott_tracker"
conn = psycopg2.connect(DB_URL)
cur = conn.cursor()

# Load latest IMDb ratings dataset into memory
print("Loading official IMDb ratings dataset...")
imdb_ratings = {}
with gzip.open("output/imdb/title.ratings.tsv.gz", "rt", encoding="utf-8") as f:
    next(f) # header
    for line in f:
        parts = line.strip().split("\t")
        if len(parts) == 3:
            imdb_ratings[parts[0]] = (float(parts[1]), int(parts[2]))
print(f"Loaded {len(imdb_ratings)} IMDb ratings.")

# Query movies with release date >= 6 months ago (from 2026-04-20)
# Also check if they have theatrical_release_date or release_date or ott_availability
cur.execute("""
    SELECT 
        m.id, 
        m.title, 
        m.original_language,
        COALESCE(m.theatrical_release_date, m.release_date) as rel_date,
        m.created_at,
        ext.external_id as imdb_id,
        mr.rating as current_rating,
        mr.vote_count as current_votes,
        mr.source as rating_source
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
rows = cur.fetchall()
print(f"\nTotal movies matching 'past 6 months' criteria: {len(rows)}")

missing_imdb_id = 0
missing_rating = 0
wrong_rating = 0
correct_rating = 0
not_in_imdb_dataset = 0

sample_wrong = []
sample_missing = []

for r in rows:
    mid, title, lang, rel_date, created_at, imdb_id, curr_r, curr_v, r_src = r
    if not imdb_id:
        missing_imdb_id += 1
        missing_rating += 1
        sample_missing.append((mid, title, "NO_IMDB_ID", rel_date))
        continue
    
    imdb_data = imdb_ratings.get(imdb_id)
    if not imdb_data:
        not_in_imdb_dataset += 1
        if curr_r is None:
            missing_rating += 1
        continue
    
    dataset_rating, dataset_votes = imdb_data
    if curr_r is None:
        missing_rating += 1
        sample_missing.append((mid, title, f"HAS_ID_{imdb_id}_DATASET_{dataset_rating}", rel_date))
    elif abs(float(curr_r) - dataset_rating) > 0.05:
        wrong_rating += 1
        if len(sample_wrong) < 10:
            sample_wrong.append((mid, title, imdb_id, curr_r, dataset_rating, curr_v, dataset_votes))
    else:
        correct_rating += 1

print(f"Summary for past 6 months releases/OTT:")
print(f"  - Missing IMDb ID: {missing_imdb_id}")
print(f"  - Missing IMDb rating in DB: {missing_rating}")
print(f"  - Wrong / outdated IMDb rating in DB: {wrong_rating}")
print(f"  - Correct / matching rating: {correct_rating}")
print(f"  - Movie has IMDb ID but not yet rated in IMDb dataset: {not_in_imdb_dataset}")

print("\nSample Wrong Ratings (DB vs Official IMDb):")
for sw in sample_wrong:
    print(f"  Movie {sw[0]} '{sw[1]}' ({sw[2]}): DB has {sw[3]} ({sw[5]} votes), Official IMDb has {sw[4]} ({sw[6]} votes)")

print("\nSample Missing Ratings:")
for sm in sample_missing[:10]:
    print(f"  Movie {sm[0]} '{sm[1]}' ({sm[3]}): {sm[2]}")
