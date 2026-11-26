"""Synthetic SQLite calendar original-language contracts; no migrations/network."""
import pytest
from test_series_phase2 import series_db, seeded, client
from test_series_phase40 import events, BASE
from app.models.tv_show import TVShow
from app.models.language import Language
from app.models.series import SeriesSubject, SeriesSeason, SeriesEpisode, SeriesReleaseEvent

@pytest.fixture
def language_events(events,seeded):
 db=seeded['db'];pid=events[1];seeded['show'].original_language='ml'
 # Spoken Tamil must not turn this Malayalam original into a Tamil result.
 spoken=Language(iso_639_1='ta',english_name='Tamil');db.add(spoken);seeded['show'].languages.append(spoken)
 samples=[('ta','IN',pid),('te','IN',pid),('hi','IN',pid),('kn','IN',pid),(' ENG ','SG',pid),('de','IN',events[2]),('yue','IN',pid),('zh','IN',pid)]
 all_ids={}
 for i,(code,country,provider) in enumerate(samples):
  show=TVShow(tmdb_id=94100+i,name=f'Synthetic {code}',original_language=code,adult=False);db.add(show);db.flush()
  from app.models.series import SeriesContentPolicy
  db.add(SeriesContentPolicy(tv_show_id=show.id,visibility='PUBLIC'))
  season=SeriesSeason(tv_show_id=show.id,season_number=1,name='Synthetic',visibility='PUBLIC');db.add(season);db.flush()
  ep=SeriesEpisode(season_id=season.id,episode_number=1,name='Synthetic episode',visibility='PUBLIC');db.add(ep);db.flush()
  subjects=[SeriesSubject(tv_show_id=show.id),SeriesSubject(season_id=season.id),SeriesSubject(episode_id=ep.id)];db.add_all(subjects);db.flush()
  all_ids[code]=[]
  for n,subject in enumerate(subjects):
   e=SeriesReleaseEvent(subject_id=subject.id,event_key=f'phase41:{i}:{n}',kind='STREAMING_RELEASE',country=country,provider_id=provider,year=2026,month=12,day=30,precision='DAY',state='CONFIRMED',accepted_assertion_id=seeded['assertion'].id);db.add(e);db.flush();all_ids[code].append(e.id)
 # Hidden-only language cannot enter options or become a supported filter.
 seeded['hidden'].original_language='xx';db.commit();return events,all_ids

def get(client,**changes):return client.get('/api/v1/series/calendar',params={**BASE,**changes})

@pytest.mark.parametrize('language,country,count',[('ml','IN',2),('ta','IN',2),('te','IN',2),('en','SG',2),('en','IN',0)])
def test_combined_scope(client,language_events,language,country,count):
 r=get(client,language=language,country=country);assert r.status_code==200
 assert len(r.json()['items'])==count
 assert all(e['country']==country and e['provider_id']==language_events[0][1] for e in r.json()['items'])

@pytest.mark.parametrize('language',['',' ','ml'])
def test_missing_and_valid_language(client,language_events,language):assert get(client,language=language).status_code==200

@pytest.mark.parametrize('language',['zz','xx','indian','malayalam','en-US','m','1','<script>','x'*21])
def test_invalid_or_unavailable_language(client,language_events,language):assert get(client,language=language).status_code==422

def test_normalized_alias_cursor_equivalence(client,language_events):
 first=get(client,language=' ENG ',country='SG',limit=1).json();cursor=first['next_cursor'];assert cursor
 second=get(client,language='en',country='SG',limit=1,cursor=cursor);assert second.status_code==200
 assert second.json()['items'][0]['id']!=first['items'][0]['id']

def test_language_catalogue_dynamic_deduplicated_and_private_safe(client,language_events,seeded):
 before=seeded['db'].query(Language).count();r=client.get('/api/v1/series/calendar/languages');assert r.status_code==200
 rows=r.json()['items'];codes=[l['code'] for l in rows]
 assert codes[:6]==['ml','ta','te','hi','kn','en'];assert {'de','yue','zh'}.issubset(codes);assert 'xx' not in codes
 assert len(codes)==len(set(codes));assert 'eng' not in codes;assert seeded['db'].query(Language).count()==before

def test_hierarchy_language_filter_precedes_pagination(client,language_events):
 ids=[];cursor=None
 while True:
  r=get(client,language='ta',limit=1,**({'cursor':cursor} if cursor else {}));assert r.status_code==200
  ids += [e['id'] for e in r.json()['items']];cursor=r.json()['next_cursor']
  if not cursor:break
 assert ids==sorted(language_events[1]['ta']);assert len(ids)==len(set(ids))==3

@pytest.mark.parametrize('changed',[{'language':'ta'},{'country':'SG'},{'provider':'other'},{'from':'2026-12-29'},{'timezone':'UTC'}])
def test_complete_cursor_binding(client,language_events,changed):
 cursor=get(client,language='ml',limit=1).json()['next_cursor'];assert cursor
 assert get(client,**{'language':'ml','cursor':cursor,**changed}).status_code==422

@pytest.mark.parametrize('cursor',['not-a-cursor','e30','!!!!'])
def test_tampered_cursor(client,language_events,cursor):assert get(client,language='ml',cursor=cursor).status_code==422

def test_omission_backward_compatible_and_all_provider_scope(client,language_events):
 assert len(get(client,limit=50).json()['items'])>len(get(client,language='ml',limit=50).json()['items'])
 params={k:v for k,v in BASE.items() if k!='provider'};params.update(language='de',limit=50)
 r=client.get('/api/v1/series/calendar',params=params);assert r.status_code==200 and len(r.json()['items'])==3

def test_spoken_language_does_not_substitute_for_original(client,language_events):
 rows=get(client,language='ta',limit=50).json()['items'];assert {e['id'] for e in rows}==set(language_events[1]['ta'])

def test_chinese_variants_are_not_conflated(client,language_events):
 yue=get(client,language='yue',limit=50).json()['items'];zh=get(client,language='zh',limit=50).json()['items']
 assert {e['id'] for e in yue}.isdisjoint({e['id'] for e in zh})

def test_all_countries_is_explicit_and_bound_to_cursor(client,language_events):
 r=get(client,language='en',country='ALL',limit=1);assert r.status_code==200
 assert r.json()['items'][0]['country']=='SG'
 assert get(client,language='en',country='IN').json()['items']==[]
 assert get(client,language='en',country='SG',cursor=r.json()['next_cursor']).status_code==422
 params={k:v for k,v in BASE.items() if k!='provider'};params.update(country='ALL',language='hi',limit=50)
 r=client.get('/api/v1/series/calendar',params=params);assert r.status_code==200 and len(r.json()['items'])==3
 assert {e['country'] for e in r.json()['items']}=={'IN'}

@pytest.mark.parametrize('field,value',[('binding','wrong-scope'),('v',99),('key',['invalid-date',1]),('key',['2026-12-30','wrong-id'])])
def test_structured_cursor_tampering(client,language_events,field,value):
 import base64,json
 token=get(client,language='ml',limit=1).json()['next_cursor']
 data=json.loads(base64.urlsafe_b64decode(token+'='*(-len(token)%4)));data[field]=value
 forged=base64.urlsafe_b64encode(json.dumps(data).encode()).decode().rstrip('=')
 assert get(client,language='ml',cursor=forged).status_code==422
