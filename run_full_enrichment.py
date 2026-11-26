#!/usr/bin/env python
"""Run the full IMDb rating enrichment to fill missing ratings."""

import sys
sys.path.insert(0, '/app')

import json
from app.database.connection import SessionLocal
from app.services.imdb_rating_enrichment import IMDbRatingEnrichmentService, IMDbDatasetIndex

db = SessionLocal()
dataset = IMDbDatasetIndex('/app/output/imdb/title.ratings.tsv.gz')
dataset.load()
service = IMDbRatingEnrichmentService(db, dataset)

print("=== FULL IMDB RATING ENRICHMENT ===\n")
print("COVERAGE BEFORE:", json.dumps(service.coverage()))

# Get all groups for Queue A (movies with IMDb ID but missing rating)
groups = service.groups('A')
print(f"\nFound {len(groups)} groups to process.")

# Run full batch processing (each group has its own batches)
total_processed = 0
total_ratings_added = 0
total_votes_added = 0

for i, (year, language, count) in enumerate(groups):
    print(f"\nProcessing group {i+1}: year={year}, lang={language}, count={count}")
    
    # Calculate number of batches
    batch_size = 500
    batches = (count // batch_size) + (1 if count % batch_size else 0)
    
    for batch_num in range(batches):
        result = service.run_group_batch('A', year, language, batch_size)
        print(f"  Batch {batch_num+1}: processed={result['processed']}, ratings={result['imdb_ratings_added']}, votes={result['vote_counts_added']}")
        
        total_processed += result['processed']
        total_ratings_added += result['imdb_ratings_added']
        total_votes_added += result['vote_counts_added']

print("\n" + "="*60)
print("FINAL RESULTS:")
print("="*60)
print(f"TOTAL_PROCESSED: {total_processed}")
print(f"IMDB_RATINGS_ADDED: {total_ratings_added}")
print(f"VOTE_COUNTS_ADDED: {total_votes_added}")

print("\nCOVERAGE AFTER:", json.dumps(service.coverage()))

db.close()