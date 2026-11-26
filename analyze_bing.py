import re
html = open('bing_agadha.html', encoding='utf-8', errors='replace').read()
links = re.findall(r'href="(https?://[^"]+)"', html)
filtered = [l for l in links if 'bing.com' not in l and 'microsoft.com' not in l and 'msn.com' not in l]
print('=== Non-Bing/MSN links found ===')
for l in filtered[:20]:
    print(l)

# Also look for any mention of ZEE5, date patterns, etc.
print()
print('=== Content snippets mentioning OTT/platforms/dates ===')
text = re.sub(r'<[^>]+>', ' ', html)
text = re.sub(r'\s+', ' ', text).strip()
for kw in ['ZEE5', 'zee5', 'Ott', 'ott', 'where to watch', '2026', 'Sep', 'September', 'release']:
    for m in re.finditer(kw, text, re.IGNORECASE):
        start = max(0, m.start()-80)
        end = min(len(text), m.end()+80)
        print(f'[{kw}] ...{text[start:end]}...')
