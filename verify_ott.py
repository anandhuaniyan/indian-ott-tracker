#!/usr/bin/env python3
"""
Verification - using more targeted search and MSN article fetch.
"""
import subprocess
import re
import sys
import io
import json
import base64
from urllib.parse import quote, quote_plus, unquote

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

CURL_EXE = r"C:\WINDOWS\system32\curl.exe"
USER_AGENT = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36 Edg/120.0.0.0"

movies = [
    {"name": "Agadha", "slug": "agadha", "expected_platform": "ZEE5", "expected_date": "2026-09-25"},
    {"name": "Mango Pachcha", "slug": "mango-pachcha", "expected_platform": "JioHotstar", "expected_date": "2026-09-25"},
    {"name": "Modha Rathri", "slug": "modha-rathri", "expected_platform": "Netflix", "expected_date": "2026-09-18"},
]

platform_aliases = {
    "ZEE5": ["zee5", "zeestar"],
    "JioHotstar": ["jiohotstar", "hotstar"],
    "Netflix": ["netflix"],
    "Amazon Prime": ["amazon prime", "prime video", "primevideo"],
    "SonyLIV": ["sonyliv", "sony live"],
    "MX Player": ["mx player", "mxplayer"],
}

def curl_get(url, timeout=30, follow=True):
    args = [CURL_EXE, "-s", "-A", USER_AGENT, "-w", "\nHTTP_CODE:%{http_code}\nSIZE:%{size_download}", "--max-time", str(timeout)]
    if follow:
        args.append("-L")
    args.append(url)
    try:
        result = subprocess.run(args, capture_output=True, timeout=timeout + 10)
        if result.returncode == 0:
            text = result.stdout.decode('utf-8', errors='replace')
            http_match = re.search(r'HTTP_CODE:(\d+)', text)
            size_match = re.search(r'SIZE:(\d+)', text)
            http_code = http_match.group(1) if http_match else "000"
            size = size_match.group(1) if size_match else "0"
            body = re.sub(r'\nHTTP_CODE:\d+\nSIZE:\d+\s*$', '', text)
            return body, int(http_code), int(size)
    except Exception as e:
        print(f"  curl error: {e}")
    return "", 0, 0

def clean_text(html, max_len=20000):
    if not html:
        return ""
    text = re.sub(r'<script[^>]*>.*?</script>', ' ', html, flags=re.DOTALL|re.IGNORECASE)
    text = re.sub(r'<style[^>]*>.*?</style>', ' ', text, flags=re.DOTALL|re.IGNORECASE)
    text = re.sub(r'<[^>]+>', ' ', text)
    for entity, char in [('&amp;', '&'), ('&lt;', '<'), ('&gt;', '>'), ('&quot;', '"'), ('&#39;', "'"), ('&nbsp;', ' '), ('&rsquo;', "'"), ('&lsquo;', "'"), ('&ldquo;', '"'), ('&rdquo;', '"'), ('&mdash;', '-')]:
        text = text.replace(entity, char)
    text = re.sub(r'\s+', ' ', text).strip()
    return text[:max_len]

def find_platform(text):
    text_lower = text.lower()
    for platform, aliases in platform_aliases.items():
        for alias in aliases:
            if alias in text_lower:
                return platform
    return None

date_patterns = [
    r'\b\d{4}-\d{2}-\d{2}\b',
    r'\b(?:Jan(?:uary)?|Feb(?:ruary)?|Mar(?:ch)?|Apr(?:il)?|May|Jun(?:e)?|Jul(?:y)?|Aug(?:ust)?|Sep(?:tember)?|Oct(?:ober)?|Nov(?:ember)?|Dec(?:ember)?)\s+\d{1,2},?\s+\d{4}\b',
]

def find_dates(text):
    dates = []
    for pattern in date_patterns:
        dates.extend(re.findall(pattern, text, re.IGNORECASE))
    return dates

def extract_bing_urls(html):
    """Extract actual destination URLs from Bing search results."""
    urls = set()
    
    # Bing redirect format: the actual URL is base64 encoded in u=a1<base64>
    # Pattern: &u=a1aHR0cHM6Ly9... (base64url encoded)
    a1_matches = re.findall(r'u=a1([A-Za-z0-9+/=]+)&', html)
    for encoded in a1_matches:
        # These are URL-safe base64 without padding  
        # Add padding and try to decode
        for padding in ['', '=', '==', '===']:
            try:
                decoded = base64.b64decode(encoded + padding, validate=True).decode('utf-8', errors='replace')
                if decoded.startswith('https://') or decoded.startswith('http://'):
                    urls.add(decoded)
                    break
            except:
                pass
    
    # Also check the href attribute directly in the search result links
    # Bing wraps result links in <h2><a href="...">
    h2_links = re.findall(r'<h2[^>]*>.*?<a[^>]*href="([^"]+)"', html, re.DOTALL)
    for link in h2_links:
        # Decode Bing redirect if needed
        if 'bing.com/ck/a' in link:
            # Extract u= parameter
            u_match = re.search(r'[?&]u=a1([A-Za-z0-9+/=]+)', link)
            if u_match:
                for padding in ['', '=', '==', '===']:
                    try:
                        decoded = base64.b64decode(u_match.group(1) + padding, validate=True).decode('utf-8', errors='replace')
                        if decoded.startswith('https://') or decoded.startswith('http://'):
                            urls.add(decoded)
                            break
                    except:
                        pass
        elif link.startswith('http') and 'bing.com' not in link:
            urls.add(link)
    
    return list(urls)

def check_url(url, movie):
    """Check if a URL contains relevant OTT data for the movie."""
    body, http_code, size = curl_get(url, timeout=20)
    if http_code != 200 or size < 500:
        return None
    
    text = clean_text(body, 15000)
    platform = find_platform(text)
    dates = find_dates(text)
    
    movie_mentioned = movie["name"].lower() in text.lower() or movie["slug"] in text.lower()
    
    if not platform and not dates:
        return None
    
    return {
        "url": url,
        "platform": platform,
        "dates": dates,
        "movie_mentioned": movie_mentioned,
        "is_expected_platform": platform == movie["expected_platform"] if platform else False,
        "is_expected_date": movie["expected_date"] in dates,
        "snippet": text[:300],
    }

def verify_movie(movie):
    name = movie["name"]
    slug = movie["slug"]
    expected_platform = movie["expected_platform"]
    expected_date = movie["expected_date"]
    
    print(f"\n{'='*60}")
    print(f"Verifying: {name} -> Expecting: {expected_platform} on {expected_date}")
    print(f"{'='*60}")
    
    findings = []
    
    # MSN article URLs - try many GUID patterns
    print("\n[1] MSN direct URLs...")
    msn_guids = [
        "5627a7a9-a9d6-4d9f-8b3a-123456789012",
        "8d6e3c1a-2f5b-4e8c-9a7d-987654321abc",
        "c3b4e5f6-7890-1234-abcd-ef5678901234",
        "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
        "1a2b3c4d-5e6f-7890-abcd-ef1234567890",
        "abcdef12-3456-7890-abcd-ef1234567890",
        "9a87b6c5-d4e3-21f0-a9b8-c7d6e5f4a3b2",
        "0f1e2d3c-4b5a-6789-0123-456789abcdef",
    ]
    
    msn_titles = [
        "{slug}-movie-ott-release-date-where-to-watch-online",
        "{slug}-movie-release-date-ott-platform-where-to-watch",
        "{slug}-where-to-watch-online-ott-release-date",
        "{slug}-movie-streaming-platform-release-date-where-to-watch",
        "{slug}-movie-ott-release-date-where-to-stream-online",
    ]
    
    for guid in msn_guids:
        for title_tpl in msn_titles:
            title = title_tpl.format(slug=slug)
            url = f"https://www.msn.com/en-in/entertainment/news/{title}/sp-articleId-{guid}"
            body, code, size = curl_get(url, timeout=15)
            if code == 200 and size > 1000:
                text = clean_text(body, 15000)
                platform = find_platform(text)
                dates = find_dates(text)
                movie_mentioned = name.lower() in text.lower()
                if platform or dates or movie_mentioned:
                    print(f"  MSN 200 OK: {url[:80]}")
                    print(f"    platform={platform}, dates={dates}, movie_mentioned={movie_mentioned}")
                    if platform or dates:
                        findings.append({"url": url, "platform": platform, "dates": dates, "movie_mentioned": movie_mentioned, "snippet": text[:300]})
    
    # Bing search - extract URLs and check them
    print("\n[2] Bing search...")
    bing_queries = [
        f'"{name}" movie "{expected_platform}" release',
        f'"{name}" "{expected_date}"',
        f'"{name}" movie ott release date "{expected_platform}"',
        f'"{name}" streaming "{expected_platform}"',
    ]
    
    for query in bing_queries:
        bing_url = f"https://www.bing.com/search?q={quote_plus(query)}"
        print(f"  Query: {query}")
        body, code, size = curl_get(bing_url, timeout=15)
        
        if code != 200:
            print(f"    Bing returned {code}")
            continue
        
        with open(f'bing_{slug}_debug.html', 'w', encoding='utf-8') as f:
            f.write(body)
        
        article_urls = extract_bing_urls(body)
        print(f"    Extracted {len(article_urls)} article URLs")
        
        for article_url in article_urls[:10]:
            print(f"    Checking: {article_url[:120]}")
            result = check_url(article_url, movie)
            if result:
                findings.append(result)
                print(f"      -> platform={result['platform']}, dates={result['dates']}, movie_mentioned={result['movie_mentioned']}")
    
    return findings

def main():
    all_results = []
    
    for movie in movies:
        findings = verify_movie(movie)
        
        platforms = [f["platform"] for f in findings if f["platform"]]
        dates = []
        for f in findings:
            dates.extend(f.get("dates", []))
        
        platform_match = movie["expected_platform"] in platforms
        date_match = movie["expected_date"] in dates
        
        result = {
            "movie": movie["name"],
            "expected_platform": movie["expected_platform"],
            "expected_date": movie["expected_date"],
            "confirmed_platform": platforms[0] if platforms else None,
            "confirmed_date": dates[0] if dates else None,
            "all_platforms_found": list(set(platforms)),
            "all_dates_found": dates,
            "platform_matches": platform_match,
            "date_matches": date_match,
            "sources_with_data": len(findings),
            "status": "CONFIRMED" if (platform_match and date_match) else "NEEDS_REVIEW"
        }
        
        if findings:
            result["best_url"] = findings[0]["url"]
            result["snippet"] = findings[0]["snippet"]
        
        all_results.append(result)
    
    print(f"\n{'='*60}")
    print("FINAL VERIFICATION SUMMARY")
    print(f"{'='*60}")
    
    for r in all_results:
        print(f"\n--- {r['movie']} ---")
        print(f"  Status: {r['status']}")
        print(f"  Expected: {r['expected_platform']} on {r['expected_date']}")
        print(f"  Confirmed Platform: {r['confirmed_platform'] or 'NOT FOUND'}")
        print(f"  Confirmed Date: {r['confirmed_date'] or 'NOT FOUND'}")
        print(f"  All platforms: {r['all_platforms_found'] or 'None'}")
        print(f"  All dates: {r['all_dates_found'] or 'None'}")
        if r.get("best_url"):
            print(f"  Best URL: {r['best_url']}")
        if r.get("snippet"):
            print(f"  Snippet: {r['snippet'][:200]}")
    
    print(f"\n{'='*60}")
    print("JSON OUTPUT:")
    print(f"{'='*60}")
    print(json.dumps(all_results, indent=2, ensure_ascii=False))
    
    with open('verification_results.json', 'w', encoding='utf-8') as f:
        json.dump(all_results, f, indent=2, ensure_ascii=False)
    print("\nResults saved to verification_results.json")

if __name__ == "__main__":
    main()
