import sys, io, re, base64
from urllib.parse import unquote
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

html = open('bing_agadha.html', encoding='utf-8', errors='replace').read()

# Bing uses redirect URLs with u=a1<base64-encoded-url> pattern
# These are URL-encoded and then base64-encoded
redirect_urls = re.findall(r'u=a1([^&]+)', html)
print(f"Found {len(redirect_urls)} redirect URLs")
for i, u in enumerate(redirect_urls[:10]):
    decoded = unquote(u)
    try:
        # Bing uses a specific base64-like encoding
        # The URL is in the 'u' parameter, often base64 encoded
        actual_url = base64.b64decode(decoded + '==').decode('utf-8', errors='replace')
        print(f"  [{i}] {actual_url[:150]}")
    except:
        # Maybe it's just URL-encoded
        try:
            actual_url = unquote(decoded)
            print(f"  [{i}] {actual_url[:150]}")
        except:
            print(f"  [{i}] {decoded[:150]}")

# Also look at the 'ru=' parameter
ru_params = re.findall(r'ru=([^&"]+)', html)
print(f"\nFound {len(ru_params)} ru= params")
for r in ru_params[:10]:
    decoded = unquote(r)
    if decoded.startswith('http'):
        print(f"  {decoded[:150]}")

# Try different approach - look for the <cite> tags and titles in search results
# Bing shows the destination URL in cite tags
print("\n\n=== Search result titles and URLs ===")
# Find all result blocks
result_blocks = re.split(r'<li class="b_algo', html)
for i, block in enumerate(result_blocks[1:6]):  # Skip first empty split
    title_match = re.search(r'<h2[^>]*>(.*?)</h2>', block, re.DOTALL)
    cite_match = re.search(r'<cite[^>]*>(.*?)</cite>', block, re.DOTALL)
    if title_match:
        title = re.sub(r'<[^>]+>', '', title_match.group(1)).strip()
    else:
        title = "N/A"
    if cite_match:
        cite = re.sub(r'<[^>]+>', '', cite_match.group(1)).strip()
    else:
        cite = "N/A"
    print(f"\nResult {i+1}:")
    print(f"  Title: {title[:100]}")
    print(f"  URL: {cite[:150]}")
