#!/usr/bin/env python3
"""Search using DuckDuckGo for movie OTT info."""
import re
from urllib.request import Request, urlopen
from urllib.parse import quote

USER_AGENT = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'

def ddg_search(query):
    """Search DuckDuckGo HTML and return result URLs with snippets."""
    url = f'https://html.duckduckgo.com/html/?q={quote(query)}'
    req = Request(url, headers={'User-Agent': USER_AGENT})
    try:
        with urlopen(req, timeout=15) as resp:
            html = resp.read().decode('utf-8', errors='replace')
        # Extract result URLs
        urls = re.findall(r'href="(https?://[^"]+)"', html)
        # Filter out duckduckgo internal links
        urls = [u for u in urls if 'duckduckgo' not in u and 'duck.co' not in u]
        # Extract snippets
        snippets = re.findall(r'class="result__snippet"[^>]*>(.*?)</a>', html, re.DOTALL)
        clean_snippets = [re.sub(r'<[^>]+>', '', s).strip() for s in snippets]
        return list(zip(urls[:10], clean_snippets[:10]))
    except Exception as e:
        return [('ERROR', str(e)[:300])]

movies = {
    'Agadha': {'expected_platform': 'ZEE5', 'expected_date': '2026-09-25'},
    'Mango Pachcha': {'expected_platform': 'JioHotstar', 'expected_date': '2026-09-25'},
    'Modha Rathri': {'expected_platform': 'Netflix', 'expected_date': '2026-09-18'},
    'Ram and Leela': {'expected_platform': 'Prime Video', 'expected_date': '2026-09-18'}
}

for movie, details in movies.items():
    print(f'\n=== {movie} ===')
    print(f'Expected: {details["expected_platform"]} on {details["expected_date"]}')
    results = ddg_search(f'{movie} OTT release date September 2026')
    
    for url, snip in results:
        if 'ERROR' in url:
            print(f'  Error: {snip}')
            continue
        print(f'\n  URL: {url}')
        print(f'  Snippet: {snip[:300]}')
        
        # Check if this confirms our expected info
        plat_check = details['expected_platform'].lower().replace(' ', '').replace('+', '')
        if plat_check in snip.lower().replace(' ', '').replace('+', ''):
            print(f'  --> PLATFORM MATCH')
        if details['expected_date'] in snip:
            print(f'  --> DATE MATCH')

import time
time.sleep(1)