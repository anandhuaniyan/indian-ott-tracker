import hashlib
import importlib.util
import io
from pathlib import Path
import wave
import pytest
import sqlalchemy as sa
from alembic.migration import MigrationContext
from alembic.operations import Operations
from fastapi.testclient import TestClient
from PIL import Image
from app.main import app
from app.database.connection import get_db
from app.core.session_auth import require_admin_session
from app.core.user_auth import require_user
from app.models.community_rating import User
from app.models.reader import ReaderNovel, ReaderChapter, ReaderPassage, ReaderCinematicEvent, ReaderChapterRevision, ReaderProgress
from app.services.reader import parse_manuscript, revision, passages, publish
from app.services.reader_flagship import MANUSCRIPT, import_flagship
from app.config.settings import settings

BASE='/api/v1/admin/readers-corner'
PUBLIC='/api/v1/readers-corner'

@pytest.fixture
def client(database):
    app.dependency_overrides[get_db]=lambda:database
    yield TestClient(app)
    app.dependency_overrides.clear()

@pytest.fixture
def admin(client):
    app.dependency_overrides[require_admin_session]=lambda:'reader-test-admin'
    return client

@pytest.fixture
def flagship(database):
    novel,map_=import_flagship(database);database.commit()
    return novel,map_

def published(database,flagship):
    novel,_=flagship;publish(database,novel);database.commit();return novel

def user(database,name):
    row=User(email=name+'@example.test',password_hash='test',display_name=name,is_active=True,role='USER');database.add(row);database.commit();return row

def test_original_ten_chapters_and_all_prose_are_preserved(database,flagship):
    original=parse_manuscript(MANUSCRIPT.read_text(encoding='utf-8'))
    novel,map_=flagship
    chapters=database.query(ReaderChapter).filter_by(novel_id=novel.id).order_by(ReaderChapter.position).all()
    assert len(chapters)==len(original)==10
    assert sum(len(c['passages']) for c in original)==450
    for item,ch,coverage in zip(original,chapters,map_):
        rev=revision(database,ch,True);saved=passages(database,rev)
        assert rev.title==item['title']
        assert [p.content for p in saved]==item['passages']
        assert rev.content_hash==hashlib.sha256('\n\n'.join(item['passages']).encode()).hexdigest()
        assert len(coverage['events'])==5
        assert all(e['passage_id'] in {p.stable_id for p in saved} for e in coverage['events'])
        assert all(e['type']!='jump-scare' for e in coverage['events'])

def test_admin_and_account_authorization_is_server_side(client):
    assert client.get(BASE).status_code==401
    assert client.post(BASE+'/flagship').status_code==401
    assert client.get(PUBLIC+'/me').status_code==401
    assert client.post(PUBLIC+'/me/progress',json={'novel_id':1,'chapter_id':1,'passage_id':'x'}).status_code==401

def test_drafts_hidden_and_publication_validated(admin,database,flagship):
    novel,_=flagship
    assert admin.get(PUBLIC).json()['items']==[]
    assert admin.get(PUBLIC+'/novels/the-hollow-crown').status_code==404
    assert admin.post(f'{BASE}/novels/{novel.id}/publication/publish').status_code==200
    data=admin.get(PUBLIC+'/novels/the-hollow-crown').json()
    assert data['chapter_count']==10
    assert admin.post(f'{BASE}/novels/{novel.id}/publication/unpublish').status_code==200
    assert admin.get(PUBLIC+'/novels/the-hollow-crown').status_code==404

def test_edits_do_not_change_published_metadata_or_prose(admin,database,flagship):
    novel=published(database,flagship)
    metadata=admin.get(f'{BASE}/novels/{novel.id}').json()
    chapter=admin.get(f'{BASE}/novels/{novel.id}/chapters/{metadata["chapters"][0]["id"]}').json()
    ids=[p['id'] for p in chapter['passages']]
    body={k:metadata[k] for k in ['title','slug','author','description','genres','completed','featured','cover_asset_id']};body['title']='Secret draft title'
    assert admin.put(f'{BASE}/novels/{novel.id}',json=body).status_code==200
    assert admin.get(PUBLIC+'?q=Secret').json()['items']==[]
    assert admin.get(PUBLIC+'?q=Hollow&genre=Fantasy').json()['total']==1
    texts=['New draft opening.']+[p['content'] for p in chapter['passages']]
    result=admin.put(f'{BASE}/novels/{novel.id}/chapters/{chapter["id"]}',json={'title':'Draft chapter','passages':texts,'atmosphere':chapter['atmosphere'],'expected_version':chapter['version']})
    assert result.status_code==200
    saved=result.json();assert [p['id'] for p in saved['passages'][1:]]==ids
    public=admin.get(f'{PUBLIC}/novels/{novel.slug}/chapters/{chapter["id"]}').json()
    assert public['passages']==chapter['passages'] and public['title']==chapter['title']
    conflict=admin.put(f'{BASE}/novels/{novel.id}/chapters/{chapter["id"]}',json={'title':'Other','passages':texts,'expected_version':chapter['version']})
    assert conflict.status_code==409

def test_reordering_drafts_keeps_public_order_until_publish(admin,database,flagship):
    novel=published(database,flagship);original=admin.get(PUBLIC+'/novels/the-hollow-crown').json()['chapters'];ids=[c['id'] for c in original]
    assert admin.put(f'{BASE}/novels/{novel.id}/order',json={'chapter_ids':list(reversed(ids))}).status_code==200
    assert [c['id'] for c in admin.get(PUBLIC+'/novels/the-hollow-crown').json()['chapters']]==ids
    assert admin.get(f'{PUBLIC}/novels/the-hollow-crown/chapters/{ids[0]}').json()['position']==1
    assert admin.put(f'{BASE}/novels/{novel.id}/order',json={'chapter_ids':[ids[0]]*10}).status_code==422

def test_import_pipeline_preserves_ids_and_rejects_invalid_counts(admin,database,flagship):
    novel,_=flagship;chap=database.query(ReaderChapter).filter_by(novel_id=novel.id,position=1).one();before=passages(database,revision(database,chap,True))[0].stable_id
    source=MANUSCRIPT.read_text(encoding='utf-8')
    assert admin.post(f'{BASE}/novels/{novel.id}/import',json={'manuscript':source}).status_code==409
    assert admin.post(f'{BASE}/novels/{novel.id}/import',json={'manuscript':source,'replace_drafts':True}).status_code==200
    assert passages(database,revision(database,chap,True))[0].stable_id==before
    assert admin.post(f'{BASE}/novels/{novel.id}/import',json={'manuscript':'# CHAPTER ONE\n## One\n\nOnly one.','replace_drafts':True}).status_code==422
    assert admin.post(f'{BASE}/novels/{novel.id}/import',json={'manuscript':'No chapter headers.'}).status_code==422

def test_event_validation_and_draft_isolation(admin,database,flagship):
    novel=published(database,flagship);ch=database.query(ReaderChapter).filter_by(novel_id=novel.id,position=1).one();before=admin.get(f'{PUBLIC}/novels/{novel.slug}/chapters/{ch.id}').json()
    url=f'{BASE}/novels/{novel.id}/chapters/{ch.id}/events'
    assert admin.put(url,json={'expected_version':ch.draft_version,'events':[{'passage_id':'foreign','type':'reveal'}]}).status_code==422
    assert admin.put(url,json={'expected_version':ch.draft_version,'events':[{'passage_id':before['passages'][1]['id'],'type':'reveal','intensity':9}]}).status_code==422
    result=admin.put(url,json={'expected_version':ch.draft_version,'events':[{'passage_id':before['passages'][1]['id'],'type':'reveal','sound':'whisper'}]})
    assert result.status_code==200
    assert len(result.json()['events'])==1
    assert admin.get(f'{PUBLIC}/novels/{novel.slug}/chapters/{ch.id}').json()['events']==before['events']

def test_private_progress_bookmarks_preferences_and_ownership(client,database,flagship):
    novel=published(database,flagship);ch=database.query(ReaderChapter).filter_by(novel_id=novel.id,position=1).one();pid=passages(database,revision(database,ch))[0].stable_id
    first,second=user(database,'first'),user(database,'second');app.dependency_overrides[require_user]=lambda:first
    location={'novel_id':novel.id,'chapter_id':ch.id,'passage_id':pid}
    assert client.post(PUBLIC+'/me/progress',json=location).status_code==200
    bad={**location,'passage_id':'not-a-passage'};assert client.post(PUBLIC+'/me/progress',json=bad).status_code==422
    mark=client.post(PUBLIC+'/me/bookmarks',json=location).json();assert client.post(PUBLIC+'/me/bookmarks',json=location).json()['id']==mark['id']
    assert client.post(PUBLIC+'/me/preferences',json={'theme':'light','fontSize':22}).status_code==200
    state=client.get(PUBLIC+'/me');assert state.headers['cache-control']=='no-store, private'
    assert len(state.json()['progress'])==1 and state.json()['preferences']['theme']=='light'
    app.dependency_overrides[require_user]=lambda:second
    assert client.get(PUBLIC+'/me').json()['progress']==[]
    assert client.delete(PUBLIC+'/me/bookmarks/'+str(mark['id'])).status_code==404

def test_csrf_rejected_for_existing_admin_and_user(admin,database):
    assert admin.post(BASE+'/flagship',headers={'Origin':'https://evil.invalid'}).status_code==403
    row=user(database,'secure');app.dependency_overrides[require_user]=lambda:row
    assert admin.post(PUBLIC+'/me/preferences',json={},headers={'Origin':'https://evil.invalid'}).status_code==403

def test_uploads_stay_private_until_referenced_by_publication(admin,database,flagship,tmp_path,monkeypatch):
    monkeypatch.setattr(settings,'REPORT_ISSUE_UPLOAD_ROOT',str(tmp_path/'private'/'reports'))
    novel,_=flagship;image=io.BytesIO();Image.new('RGB',(20,30)).save(image,format='PNG')
    result=admin.post(f'{BASE}/novels/{novel.id}/assets',files={'file':('../unsafe.png',image.getvalue(),'image/png')},data={'license':'Original','usage':'Cover'})
    assert result.status_code==201;aid=result.json()['id']
    assert admin.get(f'{PUBLIC}/assets/{aid}').status_code==404
    assert admin.get(f'{BASE}/assets/{aid}').status_code==200
    metadata=admin.get(f'{BASE}/novels/{novel.id}').json();body={k:metadata[k] for k in ['title','slug','author','description','genres','completed','featured','cover_asset_id']};body['cover_asset_id']=aid
    assert admin.put(f'{BASE}/novels/{novel.id}',json=body).status_code==200
    admin.post(f'{BASE}/novels/{novel.id}/publication/publish')
    assert admin.get(f'{PUBLIC}/assets/{aid}').status_code==200
    assert admin.post(f'{BASE}/novels/{novel.id}/assets',files={'file':('bad.svg',b'<svg onload="alert(1)"/>','image/svg+xml')},data={'license':'Original','usage':'Cover'}).status_code==422
    assert admin.post(f'{BASE}/novels/{novel.id}/assets',files={'file':('bad.wav',b'RIFFxxxxWAVEgarbage','audio/wav')},data={'license':'Original','usage':'Audio'}).status_code==422

def test_flagship_endpoint_and_publish_requires_content(admin,database):
    assert admin.post(BASE+'/flagship').status_code==201
    assert admin.post(BASE+'/flagship').status_code==409
    empty=admin.post(BASE+'/novels',json={'title':'Empty','slug':'empty','author':'Author'}).json()
    assert admin.post(f'{BASE}/novels/{empty["id"]}/publication/publish').status_code==422

def test_horror_event_configuration_and_recorded_media_ownership(admin,database,flagship,tmp_path,monkeypatch):
    monkeypatch.setattr(settings,'REPORT_ISSUE_UPLOAD_ROOT',str(tmp_path/'private'/'reports'))
    novel,_=flagship;chapter=database.query(ReaderChapter).filter_by(novel_id=novel.id).first()
    draft=admin.get(f'{BASE}/novels/{novel.id}/chapters/{chapter.id}').json()
    image=io.BytesIO();Image.new('RGBA',(40,60),(80,90,100,100)).save(image,format='PNG')
    wav=io.BytesIO()
    with wave.open(wav,'wb') as sound:sound.setparams((1,2,8000,8000,'NONE','not compressed'));sound.writeframes(b'\0\0'*8000)
    ids=[]
    for name,data,kind in [('queen.png',image.getvalue(),'image/png'),('stinger.wav',wav.getvalue(),'audio/wav')]:
        result=admin.post(f'{BASE}/novels/{novel.id}/assets',files={'file':(name,data,kind)},data={'license':'Test owned recording','usage':'Horror demo'})
        assert result.status_code==201;ids.append(result.json()['id'])
    event={'passage_id':draft['passages'][17]['id'],'type':'jump-scare','cinematic':True,'visual_asset_id':ids[0],'asset_id':ids[1],'buildup':1,'duration':2.6,'entranceDuration':.12,'exitDuration':.6,'enabled':False}
    path=f'{BASE}/novels/{novel.id}/chapters/{chapter.id}/events'
    for invalid in [{**event,'asset_id':None},{**event,'persistent':True},{**event,'duration':20},{**event,'asset_id':ids[0]}]:
        assert admin.put(path,json={'expected_version':draft['version'],'events':[invalid]}).status_code==422
    result=admin.put(path,json={'expected_version':draft['version'],'events':[event]})
    assert result.status_code==200;assert result.json()['events'][0]['enabled'] is False
    assert result.json()['media_credits'][1]['license']=='Test owned recording'

def test_horror_preferences_are_private_opt_in_and_volume_bounded(client,database):
    row=user(database,'horror');app.dependency_overrides[require_user]=lambda:row
    result=client.post(PUBLIC+'/me/preferences',json={})
    assert result.json()['horrorMode'] is False and result.json()['jumpScares'] is False
    assert client.post(PUBLIC+'/me/preferences',json={'horrorMode':True,'jumpScares':True,'horrorVolume':.25,'bgmEnabled':False,'ambienceEnabled':False}).status_code==200
    assert client.get(PUBLIC+'/me').json()['preferences']['bgmEnabled'] is False
    assert client.get(PUBLIC+'/me').json()['preferences']['ambienceEnabled'] is False
    assert client.get(PUBLIC+'/me').json()['preferences']['horrorVolume']==.25
    assert client.post(PUBLIC+'/me/preferences',json={'horrorVolume':1}).status_code==422

def test_animated_creature_upload_budget(admin,database,flagship,tmp_path,monkeypatch):
    monkeypatch.setattr(settings,'REPORT_ISSUE_UPLOAD_ROOT',str(tmp_path/'private'/'reports'))
    novel,_=flagship
    for count,expected in [(2,201),(49,422)]:
        frames=[Image.new('RGBA',(16,16),(i*5%255,30,70,128)) for i in range(count)]
        image=io.BytesIO();frames[0].save(image,format='WEBP',save_all=True,append_images=frames[1:],duration=100,lossless=True)
        response=admin.post(f'{BASE}/novels/{novel.id}/assets',files={'file':('creature.webp',image.getvalue(),'image/webp')},data={'license':'Original test','usage':'Animated creature'})
        assert response.status_code==expected

def test_coming_soon_has_no_readable_chapters(admin,database,flagship):
    novel,_=flagship
    assert admin.post(f'{BASE}/novels/{novel.id}/publication/coming-soon').status_code==200
    assert admin.get(PUBLIC).json()['items'][0]['chapter_count']==0
    assert admin.get(PUBLIC+'/novels/the-hollow-crown').json()['chapters']==[]
    cid=database.query(ReaderChapter).first().id
    assert admin.get(f'{PUBLIC}/novels/the-hollow-crown/chapters/{cid}').status_code==404

def test_server_rendered_seo_hides_drafts_and_escapes_content(client,database,flagship):
    assert client.post('/_render',json={'path':'/readers-corner/the-hollow-crown'},headers={'User-Agent':'Googlebot'}).status_code==404
    published(database,flagship)
    response=client.post('/_render',json={'path':'/readers-corner/the-hollow-crown'},headers={'User-Agent':'Googlebot'})
    assert response.status_code==200 and 'The Hollow Crown' in response.text and '"@type": "Book"' in response.text
    assert 'THE NIGHT THE MOON CRACKED' in response.text

def test_additive_migration_round_trip_and_postgres_compilation():
    file=Path('alembic/versions/c10a2026read_readers_corner.py');spec=importlib.util.spec_from_file_location('reader_migration',file);module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    engine=sa.create_engine('sqlite://')
    with engine.begin() as connection:
        connection.exec_driver_sql('CREATE TABLE users (id INTEGER PRIMARY KEY)')
        with Operations.context(MigrationContext.configure(connection)):module.upgrade()
        tables=sa.inspect(connection).get_table_names();assert len([t for t in tables if t.startswith('reader_')])==9
        with Operations.context(MigrationContext.configure(connection)):module.downgrade()
        assert sa.inspect(connection).get_table_names()==['users']
    from sqlalchemy.dialects import postgresql
    from app.database.base import Base
    for table in Base.metadata.sorted_tables:
        if table.name.startswith('reader_'): assert 'CREATE TABLE' in str(sa.schema.CreateTable(table).compile(dialect=postgresql.dialect()))


def test_corner_watcher_assets_privacy_and_appearance_anchor(admin,database,flagship,tmp_path,monkeypatch):
    monkeypatch.setattr(settings,'REPORT_ISSUE_UPLOAD_ROOT',str(tmp_path/'private'/'reports'))
    novel,_ = flagship
    metadata=admin.get(f'{BASE}/novels/{novel.id}').json()
    chapter=admin.get(f'{BASE}/novels/{novel.id}/chapters/{metadata["chapters"][0]["id"]}').json()
    images=[]
    for name in ['watcher.png','close.png']:
        image=io.BytesIO();Image.new('RGBA',(16,24),(80,80,80,255)).save(image,'PNG')
        images.append(admin.post(f'{BASE}/novels/{novel.id}/assets',files={'file':(name,image.getvalue(),'image/png')},data={'license':'Original test','usage':'Watcher'}).json()['id'])
    sound=io.BytesIO()
    with wave.open(sound,'wb') as wav: wav.setnchannels(1);wav.setsampwidth(2);wav.setframerate(48000);wav.writeframes(bytes(48000))
    audio=admin.post(f'{BASE}/novels/{novel.id}/assets',files={'file':('hit.wav',sound.getvalue(),'audio/wav')},data={'license':'Original test','usage':'Hit'}).json()['id']
    event=dict(passage_id=chapter['passages'][17]['id'],type='corner_watcher',cinematic=True,asset_id=audio,visual_asset_id=images[0],watcher=dict(appearance_passage_id=chapter['passages'][15]['id'],trigger_passage_id=chapter['passages'][17]['id'],close_asset_id=images[1]))
    endpoint=f'{BASE}/novels/{novel.id}/chapters/{chapter["id"]}/events'
    invalid={**event,'watcher':{**event['watcher'],'appearance_passage_id':chapter['passages'][19]['id']}}
    assert admin.put(endpoint,json={'expected_version':chapter['version'],'events':[invalid]}).status_code==422
    invalid={**event,'watcher':{**event['watcher'],'close_asset_id':audio}}
    assert admin.put(endpoint,json={'expected_version':chapter['version'],'events':[invalid]}).status_code==422
    assert admin.put(endpoint,json={'expected_version':chapter['version'],'events':[event]}).status_code==200
    assert admin.get(f'{PUBLIC}/assets/{images[1]}').status_code==404
    assert admin.post(f'{BASE}/novels/{novel.id}/publication/publish').status_code==200
    assert admin.get(f'{PUBLIC}/assets/{images[1]}').status_code==200
    public=admin.get(f'{PUBLIC}/novels/{novel.slug}/chapters/{chapter["id"]}').json()
    assert 'close.png' in [a['filename'] for a in public['media_credits']]
