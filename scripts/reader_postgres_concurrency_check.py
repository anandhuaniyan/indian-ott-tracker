"""Concurrent private-reader API writes in a dedicated staging database copy."""
import json
import os
import uuid
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from threading import Barrier
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
url='postgresql+psycopg://reader:reader-local-staging-only@127.0.0.1:55439/reader_concurrency'
os.environ.update(DATABASE_URL=url,REDIS_URL='redis://127.0.0.1:1/15',ENVIRONMENT='test')
from app.config.settings import settings
settings.DATABASE_URL=url;settings.REDIS_URL=os.environ['REDIS_URL'];settings.ENVIRONMENT='test';settings.FRONTEND_ORIGINS='http://testserver';settings.SITE_URL='http://testserver'
from app.main import app
from app.database.connection import get_db
from app.core.user_auth import require_user
from app.models.community_rating import User
from app.models.reader import ReaderNovel,ReaderChapter,ReaderPassage,ReaderProgress,ReaderBookmark,ReaderPreference
from app.services.reader import revision,passages
from fastapi.testclient import TestClient
engine=create_engine(url,pool_size=12,max_overflow=0)
with Session(engine) as db:
    user=User(email=f'concurrency-{uuid.uuid4().hex}@reader-staging.invalid',password_hash='not-a-login-password',display_name='Staging concurrency',is_active=True,role='USER')
    db.add(user);db.commit();db.refresh(user);uid=user.id;db.expunge(user)
    novel=db.query(ReaderNovel).filter_by(slug='the-hollow-crown').one()
    chapter=db.query(ReaderChapter).filter_by(novel_id=novel.id,position=1).one()
    payload={'novel_id':novel.id,'chapter_id':chapter.id,'passage_id':passages(db,revision(db,chapter,True))[0].stable_id}
def clone_db():
    with Session(engine) as db:yield db
app.dependency_overrides[get_db]=clone_db
app.dependency_overrides[require_user]=lambda:user
client=TestClient(app)
results=[]
for path,body in [('progress',payload),('bookmarks',payload),('preferences',{'theme':'cinematic','sound':False})]:
    barrier=Barrier(8)
    def write(_):
        barrier.wait(timeout=10)
        return client.post('/api/v1/readers-corner/me/'+path,json=body,headers={'Origin':'http://testserver'}).status_code
    with ThreadPoolExecutor(max_workers=8) as workers:statuses=list(workers.map(write,range(8)))
    assert statuses==[200]*8,(path,statuses)
    results.append({'endpoint':path,'simultaneous_requests':8,'statuses':statuses})
with Session(engine) as db:
    assert db.query(ReaderProgress).filter_by(user_id=uid).count()==1
    assert db.query(ReaderBookmark).filter_by(user_id=uid).count()==1
    assert db.query(ReaderPreference).filter_by(user_id=uid).count()==1
report={'checks':results,'no_duplicate_rows':True,'database':'reader_concurrency','production_writes':False,'authentication':'Dependency override for synthetic clone-only user; production auth not exercised here'}
(Path(__file__).resolve().parents[1]/'output/readers-corner-20261011/postgres-concurrency.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
print(json.dumps(report));engine.dispose()
