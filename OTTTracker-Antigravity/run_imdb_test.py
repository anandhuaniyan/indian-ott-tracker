#!/usr/bin/env python
"""Test script to run IMDb rating enrichment."""

import sys
sys.path.insert(0, '/app')

from app.database.connection import SessionLocal
from app.services.imdb_rating_enrichment import IMDbRatingEnrichmentService, IMDbDatasetIndex

db = SessionLocal()
dataset = IMDbDatasetIndex('/app/output/imdb/title.ratings.tsv.gz')
dataset.load()
service = IMDbRatingEnrichmentService(db, dataset)

coverage = service.coverage()
print("COVERAGE:", coverage)

db.close()