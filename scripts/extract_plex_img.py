import re
import json

path = r'C:\Users\anadh\.gemini\antigravity-ide\brain\929434d9-d78c-4278-b588-395f48021b83\.system_generated\steps\855\content.md'
with open(path, 'r', encoding='utf-8', errors='ignore') as f:
    text = f.read()

# Look for metadata or JSON-LD
scripts = re.findall(r'<script[^>]*type=[\'"]application/ld\+json[\'"][^>]*>(.*?)</script>', text, re.DOTALL)
for s in scripts:
    print('LD+JSON:', s[:200])

# Look for image attributes
imgs = re.findall(r'https?://[^\s"\'<>]+(?:jpg|jpeg|png|webp)', text)
for u in set(imgs):
    if any(k in u.lower() for k in ['poster', 'thumb', 'media', 'art', 'image', 'plex']):
        print('Image:', u)
