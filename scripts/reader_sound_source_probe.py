"""Read public licensing/preview metadata; performs no authenticated download."""
import re
import urllib.request

url = 'https://freesound.org/people/F.M.Audio/sounds/614716/'
with urllib.request.urlopen(url, timeout=30) as response:
    html = response.read(2_000_000).decode()
for value in sorted(set(re.findall(r'https[^\s"<>]+(?:mp3|ogg)', html))):
    print(value)
