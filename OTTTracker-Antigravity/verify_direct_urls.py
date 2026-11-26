#!/usr/bin/env python3
"""Try direct URLs on known news/OTT sites for movie info."""
import re
from urllib.request import Request, urlopen
from urllib.parse import quote

USER_AGENT = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'

def fetch_url(url, timeout=15):
    """Fetch URL content."""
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
    """Extract text from HTML."""
    html = re.sub(r'<script[^>]*>.*?</script>', '', html, flags=re.DOTALL | re.IGNORECASE)
    html = re.sub(r'<style[^>]*>.*?</style>', '', html, flags=re.DOTALL | re.IGNORECASE)
    text = re.sub(r'<[^>]+>', ' ', html)
    text = re.sub(r'\s+', ' ', text).strip()
    return text

movies = {
    'Agadha': {
        'expected_platform': 'ZEE5',
        'expected_date': '2026-09-25',
        'urls_to_try': [
            'https://www.filmibeat.com/tamil/news/agadha-movie-ott-release-date-web-streaming-platform-zee5-2839219.html',
            'https://www.filmibeat.com/tamil/movies/agadha/review/',
            'https://www.republicworld.com/entertainment/tamil-cinema/agadha-movie-release-date',
            'https://www.timesofindia.indiatimes.com/entertainment/tamil-cinema/agadha/articleshow/',
            'https://www.hindustantimes.com/entertainment/tamil/agadha-movie-release-date-ott-details/',
            'https://indianexpress.com/article/entertainment/tamil/agadha-release-date-ott',
            'https://www.bbc.com/news/entertainment-arts',
        ]
    },
    'Mango Pachcha': {
        'expected_platform': 'JioHotstar',
        'expected_date': '2026-09-25',
        'urls_to_try': [
            'https://www.filmibeat.com/tamil/news/mango-pachcha-movie-ott-release-date-2839220.html',
            'https://www.republicworld.com/entertainment/tamil-cinema/mango-pachcha-movie-release-date',
            'https://www.hindustantimes.com/entertainment/tamil/mango-pachcha-release-date-ott/',
        ]
    },
    'Modha Rathri': {
        'expected_platform': 'Netflix',
        'expected_date': '2026-09-18',
        'urls_to_try': [
            'https://www.filmibeat.com/tamil/news/modha-rathri-movie-netflix-release-date-2839221.html',
            'https://www.republicworld.com/entertainment/tamil-cinema/modha-rathri-movie-netflix',
            'https://www.hindustantimes.com/entertainment/tamil/modha-rathri-netflix-release-date/',
        ]
    },
    'Ram and Leela': {
        'expected_platform': 'Prime Video',
        'expected_date': '2026-09-18',
        'urls_to_try': [
            'https://www.filmibeat.com/tamil/news/ram-and-leela-movie-prime-video-release-date-2839222.html',
            'https://www.republicworld.com/entertainment/tamil-cinema/ram-and-leela-prime-video-release',
            'https://www.hindustantimes.com/entertainment/tamil/ram-and-leela-prime-video-release-date/',
            'https://www.filmibeat.com/tamil/movies/ram-and-leela/review/',
        ]
    }
}

# Also try searching specific OTT sites
ott_sites = {
    'Netflix': [
        'https://www.netflix.com/in/title/',
        'https://www.netflix.com/search?q=',
    ],
    'ZEE5': [
        'https://www.zee5.com/',
        'https://gadgets.ndtv.com/video/zee5',
    ],
    'JioHotstar': [
        'https://www.jiohotstar.com/',
        'https://www.hotstar.com/in',
    ],
    'Prime Video': [
        'https://www.primevideo.com/',
        'https://www.amazon.in/gp/video',
    ]
}

for movie_name, details in movies.items():
    print(f'\n{"="*60}')
    print(f'Movie: {movie_name}')
    print(f'Expected: {details["expected_platform"]} on {details["expected_date"]}')
    print(f'{"="*60}')
    
    found = False
    for url in details['urls_to_try']:
        html = fetch_url(url)
        if 'ERROR' in html:
            print(f'  Error fetching {url}: {html[:100]}')
            continue
        
        text = extract_text(html)
        if len(text) < 500:
            print(f'  Short content at {url} (len={len(text)})')
            continue
        
        # Check for expected platform and date
        plat_check = details['expected_platform'].lower().replace(' ', '').replace('+', '')
        text_lower_clean = text.lower().replace(' ', '').replace('+', '')
        
        platform_found = plat_check in text_lower_clean
        date_found = details['expected_date'] in text
        
        # Also check for alternate date formats
        if not date_found:
            # Check for September 25, 2026 or 25 Sep 2026 etc
            date_patterns = [
                rf'\b25\s*(?:Sep(?:tember)?|sep)\w*\s*2026\b',
                rf'\b18\s*(?:Sep(?:tember)?|sep)\w*\s*2026\b',
                rf'\b(?:Sep(?:tember)?|sep)\w*\s*25\s*(?:st)?,?\s*2026\b',
            ]
            for pat in date_patterns:
                if re.search(pat, text, re.IGNORECASE):
                    date_found = True
                    break
        
        print(f'\n  URL: {url}')
        print(f'  Content length: {len(text)} chars')
        
        if platform_found or date_found:
            status = 'CONFIRMED' if platform_found and date_found else 'PARTIAL'
            print(f'  Platform found: {platform_found}')
            print(f'  Date found: {date_found}')
            print(f'  Status: {status}')
            # Show relevant snippet
            idx = max(0, text.lower().find(details['expected_platform'].lower()) if platform_found else 0)
            if idx:
                print(f'  Context: ...{text[max(0,idx-100):idx+300]}...')
            found = True
    
    if not found:
        print(f'\n  NEEDS_REVIEW - No confirming source found')