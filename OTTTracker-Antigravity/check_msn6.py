import re

with open('msn_habeebi_32char.html', 'r', encoding='utf-8') as f:
    t = f.read()

print(f'Size: {len(t)}')
m = re.search(r'<title>(.*?)</title>', t)
print(f'Title: {m.group(1) if m else "N/A"}')
text = re.sub(r'<[^>]+>', ' ', t)
text = re.sub(r'\s+', ' ', text)
print(text[:500])