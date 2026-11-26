import sys
import re
import base64

filename = sys.argv[1] if len(sys.argv) > 1 else 'bing_habeebi.html'

with open(filename, 'r', encoding='utf-8') as f:
    t = f.read()

# The redirect URLs are in the href attributes - need to extract u parameter from them
# Pattern: bing.com/ck/a?!&&p=...&u=a1<base64>&...
redirect_urls = re.findall(r'href="(https://www\.bing\.com/ck/a\?[^"]+)"', t)
print(f'Redirect URLs found: {len(redirect_urls)}')

# Extract u=a1 parameter from each
all_decoded = set()
for redirect_url in redirect_urls:
    # Unescape HTML entities
    redirect_url = redirect_url.replace('&', '&')
    u_match = re.search(r'[?&]u=a1([A-Za-z0-9+/=]+)', redirect_url)
    if u_match:
        encoded = u_match.group(1)
        for padding in ['', '=', '==', '===']:
            try:
                decoded = base64.b64decode(encoded + padding, validate=True).decode('utf-8', errors='replace')
                if decoded.startswith('http'):
                    all_decoded.add(decoded)
                    break
            except:
                pass

print(f'\nDecoded URLs: {len(all_decoded)}')
for url in sorted(all_decoded):
    print(f'  {url}')

# Now let's check if any of these are MSN articles
msn_urls = [u for u in all_decoded if 'msn.com' in u]
print(f'\nMSN URLs found: {len(msn_urls)}')
for url in msn_urls:
    print(f'  {url}')

# Let's also extract the text snippets from the search results
# Look for the snippet divs
snippets = re.findall(r'<div[^>]*class="[^"]*b_caption[^"]*"[^>]*>.*?</div>', t, re.DOTALL | re.IGNORECASE)
print(f'\nSnippet blocks: {len(snippets)}')
for snippet in snippets[:5]:
    clean = re.sub(r'<[^>]+>', ' ', snippet)
    clean = re.sub(r'\s+', ' ', clean)
    # Encode to handle special characters
    try:
        print(f'  {clean[:300]}')
    except UnicodeEncodeError:
        print(f'  {clean[:300].encode("ascii", "ignore").decode("ascii")}')

# Look for habeebi in the decoded URLs or snippets
print(f'\n--- Checking for habeebi in results ---')
habeebi_found = False
for url in all_decoded:
    if 'habeebi' in url.lower():
        print(f'Found in URL: {url}')
        habeebi_found = True

for snippet in snippets:
    if 'habeebi' in snippet.lower():
        clean = re.sub(r'<[^>]+>', ' ', snippet)
        clean = re.sub(r'\s+', ' ', clean)
        print(f'Found in snippet: {clean[:200]}')
        habeebi_found = True

if not habeebi_found:
    print('No habeebi found in results')