import re
import sys
import io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

html = open('habeebi_bing.html', encoding='utf-8', errors='replace').read()
print(f"File size: {len(html)}")

urls = re.findall(r'href="(https?://[^"]+)', html)
ext = [u for u in urls if 'bing.com' not in u and 'microsoft.com' not in u]
print(f"External URLs found: {len(ext)}")
for u in ext[:20]:
    print(u[:150])

# Look for MSN URLs specifically
msn_urls = [u for u in urls if 'msn.com' in u]
print(f"\nMSN URLs: {len(msn_urls)}")
for u in msn_urls[:10]:
    print(u[:150])
