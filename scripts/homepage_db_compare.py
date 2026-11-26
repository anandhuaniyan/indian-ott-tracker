"""Compare captured public payloads against PostgreSQL in a read-only transaction."""
import json
import subprocess
from pathlib import Path

out = Path('output/homepage-regression-20261015')
snapshots = {p.stem: json.loads(p.read_text(encoding='utf-8')) for p in out.glob('live-home-*.json')}
cards = {row['id']: row for data in snapshots.values() for key in ('popular', 'latest_theatrical', 'highest_rated', 'recently_added') for row in data[key]}
ids = ','.join(str(int(x)) for x in cards)
code = f'''
import json
from sqlalchemy import text
from app.database.session import SessionLocal
s=SessionLocal(); s.execute(text('SET TRANSACTION READ ONLY'))
s.execute(text("SET LOCAL statement_timeout='20s'"))
rows=s.execute(text("SELECT m.id,m.poster_path,coalesce(m.theatrical_release_date,m.release_date) AS release_date,m.popularity,r.rating FROM movies m LEFT JOIN movie_ratings r ON r.movie_id=m.id AND lower(r.source)='imdb' WHERE m.id IN ({ids})")).mappings().all()
gallery=s.execute(text("SELECT count(DISTINCT m.id) FROM movies m JOIN movie_images i ON i.movie_id=m.id WHERE m.poster_path IS NULL AND i.image_type='poster'")).scalar()
order=s.execute(text("WITH movies(id,popularity,vote_count) AS (VALUES (1,NULL::float,1000),(2,0,NULL),(3,5,NULL),(4,5,10),(5,5,10)) SELECT id FROM movies ORDER BY popularity DESC NULLS LAST,vote_count DESC NULLS LAST,id DESC")).scalars().all()
print(json.dumps(dict(rows=[dict(r) for r in rows],null_posters_with_gallery=gallery,postgres_order=order),default=str));s.rollback()
'''
data = json.loads(subprocess.run(['docker', 'exec', '-i', 'indian_ott_api', 'python', '-c', code], capture_output=True, text=True, encoding='utf-8', check=True).stdout)
mismatches = []
for db in data['rows']:
    for field in ('poster_path', 'release_date', 'popularity', 'rating'):
        if db[field] != cards[db['id']][field]:
            mismatches.append({'id': db['id'], 'field': field, 'database': db[field], 'api': cards[db['id']][field]})
result = {'compared_movies': len(data['rows']), 'fields': ['poster_path', 'release_date', 'popularity', 'rating'], 'mismatches': mismatches, 'null_posters_with_gallery': data['null_posters_with_gallery'], 'postgres_values_order': data['postgres_order']}
(out / 'database-comparison.json').write_text(json.dumps(result, indent=2), encoding='utf-8')
print(json.dumps(result, indent=2))
assert not mismatches
assert data['postgres_order'] == [5,4,3,2,1]
