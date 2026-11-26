#!/usr/bin/env python3
"""Check content on pages that returned results."""
import re, sys, json
from urllib.request import Request, urlopen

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

urls = [
    'https://www.filmibeat.com/tamil/movies/agadha/review/',
    'https://www.filmibeat.com/tamil/movies/ram-and-leela/review/',
    'https://www.republicworld.com/entertainment/tamil-cinema/agadha-movie-release-date',
]

for url in urls:
    html = fetch_url(url)
    if 'ERROR' in html:
        print(f'\n{url}: ERROR {html[:100]}')
        continue
    text = extract_text(html)
    print(f'\n{"="*60}')
    print(f'URL: {url}')
    print(f'Content length: {len(text)} chars')
    
    # Look for keywords
    text_lower = text.lower()
    keywords = ['ott', 'streaming', 'zee5', 'jiohotstar', 'netflix', 'prime video', 'release date', '2026', 'sep']
    found_any = False
    for kw in keywords:
        if kw in text_lower:
            idx = text_lower.find(kw)
            start = max(0, idx - 100)
            end = min(len(text), idx + 200)
            context = text[start:end].replace('\n', ' ').strip()
            print(f'\n  Found "{kw}":')
            print(f'  ...{context}...')
            found_any = True
    if not found_any:
        print(f'  No relevant keywords found')
        print(f'  First 500 chars: {text[:500]}...')

# Now let's try fetching with specific search queries using Bing
print('\n\n' + '='*60)
print('Trying Bing search...')
print('='*60)

from urllib.parse import quote

search_queries = [
    '"Agadha" "ZEE5" "September" "2026"',
    '"Mango Pachcha" "JioHotstar"',
    '"Modha Rathri" "Netflix" "September"',
    '"Ram and Leela" "Prime Video" "September"',
]

for query in search_queries:
    url = f'https://www.bing.com/search?q={quote(query)}'
    html = fetch_url(url)
    if 'ERROR' in html:
        print(f'\nQuery: {query}')
        print(f'  Error: {html}')
        continue
    
    # Extract result URLs
    result_urls = re.findall(r'href="(https?://[^"]+)"', html)
    # Filter out bing/microsoft internal
    result_urls = [u for u in result_urls if 'bing.com' not in u and 'microsoft.com' not in u][:5]
    
    print(f'\nQuery: {query}')
    for u in result_urls:
        print(f'  Result URL: {u}')
    
    # Also try to extract from cite tags
    cites = re.findall(r'<cite[^>]*>(.*?)</cite>', html, re.DOTALL)
    if cites:
        print(f'  Cited URLs: {[re.sub(r"<[^>]+>", "", c).strip() for c in cites][:5]}')
    
    # Check for result snippets
    snippets = re.findall(r'class="b_lineclamp[^"]*"[^>]*>(.*?)</p>', html, re.DOTALL)
    for snip in snippets[:3]:
        clean = re.sub(r'<[^>]+>', '', snip).strip()
        if clean:
            print(f'  Snippet: {clean[:200]}')