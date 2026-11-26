"""TV availability correctness regressions in synthetic SQLite; not production qualification."""
import json,os,tempfile
from pathlib import Path
from test_series_phase2 import series_db,seeded,client
from test_discovery_phase43 import scope

def _evidence_dir():
    d = os.environ.get('SERIES_QA_EVIDENCE_DIR')
    return Path(d) if d else Path(tempfile.gettempdir()) / 'ott_series_qa_evidence'

def test_corrected_expired_detail_and_provider_projection(scope):
 c,ids=scope;sid=ids['expired'][1]
 expiry=c.get('/api/v1/series',params={'country':'IN','provider':'fixture','availability_status':'expired'})
 details=c.get(f'/api/v1/series/{sid}',params={'country':'IN'})
 provider=c.get('/api/v1/series',params={'country':'IN','provider':'fixture'})
 assert expiry.status_code==details.status_code==provider.status_code==200
 observed={'seriesId':sid,'inExpiredDiscovery':sid in {r['id'] for r in expiry.json()['items']},'detailAvailabilityState':details.json()['availability']['state'],'detailOfferStates':[r['state'] for r in details.json()['availability']['offers']],'inProviderOnlyDiscovery':sid in {r['id'] for r in provider.json()['items']}}
 assert observed['inExpiredDiscovery'] and observed['detailAvailabilityState']=='UNKNOWN' and not observed['inProviderOnlyDiscovery']
 out=_evidence_dir();out.mkdir(parents=True,exist_ok=True);(out/'availability-divergence.json').write_text(json.dumps(observed,indent=2))

def test_corrected_rejected_offer_projection(scope):
 c,ids=scope;sid=ids['conflict'][1]
 status=c.get('/api/v1/series',params={'country':'IN','provider':'fixture','availability_status':'unknown'})
 details=c.get(f'/api/v1/series/{sid}',params={'country':'IN'})
 assert status.status_code==details.status_code==200
 observed={'seriesId':sid,'inUnknownDiscovery':sid in {r['id'] for r in status.json()['items']},'detailAvailabilityState':details.json()['availability']['state']}
 assert observed['inUnknownDiscovery'] and observed['detailAvailabilityState']=='UNKNOWN'
 out=_evidence_dir();out.mkdir(parents=True,exist_ok=True);(out/'rejected-offer-divergence.json').write_text(json.dumps(observed,indent=2))

from datetime import datetime,timedelta,timezone
import pytest
from sqlalchemy.exc import IntegrityError
from app.models.series import (SeriesSubject,SeriesOffer,SeriesOfferDecision,SeriesAvailabilityObservation,SeriesReleaseEvent)
from app.models.ott_platform import OttPlatform


def projected(c,sid,country='IN',provider=None):
 r=c.get(f'/api/v1/series/{sid}/availability',params={'country':country,**({'provider':provider} if provider else {})});assert r.status_code==200,r.text;return r.json()

@pytest.mark.parametrize('status,expected',[('available_now','available_now'),('coming_soon','coming_soon'),('expired','expired'),('unknown','unknown'),('conflict','unknown'),('foreign','unknown'),('past_date','unknown'),('absent','unknown')])
def test_discovery_search_detail_use_same_evidence(scope,status,expected):
 c,ids=scope;sid=ids[status][1]
 detail=c.get(f'/api/v1/series/{sid}',params={'country':'IN'}).json();a=detail['availability']
 assert a['availability_status']==expected
 assert projected(c,sid)['availability_status']==expected
 for q in ['',f'Synthetic {status}']:
  r=c.get('/api/v1/series',params={'q':q,'country':'IN','provider':'fixture','availability_status':expected})
  assert r.status_code==200,r.text;assert sid in {x['id'] for x in r.json()['items']}
 if expected!='available_now':
  assert a['state']=='UNKNOWN';assert all(x['watch_url'] is None for x in a['offers'])
 if status in ['available_now','coming_soon','expired','unknown','foreign']:
  out=_evidence_dir();out.mkdir(parents=True,exist_ok=True);f=out/'availability-cases.json';cases=json.loads(f.read_text()) if f.exists() else {};cases[status]=detail;f.write_text(json.dumps(cases,indent=2))

@pytest.mark.parametrize('change',['incomplete','rejected','expired_override','future_observation','future_check','wrong_country','wrong_provider','wrong_subject','wrong_type','wrong_state','unknown_state','inactive'])
def test_untrusted_offer_fails_closed_everywhere(scope,seeded,change):
 c,ids=scope;db=seeded['db'];sid=ids['available_now'][1];subject=db.query(SeriesSubject).filter_by(tv_show_id=sid).one();o=db.query(SeriesOffer).filter_by(subject_id=subject.id).one();d=db.get(SeriesOfferDecision,o.decision_id);a=db.get(SeriesAvailabilityObservation,d.observation_id)
 if change=='incomplete':a.complete=False
 elif change=='rejected':d.decision='REJECT'
 elif change=='expired_override':d.manual_override_expires_at=datetime.now(timezone.utc)-timedelta(seconds=1)
 elif change=='future_observation':a.observed_at=datetime.now(timezone.utc)+timedelta(days=1)
 elif change=='future_check':o.checked_at=datetime.now(timezone.utc)+timedelta(days=1)
 elif change=='wrong_country':a.country='SG'
 elif change=='wrong_provider':pass
 elif change=='wrong_subject':a.subject_id=seeded['subject'].id
 elif change=='wrong_type':a.offer_type='RENT'
 elif change=='wrong_state':a.state='ABSENT'
 elif change=='unknown_state':a.state=o.state='UNKNOWN'
 elif change=='inactive':db.get(OttPlatform,o.provider_id).is_active=False
 if change=='wrong_provider':
  other=OttPlatform(name='Mismatch',slug='mismatch');db.add(other);db.flush();a.provider_id=other.id
 db.commit();detail=projected(c,sid);assert detail['availability_status']=='unknown';assert detail['state']=='UNKNOWN';assert all(x['watch_url'] is None for x in detail['offers'])
 for params in [{'provider':'fixture'},{'provider':'fixture','availability_status':'available_now'}]:
  r=c.get('/api/v1/series',params=params);assert r.status_code==200,r.text;assert sid not in {x['id'] for x in r.json()['items']}


def test_country_provider_isolation_and_search_combinations(scope,seeded):
 c,ids=scope;sid=ids['foreign'][1]
 assert projected(c,sid,'IN')['offers']==[];assert projected(c,sid,'IN')['availability_status']=='unknown'
 assert projected(c,sid,'SG','fixture')['availability_status']=='available_now'
 assert projected(c,sid,'SG','missing')['offers']==[]
 r=c.get('/api/v1/series',params={'q':'Synthetic foreign','country':'SG','provider':'fixture','language':'ml','availability_status':'available_now','limit':1});assert r.status_code==200 and [x['id'] for x in r.json()['items']]==[sid]
 assert c.get('/api/v1/series',params={'q':'Synthetic foreign','country':'IN','provider':'fixture'}).json()['items']==[]


def test_future_start_and_explicit_end_boundary(scope,seeded):
 c,ids=scope;db=seeded['db'];sid=ids['available_now'][1];sub=db.query(SeriesSubject).filter_by(tv_show_id=sid).one();o=db.query(SeriesOffer).filter_by(subject_id=sub.id).one();now=datetime.now(timezone.utc)
 o.effective_start=now+timedelta(days=2);db.commit();assert projected(c,sid)['availability_status']=='coming_soon'
 o.effective_start=now-timedelta(days=2);o.effective_end=now;db.commit();assert projected(c,sid)['availability_status']=='expired'
 from app.services.series_projection import offer_status
 query=db.query(offer_status(now)).select_from(SeriesOffer).join(OttPlatform,OttPlatform.id==SeriesOffer.provider_id).join(SeriesOfferDecision,SeriesOfferDecision.id==SeriesOffer.decision_id).join(SeriesAvailabilityObservation,SeriesAvailabilityObservation.id==SeriesOfferDecision.observation_id).filter(SeriesOffer.id==o.id)
 assert query.scalar()=='expired'


def test_duplicate_history_and_offer_uniqueness_do_not_create_presence(scope,seeded):
 c,ids=scope;db=seeded['db'];sid=ids['expired'][1];subject=db.query(SeriesSubject).filter_by(tv_show_id=sid).one();o=db.query(SeriesOffer).filter_by(subject_id=subject.id).one();d=db.get(SeriesOfferDecision,o.decision_id);a=db.get(SeriesAvailabilityObservation,d.observation_id)
 db.add(SeriesAvailabilityObservation(subject_id=a.subject_id,provider_id=a.provider_id,country=a.country,offer_type=a.offer_type,state='PRESENT',observed_at=a.observed_at,source_assertion_id=a.source_assertion_id,source_scope='SERIES',complete=True,idempotency_key='unselected-duplicate'));db.commit()
 assert projected(c,sid)['availability_status']=='expired'
 with pytest.raises(IntegrityError):
  with db.begin_nested():
   db.add(SeriesOffer(subject_id=o.subject_id,provider_id=o.provider_id,country=o.country,offer_type=o.offer_type,state='PRESENT',first_observed_at=o.first_observed_at,last_observed_at=o.last_observed_at,checked_at=o.checked_at,decision_id=o.decision_id));db.flush()
 assert projected(c,sid)['availability_status']=='expired'


def test_conflicting_offer_types_are_unknown_not_arbitrary_first(scope,seeded):
 c,ids=scope;db=seeded['db'];sid=ids['available_now'][1];subject=db.query(SeriesSubject).filter_by(tv_show_id=sid).one();o=db.query(SeriesOffer).filter_by(subject_id=subject.id).one();now=datetime.now(timezone.utc)-timedelta(days=1)
 a=SeriesAvailabilityObservation(subject_id=subject.id,provider_id=o.provider_id,country='IN',offer_type='RENT',state='PRESENT',observed_at=now,source_assertion_id=seeded['assertion'].id,source_scope='SERIES',complete=False,idempotency_key='incomplete-rent');db.add(a);db.flush();d=SeriesOfferDecision(observation_id=a.id,decision='ACCEPT',policy_version='synthetic',reason='Synthetic');db.add(d);db.flush();db.add(SeriesOffer(subject_id=subject.id,provider_id=o.provider_id,country='IN',offer_type='RENT',state='PRESENT',first_observed_at=now,last_observed_at=now,checked_at=now,decision_id=d.id));db.commit()
 assert projected(c,sid)['availability_status']=='unknown'
 assert sid not in {x['id'] for x in c.get('/api/v1/series',params={'provider':'fixture'}).json()['items']}


def test_calendar_events_are_schedules_not_current_offer_claims(scope,seeded):
 c,ids=scope;db=seeded['db'];sid=ids['coming_soon'][1];sub=db.query(SeriesSubject).filter_by(tv_show_id=sid).one();event=db.query(SeriesReleaseEvent).filter_by(subject_id=sub.id).one();date=f'{event.year:04}-{event.month:02}-{event.day:02}'
 r=c.get('/api/v1/series/calendar',params={'from':date,'to':date,'country':'IN','provider':'fixture','language':'ml','timezone':'UTC','event_type':'STREAMING_RELEASE'});assert r.status_code==200,r.text
 assert sid in {x['series_id'] for x in r.json()['items']};assert all(x['country']=='IN' for x in r.json()['items'])
 assert projected(c,sid)['availability_status']=='coming_soon'
 assert sid not in {x['id'] for x in c.get('/api/v1/series',params={'provider':'fixture'}).json()['items']}
 assert c.get('/api/v1/series/calendar',params={'from':date,'to':date,'country':'SG','provider':'fixture','event_type':'STREAMING_RELEASE'}).json()['items']==[]
 event.precision='UNKNOWN';event.year=event.month=event.day=None;db.commit();assert projected(c,sid)['availability_status']=='unknown'


def test_projection_cursors_stable_and_scope_bound(scope):
 c,ids=scope;base={'country':'IN','provider':'fixture','availability_status':'unknown','limit':1};r=c.get('/api/v1/series',params=base);seen=[]
 while True:
  assert r.status_code==200,r.text;body=r.json();seen += [x['id'] for x in body['items']];token=body['next_cursor']
  if not token:break
  for changed in [{'country':'SG'},{'provider':'other'},{'language':'en'},{'availability_status':'expired'}]:assert c.get('/api/v1/series',params={**base,**changed,'cursor':token}).status_code==422
  r=c.get('/api/v1/series',params={**base,'cursor':token})
 assert len(seen)==len(set(seen))
 assert ids['expired'][1] not in seen and ids['conflict'][1] in seen

@pytest.mark.parametrize('level',['season','episode'])
def test_hierarchy_availability_never_inherits_series_or_other_scope(scope,seeded,level):
 c,ids=scope;db=seeded['db'];show=seeded['show'];subject=seeded['episode_subject'] if level=='episode' else db.query(SeriesSubject).filter_by(season_id=seeded['episode'].season_id).one();provider=seeded['provider'];now=datetime.now(timezone.utc)-timedelta(days=1)
 params={'country':'IN','season_number':0,**({'episode_number':1} if level=='episode' else {})}
 assert c.get(f'/api/v1/series/{show.id}/availability',params=params).json()['availability_status']=='unknown'
 a=SeriesAvailabilityObservation(subject_id=subject.id,provider_id=provider.id,country='IN',offer_type='SUBSCRIPTION',state='PRESENT',observed_at=now,source_assertion_id=seeded['episode_assertion'].id if level=='episode' else seeded['assertion'].id,source_scope=level.upper(),complete=True,idempotency_key='child-scope');db.add(a);db.flush();d=SeriesOfferDecision(observation_id=a.id,decision='ACCEPT',policy_version='synthetic',reason='Synthetic');db.add(d);db.flush();db.add(SeriesOffer(subject_id=subject.id,provider_id=provider.id,country='IN',offer_type='SUBSCRIPTION',state='PRESENT',first_observed_at=now,last_observed_at=now,checked_at=now,effective_end=now,decision_id=d.id));db.commit()
 assert c.get(f'/api/v1/series/{show.id}/availability',params=params).json()['availability_status']=='expired'
 assert projected(c,show.id)['availability_status']=='unknown'
 assert c.get(f'/api/v1/series/{show.id}/availability',params={**params,'country':'SG'}).json()['offers']==[]
 if level=='episode':assert c.get(f'/api/v1/series/{show.id}/seasons/0/episodes/1').json()['availability']['availability_status']=='expired'


def test_provider_only_cursor_has_projection_version_and_snapshot(scope,seeded):
 import base64
 from app.repositories.series_repository import binding_for,cursor_encode
 c,ids=scope;db=seeded['db'];subject=db.query(SeriesSubject).filter_by(tv_show_id=ids['expired'][1]).one();o=db.query(SeriesOffer).filter_by(subject_id=subject.id).one();o.effective_end=None;db.commit()
 base={'country':'IN','provider':'fixture','limit':1};first=c.get('/api/v1/series',params=base).json();token=first['next_cursor'];assert token
 body=json.loads(base64.urlsafe_b64decode(token+'='*(-len(token)%4)));assert len(body['key'])==3
 assert c.get('/api/v1/series',params={**base,'cursor':token}).status_code==200
 old={'q':'','country':'IN','language':None,'genre':None,'provider':'fixture','distribution':None,'classification':None,'status':None,'year':None,'sort':'relevance'}
 old_token=cursor_encode(body['key'][:2],binding_for(old));assert c.get('/api/v1/series',params={**base,'cursor':old_token}).status_code==422


def test_foreign_and_other_provider_conflicts_do_not_taint_scoped_provider(scope,seeded):
 c,ids=scope;db=seeded['db'];sid=ids['available_now'][1];sub=db.query(SeriesSubject).filter_by(tv_show_id=sid).one();other=OttPlatform(name='Other scoped provider',slug='other-scoped');db.add(other);db.flush();now=datetime.now(timezone.utc)-timedelta(days=1)
 for country,pid in [('SG',seeded['provider'].id),('IN',other.id)]:
  a=SeriesAvailabilityObservation(subject_id=sub.id,provider_id=pid,country=country,offer_type='RENT',state='PRESENT',observed_at=now,source_assertion_id=seeded['assertion'].id,source_scope='SERIES',complete=False,idempotency_key=f'other-scope:{country}');db.add(a);db.flush();d=SeriesOfferDecision(observation_id=a.id,decision='REJECT',policy_version='synthetic',reason='Synthetic');db.add(d);db.flush();db.add(SeriesOffer(subject_id=sub.id,provider_id=pid,country=country,offer_type='RENT',state='PRESENT',first_observed_at=now,last_observed_at=now,checked_at=now,decision_id=d.id))
 db.commit();assert projected(c,sid,'IN','fixture')['availability_status']=='available_now'
 assert sid in {x['id'] for x in c.get('/api/v1/series',params={'provider':'fixture','country':'IN'}).json()['items']}
 assert projected(c,sid,'IN')['availability_status']=='unknown'
 assert projected(c,sid,'SG','fixture')['availability_status']=='unknown'
