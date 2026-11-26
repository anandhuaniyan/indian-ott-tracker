import psycopg2
from psycopg2.extras import execute_values
import gzip
import re
import unicodedata
from collections import defaultdict
from datetime import datetime, timezone, timedelta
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

now = datetime.now(timezone.utc)
next_check = now + timedelta(days=90)

print("="*70)
print("IMDb RATINGS AUDIT & ENRICHMENT (PAST 6 MONTHS & ACTIVE CATALOG)")
print("="*70)

# Step 1: Load latest official IMDb ratings dataset
print("\n[Step 1] Loading official IMDb ratings dataset (title.ratings.tsv.gz)...")
imdb_ratings = {}
with gzip.open("output/imdb/title.ratings.tsv.gz", "rt", encoding="utf-8") as f:
    next(f)
    for line in f:
        parts = line.strip().split("\t")
        if len(parts) == 3:
            imdb_ratings[parts[0]] = (float(parts[1]), int(parts[2]))
print(f"Loaded {len(imdb_ratings)} official IMDb ratings.")

# Step 2: High-confidence identity matching for past 6m movies missing IMDb ID
print("\n[Step 2] Finding missing IMDb IDs via title.basics.tsv.gz for past 6m movies...")
cur.execute("""
    SELECT m.id, m.title, m.original_title, 
           EXTRACT(YEAR FROM COALESCE(m.theatrical_release_date, m.release_date))::int as rel_year,
           m.runtime_minutes
    FROM movies m
    LEFT JOIN external_ids ext ON m.id = ext.movie_id AND LOWER(ext.provider) = 'imdb' AND ext.external_id ~ '^tt[0-9]{7,10}$'
    WHERE ext.id IS NULL
      AND (
        COALESCE(m.theatrical_release_date, m.release_date) >= CURRENT_DATE - INTERVAL '180 days'
        OR EXISTS (
            SELECT 1 FROM ott_availability oa 
            WHERE oa.movie_id = m.id 
              AND (oa.ott_release_date >= CURRENT_DATE - INTERVAL '180 days' OR oa.created_at >= NOW() - INTERVAL '180 days')
        )
      );
""")
missing_movies = cur.fetchall()
print(f"Target movies missing IMDb ID: {len(missing_movies)}")

cur.execute("SELECT external_id FROM external_ids WHERE LOWER(provider) = 'imdb';")
assigned_imdb_ids = set(r[0] for r in cur.fetchall() if r[0])

target_lookup = defaultdict(list)
for mid, title, orig_title, year, runtime in missing_movies:
    for t in {title, orig_title}:
        n = norm(t)
        if n and len(n) >= 3:
            target_lookup[n].append((mid, title, year, runtime))

matches = defaultdict(list)
with gzip.open("output/imdb/title.basics.tsv.gz", "rt", encoding="utf-8") as f:
    next(f)
    for line in f:
        parts = line.strip().split("\t")
        if len(parts) < 8:
            continue
        tconst, title_type, primary, original, _, start_year, _, runtime = parts[:8]
        if title_type not in ("movie", "tvMovie", "short"):
            continue
        
        found_targets = []
        for cand in {norm(primary), norm(original)}:
            if cand in target_lookup:
                found_targets.extend(target_lookup[cand])
        
        if not found_targets:
            continue
            
        try:
            imdb_year = int(start_year)
        except ValueError:
            imdb_year = None
            
        try:
            imdb_rt = int(runtime)
        except ValueError:
            imdb_rt = None
            
        for mid, title, m_year, m_rt in found_targets:
            if m_year and imdb_year and abs(m_year - imdb_year) > 1:
                continue
            if m_rt and imdb_rt and abs(m_rt - imdb_rt) > 20:
                continue
            matches[mid].append((tconst, primary, imdb_year))

# Filter to unique 1-to-1 matches where tconst is not already assigned
new_external_ids = []
seen_assigned = set(assigned_imdb_ids)
for mid, cands in matches.items():
    if len(cands) == 1:
        tconst, prim, yr = cands[0]
        if tconst not in seen_assigned:
            seen_assigned.add(tconst)
            new_external_ids.append((mid, "imdb", tconst, f"https://www.imdb.com/title/{tconst}/", now, now))

print(f"Found {len(new_external_ids)} verified unique IMDb ID matches to insert into external_ids.")
if new_external_ids:
    execute_values(
        cur,
        """
        INSERT INTO external_ids (movie_id, provider, external_id, source_url, created_at, updated_at)
        VALUES %s
        ON CONFLICT (movie_id, provider) DO UPDATE SET 
            external_id = EXCLUDED.external_id,
            source_url = EXCLUDED.source_url,
            updated_at = EXCLUDED.updated_at;
        """,
        new_external_ids
    )
    conn.commit()
    print(f"-> Successfully inserted {len(new_external_ids)} new IMDb IDs into external_ids.")

# Step 3: Fetch all movies with IMDb IDs to audit and sync ratings
print("\n[Step 3] Auditing IMDb ratings across the catalog...")
cur.execute("""
    SELECT 
        m.id, 
        m.title,
        COALESCE(m.theatrical_release_date, m.release_date) as rel_date,
        ext.external_id as imdb_id,
        mr.id as rating_row_id,
        mr.rating as current_rating,
        mr.vote_count as current_votes
    FROM movies m
    JOIN external_ids ext ON m.id = ext.movie_id AND LOWER(ext.provider) = 'imdb' AND ext.external_id ~ '^tt[0-9]{7,10}$'
    LEFT JOIN movie_ratings mr ON m.id = mr.movie_id AND LOWER(mr.source) = 'imdb';
""")
all_movies_with_id = cur.fetchall()
print(f"Total movies with valid IMDb ID: {len(all_movies_with_id)}")

records_to_upsert = []
new_fill_count = 0
corrected_count = 0
vote_refresh_count = 0

sample_filled = []
sample_corrected = []

for mid, title, rel_date, imdb_id, r_row_id, curr_r, curr_v in all_movies_with_id:
    imdb_data = imdb_ratings.get(imdb_id)
    if not imdb_data:
        continue
    
    ds_r, ds_v = imdb_data
    needs_update = False
    
    if curr_r is None or curr_r <= 0 or curr_r > 10:
        needs_update = True
        new_fill_count += 1
        if len(sample_filled) < 5:
            sample_filled.append((mid, title, imdb_id, ds_r, ds_v))
    elif abs(float(curr_r) - ds_r) > 0.05:
        needs_update = True
        corrected_count += 1
        if len(sample_corrected) < 5:
            sample_corrected.append((mid, title, imdb_id, curr_r, ds_r, curr_v, ds_v))
    elif curr_v != ds_v:
        needs_update = True
        vote_refresh_count += 1
        
    if needs_update:
        records_to_upsert.append((
            mid,
            "IMDb",
            ds_r,
            ds_v,
            "AVAILABLE",
            1,
            now,
            now,
            next_check,
            now,
            now
        ))

print(f"\nAudit Results:")
print(f"  - Missing ratings to FILL: {new_fill_count}")
print(f"  - Wrong / outdated ratings to CORRECT: {corrected_count}")
print(f"  - Vote counts to refresh: {vote_refresh_count}")
print(f"  - Total records to upsert: {len(records_to_upsert)}")

print("\nSample Filled Missing Ratings:")
for sf in sample_filled:
    print(f"  Movie {sf[0]}: '{sf[1]}' ({sf[2]}) -> Rating: {sf[3]} ({sf[4]} votes)")

print("\nSample Corrected Wrong Ratings:")
for sc in sample_corrected:
    print(f"  Movie {sc[0]}: '{sc[1]}' ({sc[2]}) -> Changed from {sc[3]} ({sc[5]} votes) to {sc[4]} ({sc[6]} votes)")

# Step 4: Batch upsert into movie_ratings
print(f"\n[Step 4] Executing batch upsert of {len(records_to_upsert)} ratings...")
batch_size = 2000
for i in range(0, len(records_to_upsert), batch_size):
    batch = records_to_upsert[i:i+batch_size]
    execute_values(
        cur,
        """
        INSERT INTO movie_ratings (
            movie_id, source, rating, vote_count, status, 
            attempt_count, last_attempt_at, last_updated_at, next_check_at, created_at, updated_at
        ) VALUES %s
        ON CONFLICT (movie_id, source) DO UPDATE SET
            rating = EXCLUDED.rating,
            vote_count = EXCLUDED.vote_count,
            status = EXCLUDED.status,
            attempt_count = movie_ratings.attempt_count + 1,
            last_attempt_at = EXCLUDED.last_attempt_at,
            last_updated_at = EXCLUDED.last_updated_at,
            next_check_at = EXCLUDED.next_check_at,
            last_error = NULL,
            updated_at = EXCLUDED.updated_at;
        """,
        batch
    )
    print(f"  Processed {min(i + batch_size, len(records_to_upsert))} / {len(records_to_upsert)}...")

conn.commit()
print("-> Batch upsert complete and committed successfully.")

# Step 5: Verification
print("\n[Step 5] Verifying database ratings status...")
cur.execute("""
    SELECT 
        count(m.id) as total_movies,
        count(ext.external_id) as with_imdb_id,
        count(mr.rating) FILTER (WHERE mr.rating IS NOT NULL AND mr.rating > 0 AND mr.rating <= 10) as with_valid_rating,
        count(m.id) FILTER (WHERE mr.rating IS NULL OR mr.rating <= 0 OR mr.rating > 10) as missing_rating
    FROM movies m
    LEFT JOIN external_ids ext ON m.id = ext.movie_id AND LOWER(ext.provider) = 'imdb' AND ext.external_id ~ '^tt[0-9]{7,10}$'
    LEFT JOIN movie_ratings mr ON m.id = mr.movie_id AND LOWER(mr.source) = 'imdb';
""")
overall = cur.fetchone()

cur.execute("""
    SELECT 
        count(m.id) as total_movies,
        count(ext.external_id) as with_imdb_id,
        count(mr.rating) FILTER (WHERE mr.rating IS NOT NULL AND mr.rating > 0 AND mr.rating <= 10) as with_valid_rating,
        count(m.id) FILTER (WHERE mr.rating IS NULL OR mr.rating <= 0 OR mr.rating > 10) as missing_rating
    FROM movies m
    LEFT JOIN external_ids ext ON m.id = ext.movie_id AND LOWER(ext.provider) = 'imdb' AND ext.external_id ~ '^tt[0-9]{7,10}$'
    LEFT JOIN movie_ratings mr ON m.id = mr.movie_id AND LOWER(mr.source) = 'imdb'
    WHERE COALESCE(m.theatrical_release_date, m.release_date) >= CURRENT_DATE - INTERVAL '180 days'
       OR EXISTS (
           SELECT 1 FROM ott_availability oa 
           WHERE oa.movie_id = m.id 
             AND (oa.ott_release_date >= CURRENT_DATE - INTERVAL '180 days' OR oa.created_at >= NOW() - INTERVAL '180 days')
       );
""")
past_6m = cur.fetchone()

print("\n" + "="*70)
print("FINAL RATINGS STATUS REPORT")
print("="*70)
print(f"OVERALL CATALOG:")
print(f"  - Total Movies: {overall[0]}")
print(f"  - With Valid IMDb ID: {overall[1]}")
print(f"  - With Active IMDb Rating: {overall[2]}")
print(f"  - Missing IMDb Rating: {overall[3]}")
print(f"\nPAST 6 MONTHS MOVIES:")
print(f"  - Total Movies: {past_6m[0]}")
print(f"  - With Valid IMDb ID: {past_6m[1]}")
print(f"  - With Active IMDb Rating: {past_6m[2]}")
print(f"  - Missing IMDb Rating: {past_6m[3]}")
print("="*70)

cur.close()
conn.close()
