"""Verify all TMDB poster paths in cineGuessData.js return HTTP 200."""
import re
import urllib.request

with open("frontend/src/games/cineGuessData.js", encoding="utf-8") as f:
    content = f.read()

# Extract id, title, posterPath pairs
entries = re.findall(
    r'id:\s*"([^"]+)".*?title:\s*"([^"]+)".*?posterPath:\s*"(/[^"]+)"',
    content, re.DOTALL
)

print(f"Checking {len(entries)} poster paths...\n")
bad = []
for movie_id, title, path in entries:
    url = f"https://image.tmdb.org/t/p/w92{path}"
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        r = urllib.request.urlopen(req, timeout=8)
        status = r.status
        r.close()
    except urllib.error.HTTPError as e:
        status = e.code
    except Exception as e:
        status = str(e)[:50]

    ok = str(status) == "200"
    mark = "OK" if ok else "BAD"
    print(f"  {mark} [{status}] {title}")
    if not ok:
        bad.append((movie_id, title, path, status))

print(f"\n{'='*50}")
print(f"Total: {len(entries)} | OK: {len(entries)-len(bad)} | BAD: {len(bad)}")
if bad:
    print("\nPaths to fix:")
    for movie_id, title, path, status in bad:
        print(f"  {title} (id={movie_id}): {path} -> {status}")
