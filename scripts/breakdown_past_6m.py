import psycopg2
import gzip
import sys
sys.stdout.reconfigure(encoding='utf-8')

DB_URL = "postgresql://ott_user:JCOMWIlEtbgOQwenO0NZryA2GTOhC73cwhSTuZWZNkGizspwRj1LL9WCReglyRlD@localhost:5433/ott_tracker"
conn = psycopg2.connect(DB_URL)
cur = conn.cursor()

# Load latest IMDb ratings dataset
print("Loading official IMDb ratings dataset...")
imdb_ratings = {}
with gzip.open("output/imdb/title.ratings.tsv.gz", "rt", encoding="utf-8") as f:
    next(f)
    for line in f:
        parts = line.strip().split("\t")
        if len(parts) == 3:
            imdb_ratings[parts[0]] = (float(parts[1]), int(parts[2]))
print(f"Loaded {len(imdb_ratings)} IMDb ratings.")

cur.execute("""
    SELECT 
        m.id, 
        m.title, 
        m.tmdb_id,
        COALESCE(m.theatrical_release_date, m.release_date) as rel_date,
        ext.external_id as imdb_id,
        mr.rating as current_rating,
        mr.vote_count as current_votes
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

can_update_immediately_wrong = []
can_fill_immediately_missing_with_id = []
missing_id_with_tmdb = []
missing_id_no_tmdb = []
has_id_not_in_dataset = []
already_accurate = []

for r in rows:
    mid, title, tmdb_id, rel_date, imdb_id, curr_r, curr_v = r
    if not imdb_id:
        if tmdb_id:
            missing_id_with_tmdb.append((mid, title, tmdb_id, rel_date))
        else:
            missing_id_no_tmdb.append((mid, title, rel_date))
        continue

    imdb_data = imdb_ratings.get(imdb_id)
    if not imdb_data:
        has_id_not_in_dataset.append((mid, title, imdb_id, rel_date))
        continue

    new_rating, new_votes = imdb_data
    if curr_r is None or curr_r <= 0 or curr_r > 10:
        can_fill_immediately_missing_with_id.append((mid, title, imdb_id, new_rating, new_votes, rel_date))
    elif abs(float(curr_r) - new_rating) > 0.05 or (curr_v is None and new_votes is not None):
        can_update_immediately_wrong.append((mid, title, imdb_id, curr_r, new_rating, curr_v, new_votes))
    else:
        already_accurate.append(mid)

print("\n" + "="*60)
print(f"BREAKDOWN OF PAST 6 MONTHS MOVIES ({len(rows)} TOTAL):")
print(f"1. Already accurate ratings: {len(already_accurate)}")
print(f"2. Has IMDb ID, WRONG / OUTDATED rating (Can update immediately from dataset): {len(can_update_immediately_wrong)}")
print(f"3. Has IMDb ID, MISSING rating in DB (Can fill immediately from dataset): {len(can_fill_immediately_missing_with_id)}")
print(f"4. Missing IMDb ID, but HAS tmdb_id (Can resolve IMDb ID via TMDB API/cache): {len(missing_id_with_tmdb)}")
print(f"5. Missing IMDb ID, NO tmdb_id: {len(missing_id_no_tmdb)}")
print(f"6. Has IMDb ID, but not rated in IMDb official dataset: {len(has_id_not_in_dataset)}")
print("="*60)
