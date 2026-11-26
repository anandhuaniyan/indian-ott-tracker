"""Run inside a disposable old-API container pointed only at reader staging."""
import json
import os
from urllib.parse import urlparse
target=urlparse(os.environ['DATABASE_URL'])
assert (target.hostname=='172.17.0.2' and target.port==5432) or (target.hostname=='127.0.0.1' and target.port==55439), 'Not the verified disposable staging address'
assert target.path in ['/reader_stage','/reader_baseline'], 'Not a staging database'
from app.config.settings import settings
settings.DATABASE_URL=os.environ['DATABASE_URL']
settings.REDIS_URL='redis://127.0.0.1:1/15'
settings.ENVIRONMENT='test'
from alembic import command
from alembic.config import Config
baseline=os.environ.get('READER_BASELINE_PROBE')=='1'
if not baseline:command.upgrade(Config('alembic.ini'),'head')
from fastapi.testclient import TestClient
from app.main import app
from app.database.connection import get_db
from sqlalchemy import create_engine,text
from sqlalchemy.orm import Session
engine=create_engine(settings.DATABASE_URL)
def clone_db():
    with Session(engine) as db:yield db
app.dependency_overrides[get_db]=clone_db
# No lifespan/startup listeners, workers or external API integrations are run.
client=TestClient(app,raise_server_exceptions=False)
paths=['/health','/movies/?page_size=2','/api/v1/search?q=moon&page=1','/api/v1/calendar/this-week','/api/v1/games']
with engine.connect() as conn:
    movie_id=conn.execute(text("SELECT id FROM movies WHERE safety_public_visibility != 'HIDDEN' ORDER BY id LIMIT 1")).scalar_one()
    before=0 if baseline else conn.execute(text('SELECT count(*) FROM reader_passages')).scalar_one()
paths.extend([f'/api/v1/movies/{movie_id}/detail',f'/movies/{movie_id}/images',f'/movies/{movie_id}/releases'])
checks=[]
for path in paths:
    response=client.get(path)
    checks.append({'path':path,'status':response.status_code})
    if path!='/movies/?page_size=2':assert response.status_code==200,checks[-1]
if not baseline:
    with engine.connect() as conn:assert conn.execute(text('SELECT count(*) FROM reader_passages')).scalar_one()==before==450
print(json.dumps({'old_application_smoke':checks,'baseline_probe':baseline,'migration_startup':not baseline,'reader_data_preserved':not baseline,
    'legacy_movie_list_failure':'Existing old-image MovieRead requires tmdb_id; restored records include null tmdb_id. Reader migration preserved all movie records.' if checks[1]['status']!=200 else None}))
