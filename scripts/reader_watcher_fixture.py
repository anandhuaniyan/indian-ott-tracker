"""Chapter 1 corner watcher, isolated SQLite preview only; no production settings."""
from pathlib import Path
import json, sqlite3, uuid, hashlib
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
import app.models
from app.models.reader import ReaderMediaAsset, ReaderChapter, ReaderNovel, ReaderCinematicEvent
from app.services.reader import revision, passages, write_revision, publish, novel_payload, chapter_payload
from app.api.v1.readers_corner import EventInput

root = Path(__file__).resolve().parents[1]
folder = root / 'output/readers-horror-20261011/preview'
database = folder / 'reader-preview.sqlite'
source = root / 'content/readers/horror'
if not database.is_file() or (folder/'watcher-installed.json').exists(): raise SystemExit('Missing local fixture or watcher already installed')
with sqlite3.connect(database) as origin, sqlite3.connect(folder/'before-watcher.sqlite') as backup: origin.backup(backup)
oldfixture = json.loads((folder/'fixture.json').read_text(encoding='utf-8'))
engine = create_engine(f'sqlite:///{database.as_posix()}')
with Session(engine) as db:
    novel = db.get(ReaderNovel, oldfixture['novel']['id'])
    chapter = db.get(ReaderChapter, oldfixture['chapters'][0]['id'])
    assert novel.slug == 'the-hollow-crown' and len(oldfixture['chapters']) == 10
    old = revision(db, chapter, True); records = passages(db, old)
    assets = []
    for name in ['corner-watcher.webp', 'corner-watcher-close.webp']:
        content = (source/name).read_bytes(); storage = uuid.uuid4().hex
        (folder/'private_uploads/readers'/storage).write_bytes(content)
        asset = ReaderMediaAsset(novel_id=novel.id, filename=name, storage_name=storage, media_type='image/webp', size=len(content), usage='Chapter 1 corner watcher / closed-mouth close-up', license='Original built-in imagegen artwork. See corner-watcher-manifest.json and ASSET-CREDITS.md.')
        db.add(asset); db.flush(); assets.append(asset)
    new = write_revision(db, chapter, old.title, [p.content for p in records], old.atmosphere)
    event = db.query(ReaderCinematicEvent).filter_by(revision_id=new.id, passage_id=records[17].stable_id).one()
    watcher = dict(appearance_passage_id=records[15].stable_id, trigger_passage_id=records[17].stable_id, close_asset_id=assets[1].id, corner='top-right', size=112, appearance_delay=.2, stare_duration=3, idle='head-tilt', scare='cut-close', hold=.55, exit='cut', reduced_motion='still-corner')
    validated = EventInput(passage_id=event.passage_id, type='corner_watcher', **{**event.config, 'scene':None, 'watcher':watcher, 'visual_asset_id':assets[0].id, 'duration':.6, 'delay':0})
    event.event_type = 'corner_watcher'; event.config = validated.model_dump(exclude={'passage_id','type'}); db.flush()
    publish(db, novel)
    chapters = [chapter_payload(db,novel,db.get(ReaderChapter,c['id'])) for c in oldfixture['chapters']]
    assert chapters[1:] == oldfixture['chapters'][1:]
    assert [[p['content'] for p in c['passages']] for c in chapters] == [[p['content'] for p in c['passages']] for c in oldfixture['chapters']]
    assert [[p['id'] for p in c['passages']] for c in chapters] == [[p['id'] for p in c['passages']] for c in oldfixture['chapters']]
    assert sum(len(c['events']) for c in chapters) == 50
    db.commit()
    (folder/'fixture.json').write_text(json.dumps({'novel':novel_payload(db,novel),'chapters':chapters},ensure_ascii=False),encoding='utf-8')
    proof = {'version':new.version,'asset_ids':[a.id for a in assets],'preserved':[10,450,50],'other_chapters_unchanged':True,'manuscript_sha256':hashlib.sha256((root/'content/readers/hollow-crown.md').read_bytes()).hexdigest(),'event':validated.model_dump()}
    (folder/'watcher-installed.json').write_text(json.dumps(proof,indent=2),encoding='utf-8')
    (source/'chapter-1-corner-watcher.json').write_text(json.dumps(validated.model_dump(),indent=2),encoding='utf-8')
    print(json.dumps({'version':new.version,'assets':[a.id for a in assets],'preserved':[10,450,50]}))
