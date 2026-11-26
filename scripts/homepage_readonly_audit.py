"""Read public HTTPS and production DB metadata; never writes to production."""
import json
import subprocess
import urllib.request
from pathlib import Path
from datetime import datetime, timezone

OUT = Path('output/homepage-regression-20261015')
OUT.mkdir(parents=True, exist_ok=True)
result = {'checked_at': datetime.now(timezone.utc).isoformat(), 'languages': {}}
for language in ('all', 'ml', 'ta', 'te', 'hi', 'kn', 'en', 'ko', 'ja', 'zh', 'es', 'fr'):
    url = 'https://otttracker.in/api/v1/home' + ('' if language == 'all' else '?language=' + language)
    data = json.loads(subprocess.run(['curl.exe', '--fail', '--silent', '--show-error', '--max-time', '60', url], check=True, capture_output=True, text=True, encoding='utf-8').stdout)
    (OUT / f'live-home-{language}.json').write_text(json.dumps(data, indent=2), encoding='utf-8')
    result['languages'][language] = {key: {'count': len(data[key]), 'null_popularity': sum(x['popularity'] is None for x in data[key]), 'missing_poster': sum(not x['poster_path'] for x in data[key]), 'missing_date': sum(not x['release_date'] for x in data[key]), 'missing_rating': sum(x['rating'] is None for x in data[key]), 'ids': [x['id'] for x in data[key]]} for key in ('popular', 'recently_added', 'highest_rated', 'latest_theatrical')}
code = '''
import json
from sqlalchemy import text
from app.database.session import SessionLocal
s=SessionLocal()
s.execute(text('SET TRANSACTION READ ONLY'))
s.execute(text("SET LOCAL statement_timeout='20s'"))
queries={
 'null_popularity': "SELECT id,title,poster_path,release_date,popularity,original_language,created_at FROM movies WHERE popularity IS NULL AND adult=false AND safety_public_visibility='FULL' ORDER BY id DESC",
 'correct_popular': "SELECT m.id,m.title,m.poster_path,m.release_date,m.popularity,m.vote_count,r.rating,r.source FROM movies m LEFT JOIN movie_ratings r ON r.movie_id=m.id AND lower(r.source)='imdb' WHERE m.adult=false AND m.safety_public_visibility='FULL' ORDER BY m.popularity DESC NULLS LAST,m.vote_count DESC NULLS LAST,m.id DESC LIMIT 12",
 'coverage': "SELECT count(*) AS movies,count(poster_path) AS posters,count(release_date) AS release_dates,count(popularity) AS popularity FROM movies",
 'rating_coverage': "SELECT source,count(*) AS rows,count(rating) AS rated FROM movie_ratings GROUP BY source"
}
print(json.dumps({k:[dict(x) for x in s.execute(text(v)).mappings()] for k,v in queries.items()},default=str))
s.rollback()
'''
raw = subprocess.run(['docker', 'exec', '-i', 'indian_ott_api', 'python', '-c', code], check=True, capture_output=True, text=True, encoding='utf-8')
result['postgres'] = json.loads(raw.stdout)
(OUT / 'audit.json').write_text(json.dumps(result, indent=2), encoding='utf-8')
print(json.dumps(result, indent=2))

