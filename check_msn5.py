import re

with open('msn_news_home.html', 'r', encoding='utf-8') as f:
    t = f.read()

# Look for any links on the page
all_links = re.findall(r'href="(https://www\.msn\.com[^"]+)"', t)
print(f'All MSN links found: {len(all_links)}')
for link in all_links[:30]:
    print(f'  {link[:120]}')

# Look for article JSON data
article_json = re.findall(r'{"articleId":"([^"]+)"', t)
print(f'Article JSON IDs: {len(article_json)}')
for aid in article_json[:10]:
    print(f'  {aid}')

# Look for any GUID-like patterns
guids = re.findall(r'articleId[^\s"]*"[^"]*"[^"]*"([^"]+)"', t)
print(f'GUID patterns: {len(guids)}')
for g in guids[:10]:
    print(f'  {g}')

# Let's search for habeebi or any movie-related content
habeebi = re.findall(r'habeebi', t, re.IGNORECASE)
print(f'Habeebi mentions: {len(habeebi)}')
movie_mentions = re.findall(r'movie', t, re.IGNORECASE)
print(f'Movie mentions: {len(movie_mentions)}')
