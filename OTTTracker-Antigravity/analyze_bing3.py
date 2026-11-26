import sys, io, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

html = open('bing_agadha.html', encoding='utf-8', errors='replace').read()
print(f"Size: {len(html)}")

# Look for common Bing result patterns
# Bing uses b_algo class for organic results
results = re.findall(r'<li class="b_algo[^"]*"[^>]*>(.*?)</li>', html, re.DOTALL)
print(f"b_algo results: {len(results)}")
for r in results[:5]:
    hrefs = re.findall(r'href="(https?://[^"]+)"', r)
    print(f"  Links: {hrefs[:3]}")
    title = re.search(r'<h2>(.*?)</h2>', r, re.DOTALL)
    if title:
        print(f"  Title: {re.sub(r'<[^>]+>', '', title.group(1))[:80]}")

# Also try simpler regex
all_h2 = re.findall(r'<h2[^>]*>(.*?)</h2>', html, re.DOTALL)
print(f"\nAll h2 tags: {len(all_h2)}")
for h in all_h2[:5]:
    clean = re.sub(r'<[^>]+>', '', h).strip()
    print(f"  {clean[:80]}")

# Look for cite tags (Bing shows URLs in cite tags)
cites = re.findall(r'<cite[^>]*>(.*?)</cite>', html, re.DOTALL)
print(f"\nCite tags: {len(cites)}")
for c in cites[:10]:
    clean = re.sub(r'<[^>]+>', '', c).strip()
    print(f"  {clean[:100]}")

# Check for result URLs in the HTML structure
result_urls = re.findall(r'u="(https?://[^"]+)"', html)
print(f"\nResult URLs (u= attribute): {len(result_urls)}")
for u in result_urls[:10]:
    print(f"  {u[:100]}")
