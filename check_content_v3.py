#!/usr/bin/env python3
"""Try targeted news site article searches for movie OTT info."""
import re, sys
from urllib.request import Request, urlopen
from urllib.parse import quote

sys.stdout.reconfigure(encoding='utf-8')

USER_AGENT = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'

def fetch_url(url, timeout=15):
    try:
        req = Request(url, headers={
            'User-Agent': USER_AGENT,
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
            'Connection': 'keep-alive',
        })
        with urlopen(req, timeout=timeout) as resp:
            return resp.read().decode('utf-8', errors='replace')
    except Exception as e:
        return f'ERROR: {str(e)[:200]}'

def extract_text(html):
    html = re.sub(r'<script[^>]*>.*?</script>', '', html, flags=re.DOTALL | re.IGNORECASE)
    html = re.sub(r'<style[^>]*>.*?</style>', '', html, flags=re.DOTALL | re.IGNORECASE)
    text = re.sub(r'<[^>]+>', ' ', html)
    text = re.sub(r'\s+', ' ', text).strip()
    return text

# Try specific article search URLs on news sites
article_patterns = [
    # Filmibeat news section
    ('https://www.filmibeat.com/tamil/news/', ['agadha', 'mango-pachcha', 'modha-rathri', 'ram-and-leela']),
    # Try Bing with site: filters
    ('https://www.bing.com/search?q=', None),
]

# Try bing with site: search
sites = [
    'filmibeat.com',
    'republicworld.com',
    'ndtv.com',
    'timesofindia.indiatimes.com',
    'hindustantimes.com',
    'indianexpress.com',
    'bbc.com',
    'msn.com',
]

movies = {
    'Agadha': {'expected_platform': 'ZEE5', 'expected_date': '2026-09-25'},
    'Mango Pachcha': {'expected_platform': 'JioHotstar', 'expected_date': '2026-09-25'},
    'Modha Rathri': {'expected_platform': 'Netflix', 'expected_date': '2026-09-18'},
    'Ram and Leela': {'expected_platform': 'Prime Video', 'expected_date': '2026-09-18'}
}

# Try Bing with site: operator
for movie_name, details in movies.items():
    print(f'\n{"="*60}')
    print(f'Movie: {movie_name}')
    print(f'Expected: {details["expected_platform"]} on {details["expected_date"]}')
    
    found = False
    for site in sites:
        query = f'site:{site} {movie_name} ott release date september 2026'
        url = f'https://www.bing.com/search?q={quote(query)}'
        html = fetch_url(url)
        
        if 'ERROR' in html:
            continue
        
        # Look for result links
        result_urls = re.findall(r'href="(https?://[^"]+)"', html)
        result_urls = [u for u in result_urls if site in u and 'bing.com' not in u and 'microsoft.com' not in u][:3]
        
        for result_url in result_urls:
            print(f'\n  Checking: {result_url}')
            page_html = fetch_url(result_url)
            if 'ERROR' in page_html:
                print(f'    Error fetching page')
                continue
            
            text = extract_text(page_html)
            print(f'    Content length: {len(text)} chars')
            
            # Check for keywords
            text_lower = text.lower().replace(' ', '').replace('+', '')
            plat = details['expected_platform'].lower().replace(' ', '').replace('+', '')
            
            if plat in text_lower and ('2026' in text or 'sep' in text.lower()):
                print(f'    FOUND: Potential match for {details["expected_platform"]}')
                # Find context
                idx = text_lower.find(plat)
                context = text[max(0, idx-200):idx+400]
                print(f'    Context: ...{context}...')
                found = True
                print(f'    CONFIRMED: {result_url}')
        
        if found:
            break
    
    if not found:
        print(f'\n  NEEDS_REVIEW: Could not find confirming source')

# Also try looking at Filmibeat's "ALL Ott Dates" page
print(f'\n{"="*60}')
print('Checking Filmibeat ALL Ott Dates page...')
ott_dates_url = 'https://www.filmibeat.com/ott/dates/'
html = fetch_url(ott_dates_url)
if 'ERROR' not in html:
    text = extract_text(html)
    print(f'Content length: {len(text)} chars')
    
    # Look for our movies
    for movie_name in movies:
        if movie_name.lower() in text.lower():
            idx = text.lower().find(movie_name.lower())
            print(f'\n  Found "{movie_name}":')
            print(f'  Context: ...{text[max(0, idx-100):idx+300]}...')
        else:
            print(f'\n  "{movie_name}" NOT found in OTT dates page')
    
    # Print first 2000 chars to see structure
    print(f'\nFirst 2000 chars:')
    print(text[:2000])