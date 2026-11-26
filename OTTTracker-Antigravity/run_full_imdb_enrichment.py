#!/usr/bin/env python
"""Run IMDb rating enrichment in production mode."""

import sys
sys.path.insert(0, '/app')

import json
from datetime import datetime, timezone
from app.database.connection import SessionLocal
from app.services.imdb_rating_enrichment import IMDbRatingEnrichmentService, IMDbDatasetIndex

db = SessionLocal()
dataset = IMDbDatasetIndex('/app/output/imdb/title.ratings.tsv.gz')
dataset.load()
service = IMDbRatingEnrichmentService(db, dataset)

print("COVERAGE BEFORE:", json.dumps(service.coverage()), flush=True)

# Get groups from Queue A (IMDb ID exists, rating missing)
groups = service.groups('A')
print(f"\nFound {len(groups)} groups to process", flush=True)
print(f"Group sizes: {[g[2] for g in groups[:10]]}...", flush=True)

total_processed = 0
total_ratings_added = 0
total_votes_added = 0
total_no_result = 0
total_errors = 0

batch_size = 100  # Smaller batches for safety

for i, (year, language, count) in enumerate(groups[:20]):  # Start with first 20 groups
    print(f"\n=== Processing group {i+1}: year={year}, lang={language}, count={count} ===", flush=True)
    
    # Process in smaller batches
    batches_to_process = (count // batch_size) + (1 if count % batch_size else 0)
    
    for batch_num in range(min(batches_to_process, 3)):  # Limit initial processing
        result = service.run_group_batch('A', year, language, batch_size)
        
        print(f"  Batch result: processed={result['processed']}, ratings_added={result['imdb_ratings_added']}, votes_added={result['vote_counts_added']}", flush=True)
        
        total_processed += result['processed']
        total_ratings_added += result['imdb_ratings_added']
        total_votes_added += result['vote_counts_added']
        total_no_result += result['no_result']
        total_errors += result['errors']

print("\n" + "="*60)
print("PARTIAL RUN COMPLETE:")
print(f"TOTAL_PROCESSED: {total_processed}")
print(f"IMDB_RATINGS_ADDED: {total_ratings_added}")
print(f"VOTE_COUNTS_ADDED: {total_votes_added}")
print(f"NO_RESULT: {total_no_result}")
print(f"ERRORS: {total_errors}")

db.close()
print("\n=== RUN COMPLETE ===")