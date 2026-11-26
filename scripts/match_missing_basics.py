import psycopg2
import gzip
import re
import unicodedata
from collections import defaultdict

def norm(value):
    if not value:
        return ""
    value = unicodedata.normalize("NFKD", str(value)).casefold()
    value = "".join(char for char in value if not unicodedata.combining(char))
    return re.sub(r"[^\w]+", " ", value, flags=re.UNICODE).strip()

DB_URL = "postgresql://ott_user:JCOMWIlEtbgOQwenO0NZryA2GTOhC73cwhSTuZWZNkGizspwRj1LL9WCReglyRlD@localhost:5433/ott_tracker"
conn = psycopg2.connect(DB_URL)
cur = conn.cursor()

# Get past 6 months movies missing IMDb ID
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
print(f"Total past 6m movies missing IMDb ID: {len(missing_movies)}")

# Index target titles
target_lookup = defaultdict(list)
for mid, title, orig_title, year, runtime in missing_movies:
    for t in {title, orig_title}:
        n = norm(t)
        if n and len(n) >= 3:
            target_lookup[n].append((mid, title, year, runtime))

print(f"Unique title keys to match: {len(target_lookup)}")

# Read title.ratings to know which ones have ratings
print("Reading title.ratings...")
rated_set = set()
with gzip.open("output/imdb/title.ratings.tsv.gz", "rt", encoding="utf-8") as f:
    next(f)
    for line in f:
        tconst = line.split("\t", 1)[0]
        rated_set.add(tconst)
print(f"Total rated tconsts: {len(rated_set)}")

# Stream title.basics.tsv.gz
matches = defaultdict(list)
print("Scanning title.basics.tsv.gz...")
with gzip.open("output/imdb/title.basics.tsv.gz", "rt", encoding="utf-8") as f:
    next(f) # header
    for line in f:
        parts = line.strip().split("\t")
        if len(parts) < 8:
            continue
        tconst, title_type, primary, original, _, start_year, _, runtime = parts[:8]
        if title_type not in ("movie", "tvMovie", "short"):
            continue
        
        # Check against target_lookup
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
            # Year check: allow +/- 1 year
            if m_year and imdb_year and abs(m_year - imdb_year) > 1:
                continue
            # Runtime check if available
            if m_rt and imdb_rt and abs(m_rt - imdb_rt) > 20:
                continue
            matches[mid].append((tconst, primary, imdb_year, tconst in rated_set))

print(f"\nMovies matched in title.basics: {len(matches)}")
single_matches = {mid: cands[0] for mid, cands in matches.items() if len(cands) == 1}
single_matches_rated = {mid: cand for mid, cand in single_matches.items() if cand[3]}
print(f"Unique high-confidence (single match): {len(single_matches)}")
print(f"High-confidence match WITH IMDb rating in dataset: {len(single_matches_rated)}")

for mid, (tconst, prim, yr, is_rated) in list(single_matches_rated.items())[:10]:
    print(f"  Movie {mid} -> {prim} ({yr}) [{tconst}] Rated: {is_rated}")
