"""Qualification of local-only undated repair lane; no production execution."""
import importlib.util
from pathlib import Path
from types import SimpleNamespace
import pytest
from app.models.movie import Movie
from app.models.movie_metadata import ExternalId,MovieRating
from app.models.ott_availability import OttAvailability

path=Path(__file__).resolve().parents[1]/'ops/texla-repair-20261017/undated_existing_candidate.py'
spec=importlib.util.spec_from_file_location('texla_candidate',path)
candidate=importlib.util.module_from_spec(spec);spec.loader.exec_module(candidate)

def setup(database):
    m=Movie(id=47999,tmdb_id=1642924,title='Texla',poster_path='/verified.jpg',overview='Verified text')
    database.add(m);database.commit()
    p={'id':1642924,'title':'Texla','original_title':'டெக்ஸ்லா','original_language':'ta','release_date':'','external_ids':{'imdb_id':'tt40240465'},'poster_path':'/different.jpg','overview':'Provider text'}
    return m,p

def test_undated_existing_repair_preserves_metadata_and_identity(database):
    m,p=setup(database)
    client=SimpleNamespace(get=lambda *a,**kw:p)
    out=candidate.repair_existing_identity(database,client=client,dry_run=False)
    database.commit()
    assert out['status']=='COMPLETE' and m.original_language=='ta' and m.original_title=='டெக்ஸ்லா'
    assert m.id==47999 and m.tmdb_id==1642924 and m.release_date is None
    assert m.poster_path=='/verified.jpg' and m.overview=='Verified text'
    assert database.query(ExternalId).filter_by(movie_id=47999).count()==1
    assert database.query(MovieRating).filter_by(movie_id=47999).count()==0
    assert database.query(OttAvailability).filter_by(movie_id=47999).count()==0
    assert candidate.repair_existing_identity(database,client=client,dry_run=False)['decisions']==[]

def test_default_dry_run_has_no_writes(database):
    m,p=setup(database)
    out=candidate.repair_existing_identity(database,client=SimpleNamespace(get=lambda *a,**kw:p))
    database.commit()
    assert out['decisions'][0]['status']=='WOULD_REPAIR' and m.original_language is None
    assert database.query(ExternalId).filter_by(movie_id=47999).count()==0

@pytest.mark.parametrize('conflict',['id','language','title','imdb','owner','adult','video'])
def test_identity_conflicts_stop_without_changes(database,conflict):
    m,p=setup(database)
    if conflict=='id':p['id']=1
    if conflict=='language':p['original_language']='en'
    if conflict=='title':p['title']='Unrelated'
    if conflict=='imdb':p['external_ids']['imdb_id']='invalid'
    if conflict=='owner':
        other=database.query(Movie).filter(Movie.id!=47999).first()
        database.add(ExternalId(movie_id=other.id,provider='imdb',external_id='tt40240465'));database.commit()
    if conflict in ('adult','video'):p[conflict]=True
    out=candidate.repair_existing_identity(database,client=SimpleNamespace(get=lambda *a,**kw:p),dry_run=False)
    assert out['status']=='STOPPED' and m.original_language is None
    assert database.query(ExternalId).filter_by(movie_id=47999).count()==0

def test_query_and_request_budget_is_capped(database):
    setup(database)
    for ident in range(48000,48015):database.add(Movie(id=ident,tmdb_id=ident,title='Stub'))
    database.commit();calls=[]
    def get(endpoint,**params):
        calls.append(endpoint);ident=int(endpoint.rsplit('/',1)[-1])
        return {'id':ident,'title':'Texla' if ident==1642924 else 'Stub','original_title':'Original','original_language':'ta'}
    out=candidate.repair_existing_identity(database,client=SimpleNamespace(get=get),maximum=100)
    assert out['status']=='COMPLETE' and len(calls)==10 and len(out['decisions'])==10
