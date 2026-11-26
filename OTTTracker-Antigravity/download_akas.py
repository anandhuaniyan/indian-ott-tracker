#!/usr/bin/env python
"""Download title.akas.tsv.gz and prepare for container copy."""

import requests
import os

AKA_URL = "https://datasets.imdbws.com/title.akas.tsv.gz"
DEST_PATH = r"C:\Users\YOUR_USER\Development\indian-ott-tracker\output\imdb\title.akas.tsv.gz"

print(f"Downloading {AKA_URL}...")
try:
    resp = requests.get(AKA_URL, timeout=300)
    with open(DEST_PATH, 'wb') as f:
        f.write(resp.content)
    size = os.path.getsize(DEST_PATH)
    print(f"Downloaded: {DEST_PATH} ({size} bytes)")
except Exception as e:
    print(f"Error: {e}")