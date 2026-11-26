import re

with open('msn_news_home.html', 'r', encoding='utf-8') as f:
    t = f.read()

# Look for article links in the HTML
# MSN uses various patterns - let's look for entertainment/news links
entertainment_links = re.findall(r'href="(https://www\.msn\.com[^"]*entertainment[^"]*)"', t)
print(f'Entertainment links found: {len(entertainment_links)}')
for link in entertainment_links[:10]:
    print(f'  {link}')

# Look for sp-articleId patterns more broadly
article_ids = re.findall(r'sp-articleId[^\s"\']+', t)
print(f'Article ID strings found: {len(article_ids)}')
for aid in article_ids[:10]:
    print(f'  {aid}')

# Look for any news article links
news_links = re.findall(r'href="(https://www\.msn\.com/en-in/news/[^"]+)"', t)
print(f'News links found: {len(news_links)}')
for link in news_links[:10]:
    print(f'  {link}')

# Look for article data attributes
data_articles = re.findall(r'data-article-id="([^"]+)"', t)
print(f'Data article IDs found: {len(data_articles)}')
for aid in data_articles[:10]:
    print(f'  {aid}')

# Let's look at what the page contains
print("\n--- First 2000 chars of text content ---")
text = re.sub(r'<[^>]+>', ' ', t)
text = re.sub(r'\s+', ' ', text)
print(text[:2000])
