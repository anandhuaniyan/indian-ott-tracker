"""Country-aware discovery projections over synthetic SQLite only."""
from datetime import datetime,timedelta,timezone,date
import pytest
from test_series_phase2 import series_db,seeded,client
from app.api.v1.public import router as movie_router
from app.models.movie import Movie
from app.models.tv_show import TVShow
from app.models.ott_availability import OttAvailability
from app.models.series import SeriesSubject,SeriesOffer,SeriesOfferDecision,SeriesAvailabilityObservation,SeriesContentPolicy,SeriesReleaseEvent

@pytest.fixture
def scope(client,seeded):
 client.app.include_router(movie_router)
 db=seeded['db'];now=datetime.now(timezone.utc);provider=db.query(__import__('app.models.ott_platform',fromlist=['OttPlatform']).OttPlatform).filter_by(slug='fixture').one();ids={}
 for i,status in enumerate(['available_now','coming_soon','expired','unknown','conflict','foreign','past_date','absent']):
  movie=Movie(tmdb_id=94300+i,title='Synthetic '+status,original_language='ml',safety_public_visibility='FULL');show=TVShow(tmdb_id=95300+i,name='Synthetic '+status,original_language='ml',adult=False)
  db.add_all([movie,show]);db.flush();db.add(SeriesContentPolicy(tv_show_id=show.id,visibility='PUBLIC'));subject=SeriesSubject(tv_show_id=show.id);db.add(subject);db.flush();country='SG' if status=='foreign' else 'IN'
  if status in ['available_now','expired','conflict','foreign','absent']:
   obs=SeriesAvailabilityObservation(subject_id=subject.id,provider_id=provider.id,country=country,offer_type='SUBSCRIPTION',state='ABSENT' if status=='absent' else 'PRESENT',observed_at=now-timedelta(days=2),source_assertion_id=seeded['assertion'].id,source_scope='SERIES',complete=True,idempotency_key=f'phase43:{i}')
   db.add(obs);db.flush();decision=SeriesOfferDecision(observation_id=obs.id,decision='REJECT' if status=='conflict' else 'ACCEPT',policy_version='synthetic',reason='Synthetic scoped proof');db.add(decision);db.flush()
   db.add(SeriesOffer(subject_id=subject.id,provider_id=provider.id,country=country,offer_type='SUBSCRIPTION',state=obs.state,first_observed_at=now-timedelta(days=2),last_observed_at=now-timedelta(days=1),checked_at=now-timedelta(days=1),decision_id=decision.id,effective_end=now-timedelta(hours=1) if status=='expired' else None))
  if status=='coming_soon':
   day=(now+timedelta(days=10)).date();db.add(SeriesReleaseEvent(subject_id=subject.id,event_key=f'p43:{i}',kind='STREAMING_RELEASE',country=country,provider_id=provider.id,year=day.year,month=day.month,day=day.day,precision='DAY',state='CONFIRMED',accepted_assertion_id=seeded['assertion'].id))
  if status not in ['unknown','absent']:
   observed=status in ['available_now','foreign'];coming=status=='coming_soon'
   db.add(OttAvailability(movie_id=movie.id,provider='Fixture Provider',country=country,watch_type='subscription',status='available' if observed else 'released',verification_status='NEEDS_REVIEW' if status=='conflict' else 'CONFIRMED',release_state='OBSERVED_AVAILABLE' if observed else 'UPCOMING_CONFIRMED' if coming else 'RELEASED_CONFIRMED',last_seen_at=now if observed else None,ott_release_date=(now+timedelta(days=10)).date() if coming else (now-timedelta(days=100)).date()))
  ids[status]=(movie.id,show.id)
 db.commit();return client,ids

@pytest.mark.parametrize('kind',['movies','series'])
@pytest.mark.parametrize('status',['available_now','coming_soon','unknown'])
def test_scoped_statuses(scope,kind,status):
 c,ids=scope;endpoint='/api/v1/discover' if kind=='movies' else '/api/v1/series'
 r=c.get(endpoint,params={'availability_status':status,'country':'IN','language':'ml','platform':'Fixture Provider'} if kind=='movies' else {'availability_status':status,'country':'IN','language':'ml','provider':'fixture'})
 assert r.status_code==200,r.text
 got={x['id'] for x in r.json()['items']};idx=0 if kind=='movies' else 1
 assert ids[status][idx] in got;assert ids['foreign'][idx] not in got or status=='unknown'
 assert ids['conflict'][idx] in got if status=='unknown' else ids['conflict'][idx] not in got
 assert ids['past_date'][idx] in got if status=='unknown' else ids['past_date'][idx] not in got

def test_expiration_is_explicit_never_inferred(scope):
 c,ids=scope
 r=c.get('/api/v1/series',params={'availability_status':'expired','provider':'fixture'});assert {x['id'] for x in r.json()['items']}=={ids['expired'][1]}
 r=c.get('/api/v1/discover',params={'availability_status':'expired'});assert r.status_code==422 and 'expiration evidence' in r.json()['detail']
 r=c.get('/api/v1/series',params={'availability_status':'unknown','provider':'fixture'});assert ids['absent'][1] in {x['id'] for x in r.json()['items']}

@pytest.mark.parametrize('kind',['movies','series'])
def test_country_and_cursor_before_paging(scope,kind):
 c,ids=scope;endpoint='/api/v1/discover' if kind=='movies' else '/api/v1/series';base={'country':'IN','availability_status':'unknown','page_size':1} if kind=='movies' else {'country':'IN','availability_status':'unknown','limit':1}
 first=c.get(endpoint,params=base);assert first.status_code==200,first.text
 token=first.json()['next_cursor'];assert token
 assert c.get(endpoint,params={**base,'country':'SG','cursor':token}).status_code==422
 assert c.get(endpoint,params={**base,'availability_status':'available_now','cursor':token}).status_code==422
 seen=[];r=first
 while True:
  seen.extend(x['id'] for x in r.json()['items']);token=r.json()['next_cursor']
  if not token:break
  r=c.get(endpoint,params={**base,'cursor':token});assert r.status_code==200,r.text
 assert len(seen)==len(set(seen))
 r=c.get(endpoint,params={'country':'SG','availability_status':'available_now'});assert r.status_code==200 and {x['id'] for x in r.json()['items']}=={ids['foreign'][0 if kind=='movies' else 1]}
 if kind=='movies':assert all(x['availability_country']=='SG' and x['ott_platforms']==['Fixture Provider'] for x in r.json()['items'])

@pytest.mark.parametrize('endpoint',['/api/v1/discover','/api/v1/series'])
@pytest.mark.parametrize('params',[{'availability_status':'invented'},{'country':'ZZ'},{'country':'ALL'},{'country':'1N'},{'cursor':'tampered'}])
def test_invalid_filters(scope,endpoint,params):assert scope[0].get(endpoint,params=params).status_code==422

@pytest.mark.parametrize('endpoint',['/api/v1/discover','/api/v1/series'])
def test_normalization(scope,endpoint):
 c,_=scope;a=c.get(endpoint,params={'country':'in','availability_status':'Available-Now'});b=c.get(endpoint,params={'country':'IN','availability_status':'available_now'});assert a.status_code==b.status_code==200
 assert [x['id'] for x in a.json()['items']]==[x['id'] for x in b.json()['items']]

@pytest.mark.parametrize('endpoint',['/api/v1/discover','/api/v1/series'])
def test_provider_language_and_snapshot_binding(scope,endpoint):
 c,_=scope;base={'country':'IN','availability_status':'unknown','page_size':1} if endpoint.endswith('discover') else {'country':'IN','availability_status':'unknown','limit':1}
 token=c.get(endpoint,params=base).json()['next_cursor'];assert token
 for changed in [{'language':'en'},{'sort':'name'},{'platform':'Fixture Provider'} if endpoint.endswith('discover') else {'provider':'fixture'}]:
  assert c.get(endpoint,params={**base,**changed,'cursor':token}).status_code==422

def test_conflicts_do_not_cross_country_or_provider(scope,seeded):
 c,ids=scope;db=seeded['db'];mid=ids['available_now'][0]
 db.add(OttAvailability(movie_id=mid,provider='Fixture Provider',country='SG',watch_type='subscription',status='available',verification_status='NEEDS_REVIEW'))
 db.add(OttAvailability(movie_id=mid,provider='Other Provider',country='IN',watch_type='subscription',status='available',verification_status='NEEDS_REVIEW'));db.commit()
 params={'country':'IN','availability_status':'available_now','platform':'Fixture Provider'}
 assert mid in {x['id'] for x in c.get('/api/v1/discover',params=params).json()['items']}
 params.pop('platform');assert mid not in {x['id'] for x in c.get('/api/v1/discover',params=params).json()['items']}

def test_foreign_availability_never_appears_on_unknown_cards(scope):
 c,ids=scope;r=c.get('/api/v1/discover',params={'country':'SG','availability_status':'unknown'})
 card=next(x for x in r.json()['items'] if x['id']==ids['available_now'][0]);assert card['ott_platforms']==[] and card['ott_release_date'] is None

def test_future_observation_is_not_current_availability(scope,seeded):
 c,ids=scope;db=seeded['db'];row=db.query(OttAvailability).filter_by(movie_id=ids['available_now'][0]).one();row.last_seen_at=datetime.now(timezone.utc)+timedelta(days=2);db.commit()
 assert ids['available_now'][0] not in {x['id'] for x in c.get('/api/v1/discover',params={'availability_status':'available_now'}).json()['items']}

def test_existing_unfiltered_series_cursor_binding_is_preserved(scope):
 import base64,json
 from app.repositories.series_repository import binding_for
 c,_=scope;r=c.get('/api/v1/series',params={'limit':1});assert r.status_code==200
 token=r.json()['next_cursor'];body=json.loads(base64.urlsafe_b64decode(token+'='*(-len(token)%4)))
 old={'q':'','country':'IN','language':None,'genre':None,'provider':None,'distribution':None,'classification':None,'status':None,'year':None,'sort':'relevance'}
 assert body['binding']==binding_for(old)
 assert c.get('/api/v1/series',params={'limit':1,'cursor':token}).status_code==200

@pytest.mark.parametrize('mode',['UNKNOWN','MONTH','CANCELLED','SUPERSEDED'])
def test_incomplete_or_cancelled_stream_dates_are_not_coming_soon(scope,seeded,mode):
 c,ids=scope;db=seeded['db'];subject=db.query(SeriesSubject).filter_by(tv_show_id=ids['unknown'][1]).one()
 from app.models.ott_platform import OttPlatform
 pid=db.query(OttPlatform).filter_by(slug='fixture').one().id;day=(datetime.now(timezone.utc)+timedelta(days=20)).date()
 db.add(SeriesReleaseEvent(subject_id=subject.id,event_key='unknown-p43:'+mode,kind='STREAMING_RELEASE',country='IN',provider_id=pid,year=None if mode=='UNKNOWN' else day.year,month=None if mode=='UNKNOWN' else day.month,day=day.day if mode in ('CANCELLED','SUPERSEDED') else None,precision=mode if mode in ('UNKNOWN','MONTH') else 'DAY',state='CANCELLED' if mode=='CANCELLED' else 'CONFIRMED',is_current=mode!='SUPERSEDED',accepted_assertion_id=seeded['assertion'].id));db.commit()
 assert ids['unknown'][1] not in {x['id'] for x in c.get('/api/v1/series',params={'availability_status':'coming_soon','provider':'fixture'}).json()['items']}

def test_unknown_release_date_does_not_erase_actual_observed_availability(scope,seeded):
 c,ids=scope;db=seeded['db'];row=db.query(OttAvailability).filter_by(movie_id=ids['available_now'][0]).one();row.ott_release_date=None;db.commit()
 assert ids['available_now'][0] in {x['id'] for x in c.get('/api/v1/discover',params={'availability_status':'available_now'}).json()['items']}

def test_platform_identification_without_observation_stays_unknown(scope,seeded):
 c,ids=scope;db=seeded['db'];db.add(OttAvailability(movie_id=ids['unknown'][0],country='IN',provider='Fixture Provider',watch_type='subscription',status='available',verification_status='PLATFORM_CONFIRMED',release_state='PLATFORM_ONLY'));db.commit()
 assert ids['unknown'][0] not in {x['id'] for x in c.get('/api/v1/discover',params={'availability_status':'available_now'}).json()['items']}

def test_movie_date_filter_combines_before_pagination(scope,seeded):
 c,ids=scope;db=seeded['db'];row=db.query(Movie).filter_by(id=ids['available_now'][0]).one();row.release_date=date(2000,1,1);db.commit()
 r=c.get('/api/v1/discover',params={'availability_status':'available_now','country':'IN','date_from':'2030-01-01','page_size':1});assert r.status_code==200 and r.json()['total']==0 and r.json()['next_cursor'] is None
