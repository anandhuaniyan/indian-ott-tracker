import re
import sys
import io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

html = open('bing_agadha2.html', encoding='utf-8', errors='replace').read()
print(f"File size: {len(html)}")
urls = re.findall(r'href="(https?://[^"]+)"', html)
ext = [u for u in urls if 'bing.com' not in u and 'microsoft.com' not in u]
print(f"External URLs: {len(ext)}")
for u in ext[:20]:
    print(u[:150])
    
# Also look for all href patterns
print("\nAll href examples:")
for m in re.finditer(r'href="([^"]+)"', html)[:10]:
    print(m.group(1)[:150])
