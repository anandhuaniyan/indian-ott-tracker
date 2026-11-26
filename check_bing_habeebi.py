import re

with open('bing_habeebi.html', 'r', encoding='utf-8') as f:
    t = f.read()

print(f'Size: {len(t)}')

# Look for b_algo result blocks
b_algo_count = t.count('b_algo')
print(f'b_algo count: {b_algo_count}')

# Extract all hrefs from h2 tags (search result titles)
h2_links = re.findall(r'<h2[^>]*>.*?<a[^>]*href="([^"]+)"', t, re.DOTALL)
print(f'H2 links found: {len(h2_links)}')
for link in h2_links[:15]:
    print(f'  {link[:150]}')

# Look for MSN links specifically
msn_links = [l for l in h2_links if 'msn.com' in l]
print(f'\nMSN links in results: {len(msn_links)}')
for link in msn_links:
    print(f'  {link}')

# Also look for articleId patterns in the page
article_ids = re.findall(r'articleId[^\s"\']+', t)
print(f'\nArticle ID patterns: {len(article_ids)}')
for aid in article_ids[:10]:
    print(f'  {aid}')

# Let's also check for u=a1 base64 encoded URLs
u_a1 = re.findall(r'u=a1([A-Za-z0-9+/=]+)&', t)
print(f'\nu=a1 encoded URLs: {len(u_a1)}')
for encoded in u_a1[:10]:
    import base64
    for padding in ['', '=', '==', '===']:
        try:
            decoded = base64.b64decode(encoded + padding, validate=True).decode('utf-8', errors='replace')
            if decoded.startswith('http'):
                print(f'  -> {decoded[:150]}')
                break
        except:
            pass

# Also check the page for habeebi mentions
habeebi_count = t.lower().count('habeebi')
print(f'\nHabeebi mentions in page: {habeebi_count}')

# Save a snippet of the text
text = re.sub(r'<[^>]+>', ' ', t)
text = re.sub(r'\s+', ' ', text)
if 'habeebi' in text.lower():
    idx = text.lower().index('habeebi')
    print(f'\nContext around habeebi: {text[max(0,idx-200):idx+200]}')