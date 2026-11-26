from fastapi.testclient import TestClient
from app.main import app
from app.database.connection import get_db
from app.core.session_auth import require_admin_session
from app.models.reader import ReaderChapter, ReaderPassage, ReaderChapterRevision
from app.services.reader import write_revision, revision, passages, publish
from app.services.reader_flagship import import_flagship

def test_repeated_paragraphs_keep_distinct_ids_and_existing_events(database):
    novel,_=import_flagship(database);chapter=database.query(ReaderChapter).filter_by(novel_id=novel.id,position=1).one()
    rev=write_revision(database,chapter,'Repeated',['Same paragraph.','Same paragraph.','Another paragraph.'])
    before=passages(database,rev);assert len({p.stable_id for p in before})==3
    updated=write_revision(database,chapter,'Repeated',['Added paragraph.','Same paragraph.','Same paragraph.','Another paragraph.'])
    assert [p.stable_id for p in passages(database,updated)[1:]]==[p.stable_id for p in before]

def test_editing_a_paragraph_preserves_its_bookmark_identity(database):
    novel,_=import_flagship(database);chapter=database.query(ReaderChapter).filter_by(novel_id=novel.id,position=1).one()
    before=passages(database,revision(database,chapter,True));texts=[p.content for p in before]
    texts[4]='An administrator-edited version of this same paragraph.'
    updated=write_revision(database,chapter,'Draft',texts)
    assert [p.stable_id for p in passages(database,updated)]==[p.stable_id for p in before]

def test_archive_is_reversible_and_preserves_manuscript(database):
    app.dependency_overrides[get_db]=lambda:database
    app.dependency_overrides[require_admin_session]=lambda:'local-test'
    try:
        client=TestClient(app);novel,_=import_flagship(database);publish(database,novel);database.commit()
        count=database.query(ReaderPassage).count()
        assert client.delete(f'/api/v1/admin/readers-corner/novels/{novel.id}').json()['preserved_content']
        assert client.get('/api/v1/readers-corner/novels/the-hollow-crown').status_code==404
        assert database.query(ReaderPassage).count()==count
        assert client.post(f'/api/v1/admin/readers-corner/novels/{novel.id}/publication/publish').status_code==200
        assert client.get('/sitemap-readers-1.xml').status_code==200
        assert 'the-hollow-crown' in client.get('/sitemap-readers-1.xml').text
        assert client.get('/sitemap-readers-2.xml').status_code==404
    finally:app.dependency_overrides.clear()

def test_revision_publication_and_library_query_budget(database):
    from sqlalchemy import event
    app.dependency_overrides[get_db]=lambda:database
    try:
        novel,_=import_flagship(database);publish(database,novel);database.commit();statements=[]
        def record(_conn,_cursor,statement,_params,_context,_many):statements.append(statement)
        event.listen(database.bind,'before_cursor_execute',record)
        try:
            response=TestClient(app).get('/api/v1/readers-corner?q=Hollow&genre=Fantasy')
            assert response.status_code==200 and response.json()['total']==1
            # One bounded page and two queries per novel; no per-chapter N+1 reads.
            assert len(statements)<=5
        finally:event.remove(database.bind,'before_cursor_execute',record)
    finally:app.dependency_overrides.clear()
