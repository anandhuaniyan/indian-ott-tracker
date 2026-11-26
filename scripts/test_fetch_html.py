import urllib.request
import re

url = "https://otttracker.in/movies/12395"
req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
try:
    with urllib.request.urlopen(req, timeout=10) as resp:
        html = resp.read().decode("utf-8")
        print("Status 200, length:", len(html))
        # Look for JSON-LD or meta tags
        for m in re.finditer(r'<meta\s+property=[\'"]og:([^\'"]+)[\'"]\s+content=[\'"]([^\'"]*)[\'"]', html):
            print(f"og:{m.group(1)} = {m.group(2)}")
        for m in re.finditer(r'<script\s+type=[\'"]application/ld\+json[\'"]>(.*?)</script>', html, re.DOTALL):
            print("JSON-LD:", m.group(1)[:300])
except Exception as e:
    print("Failed:", e)
