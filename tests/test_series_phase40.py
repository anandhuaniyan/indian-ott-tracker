"""Read-only API calls against synthetic in-memory SQLite, no migration tests."""
import pytest
from test_series_phase2 import series_db, seeded, client
from app.models.ott_platform import OttPlatform
from app.models.series import SeriesReleaseEvent, SeriesSubject

BASE={'from':'2026-12-28','to':'2027-01-03','country':'IN','event_type':'STREAMING_RELEASE','timezone':'Asia/Kolkata','provider':'fixture','limit':2}
@pytest.fixture
def events(seeded):
 db=seeded['db'];p=db.query(OttPlatform).filter_by(slug='fixture').one()
 other=OttPlatform(name='Other synthetic',slug='other');inactive=OttPlatform(name='Inactive synthetic',slug='inactive',is_active=False)
 db.add_all([other,inactive]);db.flush()
 hidden=SeriesSubject(tv_show_id=seeded['hidden'].id);db.add(hidden);db.flush()
 ids=[]
 for n in range(8):
  e=SeriesReleaseEvent(subject_id=seeded['subject'].id,event_key=f'phase40:{n}',kind='STREAMING_RELEASE',country='IN',provider_id=p.id,year=2026,month=12,day=29+n%2,precision='DAY',state='CONFIRMED',accepted_assertion_id=seeded['assertion'].id)
  db.add(e);db.flush();ids.append(e.id)
 for n,(country,provider,subject,state,current) in enumerate([('SG',p.id,seeded['subject'].id,'CONFIRMED',True),('IN',other.id,seeded['subject'].id,'CONFIRMED',True),('IN',p.id,hidden.id,'CONFIRMED',True),('IN',p.id,seeded['subject'].id,'CANCELLED',True),('IN',p.id,seeded['subject'].id,'CONFIRMED',False)]):
  db.add(SeriesReleaseEvent(subject_id=subject,event_key=f'other40:{n}',kind='STREAMING_RELEASE',country=country,provider_id=provider,year=2026,month=12,day=30,precision='DAY',state=state,is_current=current,accepted_assertion_id=seeded['assertion'].id))
 db.commit();return ids,p.id,other.id

def get(client,**changes):return client.get('/api/v1/series/calendar',params={**BASE,**changes})

def test_provider_country_and_stable_complete_pagination(client,events):
 expected,pid,_=events;seen=[];cursor=None
 while True:
  r=get(client,**({'cursor':cursor} if cursor else {}));assert r.status_code==200
  page=r.json();seen += [e['id'] for e in page['items']]
  assert all(e['country']=='IN' and e['provider_id']==pid for e in page['items'])
  cursor=page['next_cursor']
  if not cursor:break
 assert len(seen)==len(set(seen))==8 and set(seen)==set(expected)
 assert [e['country'] for e in get(client,country='SG').json()['items']]==['SG']

@pytest.mark.parametrize('changed',[{'country':'SG'},{'provider':'other'},{'from':'2026-12-29'},{'to':'2027-01-02'},{'timezone':'UTC'},{'event_type':'EPISODE_AIR','provider':''}])
def test_provider_cursor_scope(client,events,changed):
 cursor=get(client).json()['next_cursor'];assert cursor
 assert get(client,cursor=cursor,**changed).status_code==422

@pytest.mark.parametrize('provider',['','missing','inactive','Fixture','bad/name','bad space','1'*101])
def test_provider_validation(client,events,provider):assert get(client,provider=provider).status_code==422

@pytest.mark.parametrize('changed',[{'country':'in'},{'country':'IND'},{'from':'2026-02-30'},{'to':'2026-12-01'},{'to':'2027-03-01'},{'timezone':'Invalid/Zone'},{'event_type':'EPISODE_AIR'},{'sort':'name'}])
def test_invalid_scope(client,events,changed):assert get(client,**changed).status_code==422

def test_empty_territory_is_not_foreign_availability(client,events):assert get(client,country='JP').json()['items']==[]

def test_provider_catalogue_is_canonical_active_read_only(client,events,seeded):
 db=seeded['db'];before=db.query(OttPlatform).count()
 r=client.get('/api/v1/series/calendar/providers');assert r.status_code==200
 rows=r.json()['items'];assert {p['slug'] for p in rows}=={'fixture','other'}
 assert len({p['id'] for p in rows})==len(rows);assert db.query(OttPlatform).count()==before

def test_omitted_provider_preserves_unfiltered_streaming(client,events):
 params={k:v for k,v in BASE.items() if k!='provider'};params['limit']=50
 r=client.get('/api/v1/series/calendar',params=params);assert r.status_code==200
 assert len(r.json()['items'])==9 and {e['provider_id'] for e in r.json()['items']}==set(events[1:])

def test_unfiltered_cursor_cannot_be_reused_for_provider(client,events):
 params={k:v for k,v in BASE.items() if k!='provider'}
 cursor=client.get('/api/v1/series/calendar',params=params).json()['next_cursor']
 assert get(client,cursor=cursor).status_code==422
