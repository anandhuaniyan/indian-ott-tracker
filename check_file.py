#!/usr/bin/env python
"""Check if IMDb dataset file exists in container."""

import os
print("Checking for IMDb dataset files:")
paths_to_check = [
    '/app/output/imdb/title.ratings.tsv.gz',
    '/app/data/imdb/title.ratings.tsv.gz',
    '/app/title.ratings.tsv.gz',
    'output/imdb/title.ratings.tsv.gz',
]

for path in paths_to_check:
    exists = os.path.exists(path)
    print(f"  {path}: {'EXISTS' if exists else 'NOT FOUND'}")

# Try to find the file
import subprocess
result = subprocess.run(['find', '/app', '-name', 'title.ratings.tsv.gz'], 
                       capture_output=True, text=True)
print(f"\nfind result: {result.stdout}")