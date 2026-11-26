import re

with open('msn_news_home.html', 'r', encoding='utf-8') as f:
    t = f.read()

print(f'Size: {len(t)}')

# Look for article links
article_links = re.findall(r'href="(https://www\.msn\.com/en-in/entertainment/news/[^"]+)"', t)
print(f'Article links found: {len(article_links)}')
for link in article_links[:10]:
    print(f'  {link}')

# Look for sp-articleId patterns
article_ids = re.findall(r'sp-articleId-([a-fA-F0-9\-]+)', t)
print(f'Article IDs found: {len(article_ids)}')
for aid in article_ids[:10]:
    print(f'  {aid}')

# Look for any article patterns
article_patterns = re.findall(r'"(/en-in/entertainment/news/[^"]+)"', t)
print(f'Article patterns: {len(article_patterns)}')
for p in article_patterns[:10]:
    print(f'  {p}')
