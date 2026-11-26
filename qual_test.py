#!/usr/bin/env python
"""Run IMDb rating enrichment quality test and then production."""

import sys
sys.path.insert(0, '/app')

from app.database.connection import SessionLocal
from app.services.imdb_rating_enrichment import IMDbRatingEnrichmentService, IMDbDatasetIndex

db = SessionLocal()
dataset = IMDbDatasetIndex('/app/output/imdb/title.ratings.tsv.gz')
dataset.load()
service = IMDbRatingEnrichmentService(db, dataset)

print("=== QUALITY TEST ===\n")
quality = service.run_quality_test()
print(f"\nTEST_MOVIES: {quality['test_movies']}")
print(f"RATINGS_FOUND: {quality['imdb_ratings_found']}")
print(f"VOTES_FOUND: {quality['vote_counts_found']}")
print(f"NO_RESULT: {quality['no_result']}")
print(f"AMBIGUOUS: {quality['ambiguous']}")
print(f"FALSE_MATCHES: {quality['false_matches']}")
print(f"ERRORS: {len(quality.get('items', [])) - quality['imdb_ratings_found'] - quality['no_result'] - quality['ambiguous'] - quality['false_matches']}")
print(f"\nPASSED: {quality['passed']}")

print("\n=== DETAILED RESULTS ===")
for item in quality.get('items', []):
    print(f"Movie_ID: {item['movie_id']}, Title: {item['title']}, Year: {item['year']}, IMDb_ID: {item['imdb_id']}, OLD_RATING: {item['old_imdb_rating']}, NEW_RATING: {item['rating']}, VOTES: {item['votes']}, STATUS: {item['status']}")

db.close()