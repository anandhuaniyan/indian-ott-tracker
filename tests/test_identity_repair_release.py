"""Release overlay qualification, SQLite/fake-provider only."""
import importlib.util,sys,ast
from pathlib import Path
from datetime import datetime,timedelta,timezone
from types import SimpleNamespace
import pytest
from app.models.movie import Movie
from app.models.movie_metadata import ExternalId,MovieRating
from app.models.ott_availability import OttAvailability
from app.models.operations import OperationState

ROOT=Path(__file__).resolve().parents[1]/'ops/discovery-release-20261017/candidate'
spec=importlib.util.spec_from_file_location('app.services.identity_repair',ROOT/'app/services/identity_repair.py')
release=importlib.util.module_from_spec(spec);sys.modules[spec.name]=release;spec.loader.exec_module(release)

def setup(db,count=1):
    for i in range(count):db.add(Movie(id=900001+i,tmdb_id=1900001+i,title='Undated QA',poster_path='/verified.jpg',overview='Verified overview'))
    db.commit()
    def get(endpoint,**params):
        if endpoint.startswith('/find/'):
            imdb=endpoint.split('/')[-1];return {'movie_results':[{'id':int(imdb[2:])-7000000}]}
        ident=int(endpoint.split('/')[-1]);return {'id':ident,'title':'Undated QA','original_title':'Verified Original','original_language':'ta','release_date':'','external_ids':{'imdb_id':'tt'+str(ident+7000000)},'runtime':0}
    return SimpleNamespace(get=get)

def test_commit_keeps_verified_metadata_and_unknown_dates(database):
    client=setup(database)
    out=release.run_identity_repair(database,client=client,dry_run=False)
    assert out['status']=='COMPLETE'
    assert out['decisions'][0]['before']=={'original_language':None,'original_title':None}
    assert out['decisions'][0]['inserted_external_id'] is not None
    m=database.get(Movie,900001)
    assert m.original_language=='ta' and m.original_title=='Verified Original'
    assert m.poster_path=='/verified.jpg' and m.overview=='Verified overview' and m.release_date is None
    assert database.query(MovieRating).filter_by(movie_id=m.id).count()==0
    assert database.query(OttAvailability).filter_by(movie_id=m.id).count()==0
    assert database.query(ExternalId).filter_by(movie_id=m.id).count()==1

def test_dry_run_leaves_checkpoint_and_metadata_untouched(database):
    client=setup(database)
    assert release.run_identity_repair(database,client=client)['status']=='COMPLETE'
    assert database.get(Movie,900001).original_language is None
    assert database.query(OperationState).filter(OperationState.name.like('movies.identity_repair:%')).count()==0
    assert database.query(ExternalId).filter_by(movie_id=900001).count()==0

def test_later_conflict_rolls_back_entire_batch_and_cools_down(database):
    client=setup(database,2);original=client.get
    def conflict(endpoint,**params):
        p=original(endpoint,**params)
        if endpoint=='/movie/1900002':p['external_ids']['imdb_id']='tt8900001'
        return p
    # Reverse identity agrees only with first movie; second aborts before writes.
    client.get=conflict
    out=release.run_identity_repair(database,client=client,dry_run=False)
    assert out['status']=='STOPPED'
    assert database.query(ExternalId).filter(ExternalId.movie_id>=900001).count()==0
    assert all(x.original_language is None for x in database.query(Movie).filter(Movie.id>=900001))
    database.rollback()
    assert release.run_identity_repair(database,client=client,dry_run=False)['status']=='COOLDOWN'

@pytest.mark.parametrize('field,value',[('id',1),('original_language','en'),('title','Wrong'),('adult',True),('video',True),('runtime',15),('media_type','tv'),('first_air_date','2026-01-01')])
def test_identity_quality_guards(database,field,value):
    client=setup(database);original=client.get
    def get(endpoint,**params):
        p=original(endpoint,**params)
        if endpoint.startswith('/movie/'):p[field]=value
        return p
    client.get=get
    assert release.run_identity_repair(database,client=client,dry_run=False)['status']=='STOPPED'
    assert database.get(Movie,900001).original_language is None

def test_case_insensitive_imdb_conflict(database):
    client=setup(database)
    database.add(ExternalId(movie_id=1,provider='IMDb',external_id='tt8900001'));database.commit()
    assert release.run_identity_repair(database,client=client,dry_run=False)['status']=='STOPPED'
    assert database.get(Movie,900001).original_language is None

def test_hard_request_and_row_budget(database):
    client=setup(database,8);original=client.get;calls=[]
    def get(endpoint,**params):calls.append(endpoint);return original(endpoint,**params)
    client.get=get
    out=release.run_identity_repair(database,client=client,maximum=999)
    assert len(out['decisions'])==5 and len(calls)==10

def test_reverse_identity_conflict(database):
    client=setup(database);original=client.get
    client.get=lambda endpoint,**params: {'movie_results':[{'id':42}]} if endpoint.startswith('/find/') else original(endpoint,**params)
    assert release.run_identity_repair(database,client=client,dry_run=False)['status']=='STOPPED'

def test_conflicting_provider_imdb_fields(database):
    client=setup(database);original=client.get
    def get(endpoint,**params):
        p=original(endpoint,**params)
        if endpoint.startswith('/movie/'):p['imdb_id']='tt12345678'
        return p
    client.get=get
    assert release.run_identity_repair(database,client=client,dry_run=False)['status']=='STOPPED'

def test_no_lock_is_no_work(database,monkeypatch):
    from contextlib import contextmanager
    @contextmanager
    def lock(db):yield False
    monkeypatch.setattr(release,'reconciliation_lock',lock)
    assert release.run_identity_repair(database)['status']=='ALREADY_RUNNING'

def test_checkpoint_commit_happens_before_advisory_unlock(database,monkeypatch):
    from contextlib import contextmanager
    active=[];committed=[];original=database.commit
    @contextmanager
    def lock(db):active.append(True);yield True;active.pop()
    def commit():assert active;committed.append(True);original()
    client=setup(database)
    monkeypatch.setattr(release,'reconciliation_lock',lock);monkeypatch.setattr(database,'commit',commit)
    assert release.run_identity_repair(database,client=client,dry_run=False)['status']=='COMPLETE'
    assert committed and not active

def test_no_automatic_schedule_and_writes_disabled_by_dedicated_flag(monkeypatch):
    monkeypatch.delenv('OTT_IDENTITY_REPAIR_ENABLED',raising=False)
    source=(ROOT/'app/workers/tasks.py').read_text()
    node=next(n for n in ast.parse(source).body if isinstance(n,ast.FunctionDef) and n.name=='repair_missing_movie_identity')
    node.decorator_list=[]
    ns={'settings':SimpleNamespace(MOVIE_RECONCILIATION_ENABLED=True),'SessionLocal':lambda:pytest.fail('Opened DB while disabled')}
    exec(compile(ast.Module(body=[node],type_ignores=[]),'candidate-task','exec'),ns)
    assert ns[node.name](dry_run=False)=={'status':'DISABLED'}
    assert 'movies.identity_repair' not in Path('app/workers/celery_app.py').read_text()

@pytest.mark.parametrize('value',['false','1','TRUE','yes'])
def test_unapproved_flag_values_fail_closed(monkeypatch,value):
    monkeypatch.setenv('OTT_IDENTITY_REPAIR_ENABLED',value)
    node=next(n for n in ast.parse((ROOT/'app/workers/tasks.py').read_text()).body if isinstance(n,ast.FunctionDef) and n.name=='repair_missing_movie_identity')
    node.decorator_list=[]
    ns={'settings':SimpleNamespace(MOVIE_RECONCILIATION_ENABLED=True),'SessionLocal':lambda:pytest.fail('Opened disabled DB')}
    exec(compile(ast.Module(body=[node],type_ignores=[]),'candidate-task','exec'),ns)
    assert ns[node.name](dry_run=False)=={'status':'DISABLED'}
