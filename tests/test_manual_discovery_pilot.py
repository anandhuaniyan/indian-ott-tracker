"""Manual pilot qualification: synthetic SQLite and fake providers only."""
from uuid import uuid4
from types import SimpleNamespace
import pytest
from app.services import manual_discovery_pilot as service
from app.models.movie import Movie
from app.models.movie_metadata import ExternalId
from app.models.operations import OperationState


def seed(db,lang=None):
    db.add_all([Movie(id=900001,tmdb_id=1900001,title='Pilot',original_language=lang,poster_path='/keep.jpg'),Movie(id=900002,tmdb_id=1900002,title='Outside')]);db.commit()
    calls=[]
    def get(endpoint,**kw):
        calls.append(endpoint)
        if endpoint.startswith('/find/'):return {'movie_results':[{'id':1900001}]}
        return {'id':1900001,'title':'Pilot','original_title':'Verified Tamil','original_language':'ta','runtime':100,'external_ids':{'imdb_id':'tt8900001'}}
    return SimpleNamespace(get=get),calls

def run(db,client,**kw):
    return service.run_manual_pilot(db,client=client,movie_ids=kw.pop('movie_ids',[900001]),run_id=kw.pop('run_id',str(uuid4())),**kw)

@pytest.mark.parametrize('ids',[[900001,900001],list(range(1,12)),[True],['900001'],[0],None])
def test_reject_bad_allowlists(database,ids):
    with pytest.raises(ValueError):run(database,None,movie_ids=ids)

def test_empty_is_noop(database):
    assert run(database,None,movie_ids=[],dry_run=False)['status']=='NOOP'
    assert database.query(OperationState).filter(OperationState.name.like('movies.manual_pilot:%')).count()==0

def test_allowlist_only_and_undated_safety(database):
    c,calls=seed(database);out=run(database,c,dry_run=False)
    assert out['status']=='COMPLETE' and [x['movie_id'] for x in out['decisions']]==[900001]
    assert calls==['/movie/1900001','/find/tt8900001']
    assert database.get(Movie,900002).original_language is None
    m=database.get(Movie,900001);assert m.release_date is None and m.poster_path=='/keep.jpg'

@pytest.mark.parametrize('language',['en','te','hi'])
def test_known_non_tamil_excluded_before_http(database,language):
    c,calls=seed(database,language);assert run(database,c)['status']=='STOPPED';assert not calls

def test_unknown_language_not_guessed(database):
    c,_=seed(database);orig=c.get
    def get(endpoint,**kw):
        p=orig(endpoint,**kw)
        if endpoint.startswith('/movie/'):p['original_language']='te'
        return p
    c.get=get
    assert run(database,c,dry_run=False)['status']=='STOPPED'
    assert database.get(Movie,900001).original_language is None
    assert database.query(ExternalId).filter_by(movie_id=900001).count()==0

def test_missing_id_rejects_whole_batch(database):
    c,calls=seed(database);assert run(database,c,movie_ids=[900001,999999])['status']=='STOPPED';assert not calls

def test_dry_run_no_journal_or_identity_write(database):
    c,_=seed(database);assert run(database,c)['status']=='COMPLETE'
    assert database.get(Movie,900001).original_language is None
    assert database.query(OperationState).filter(OperationState.name.like('movies.manual_pilot:%')).count()==0

def test_imdb_duplicate_owner_rollback(database):
    c,_=seed(database);database.add(ExternalId(movie_id=900002,provider='IMDb',external_id='tt8900001'));database.commit()
    assert run(database,c,dry_run=False)['status']=='STOPPED'
    assert database.get(Movie,900001).original_language is None

def test_existing_imdb_not_duplicated_and_replay_noop(database):
    c,_=seed(database);database.add(ExternalId(movie_id=900001,provider='imdb',external_id='tt8900001'));database.commit()
    ident=str(uuid4());assert run(database,c,run_id=ident,dry_run=False)['status']=='COMPLETE'
    database.rollback();assert run(database,c,run_id=ident,dry_run=False)['status']=='ALREADY_RECORDED'
    assert database.query(ExternalId).filter_by(movie_id=900001).count()==1

def test_complete_movie_noop(database):
    c,calls=seed(database,'ta');m=database.get(Movie,900001);m.original_title='Verified Tamil';database.add(ExternalId(movie_id=900001,provider='imdb',external_id='tt8900001'));database.commit()
    assert run(database,c,dry_run=False)['status']=='NOOP';assert not calls

def test_separate_app_and_queue_never_normal_schedule():
    from app.workers.manual_discovery_pilot import pilot_app,TASK,QUEUE,manual_discovery_pilot
    from app.workers.celery_app import celery_app
    celery_app.loader.import_default_modules()
    assert not pilot_app.conf.beat_schedule and not pilot_app.conf.task_create_missing_queues
    assert TASK not in celery_app.tasks
    assert all(x['task']!=TASK for x in celery_app.conf.beat_schedule.values())
    assert celery_app.conf.beat_schedule['metadata-enrichment']['task']=='tmdb.metadata_enrichment'
    assert pilot_app.conf.task_routes[TASK]['queue']==QUEUE
    assert manual_discovery_pilot(movie_ids=[],run_id=str(uuid4()))['status']=='REJECTED_EXECUTION_PATH'

def test_imdb_only_repair_preserves_existing_fields(database):
    c,_=seed(database,'ta');m=database.get(Movie,900001);m.original_title='Keep original';database.commit()
    out=run(database,c,dry_run=False)
    assert out['decisions'][0]['fields']=={} and out['decisions'][0]['imdb_insert']
    assert database.get(Movie,900001).original_title=='Keep original'


def test_all_requested_ids_must_pass_provider_scope(database):
    c,_=seed(database);orig=c.get
    def get(endpoint,**kw):
        if endpoint=='/movie/1900002':return {'id':1900002,'title':'Outside','original_title':'Other','original_language':'te'}
        return orig(endpoint,**kw)
    c.get=get
    assert run(database,c,movie_ids=[900001,900002],dry_run=False)['status']=='STOPPED'
    assert database.get(Movie,900001).original_language is None
    assert database.query(ExternalId).filter_by(movie_id=900001).count()==0


def test_reused_run_uuid_cannot_change_scope(database):
    c,_=seed(database);uid=str(uuid4());assert run(database,c,run_id=uid,dry_run=False)['status']=='COMPLETE'
    state=database.query(OperationState).filter_by(name='movies.manual_pilot:'+uid).one();before=dict(state.details);database.rollback()
    assert run(database,c,run_id=uid,movie_ids=[900002],dry_run=False)['status']=='STOPPED'
    assert database.query(OperationState).filter_by(name='movies.manual_pilot:'+uid).one().details==before

@pytest.mark.parametrize('enabled,routing,expected',[('false','ott.manual-discovery-pilot','DISABLED'),('true','celery','REJECTED_EXECUTION_PATH')])
def test_task_gate_no_session(database,monkeypatch,enabled,routing,expected):
    from app.workers import manual_discovery_pilot as worker
    monkeypatch.setenv('OTT_MANUAL_DISCOVERY_PILOT_ENABLED',enabled)
    monkeypatch.setattr(worker,'SessionLocal',lambda:pytest.fail('must not open DB'))
    task=worker.manual_discovery_pilot
    task.push_request(called_directly=False,is_eager=False,delivery_info={'routing_key':routing})
    try:assert task.run(movie_ids=[900001],run_id=str(uuid4()))['status']==expected
    finally:task.pop_request()


def test_ten_movie_request_budget(database):
    for i in range(10):database.add(Movie(id=910000+i,tmdb_id=1910000+i,title='Budget'))
    database.commit();calls=[]
    def get(endpoint,**kw):
        calls.append(endpoint)
        if endpoint.startswith('/find/'):return {'movie_results':[{'id':int(endpoint.split('/')[-1][2:])-7000000}]}
        ident=int(endpoint.split('/')[-1]);return {'id':ident,'title':'Budget','original_title':'Original','original_language':'ta','external_ids':{'imdb_id':'tt'+str(ident+7000000)}}
    out=run(database,SimpleNamespace(get=get),movie_ids=list(range(910000,910010)))
    assert len(out['decisions'])==10 and len(calls)==20
