"""Install the Chapter 1 demo only in a fresh, explicit local SQLite fixture.

Never reads the production connection setting or alters the manuscript/import map.
"""
import argparse
import hashlib
import json
import uuid
from pathlib import Path
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
import app.models
from app.models.reader import ReaderCinematicEvent, ReaderMediaAsset, ReaderChapter
from app.services.reader import write_revision, revision, passages, publish, chapter_payload, novel_payload
from app.api.v1.readers_corner import EventInput

parser=argparse.ArgumentParser();parser.add_argument('--folder',required=True);args=parser.parse_args()
folder=Path(args.folder).resolve();database=folder/'reader-preview.sqlite'
fixture=json.loads((folder/'fixture.json').read_text(encoding='utf-8'))
if not database.is_file() or fixture['novel']['slug']!='the-hollow-crown':raise SystemExit('Create the isolated original fixture first')
if (folder/'horror-demo.json').exists():raise SystemExit('Demo already installed; choose a fresh folder')
engine=create_engine(f'sqlite:///{database.as_posix()}')
root=folder/'private_uploads'/'readers';root.mkdir(parents=True,exist_ok=True)
source=Path(__file__).resolve().parents[1]/'content'/'readers'/'horror'
credits='Horror Stinger 4.wav by F.M.Audio, CC BY 4.0; https://freesound.org/people/F.M.Audio/sounds/614716/; HQ MP3 preview converted to 6-second PCM WAV with release fade.'
with Session(engine) as db:
    novel=db.get(app.models.ReaderNovel,fixture['novel']['id'])
    assets=[]
    for filename,kind,license,duration in [('thorn-queen.png','image/png','Original AI-generated artwork using built-in imagegen; created for OTTTracker The Hollow Crown.',None),('thorn-queen-stinger.wav','audio/wav',credits,6)]:
        data=(source/filename).read_bytes();name=uuid.uuid4().hex
        (root/name).write_bytes(data)
        asset=ReaderMediaAsset(novel_id=novel.id,filename=filename,storage_name=name,media_type=kind,size=len(data),duration=duration,usage='Chapter 1 mirror revelation demo',license=license)
        db.add(asset);db.flush();assets.append(asset)
    chapter=db.get(ReaderChapter,fixture['chapters'][0]['id']);old=revision(db,chapter,True)
    prose=passages(db,old);target=next(p for p in prose if 'In its reflection stood a pale woman wearing a crown of black thorns.' in p.content)
    new=write_revision(db,chapter,old.title,[p.content for p in prose],old.atmosphere)
    event=db.query(ReaderCinematicEvent).filter_by(revision_id=new.id,passage_id=target.stable_id).one()
    config=EventInput(passage_id=target.stable_id,type='jump-scare',cinematic=True,visual_asset_id=assets[0].id,asset_id=assets[1].id,environment=None,visuals=[],sound=None,channel='effects',intensity=.85,duration=2.6,fade=.1,delay=0,priority=5,replay='once',persistent=False,buildup=1,entrance='approach',direction='center',entranceDuration=.12,exit='dissolve',exitDuration=.6)
    event.event_type=config.type;event.config=config.model_dump(exclude={'passage_id','type'});db.flush()
    publish(db,novel);db.commit()
    chapters=[chapter_payload(db,novel,db.get(ReaderChapter,c['id'])) for c in fixture['novel']['chapters']]
    assert sum(len(c['passages']) for c in chapters)==450
    assert sum(len(c['events']) for c in chapters)==50
    assert [[p['content'] for p in c['passages']] for c in chapters]==[[p['content'] for p in c['passages']] for c in fixture['chapters']]
    assert chapters[1:]==fixture['chapters'][1:]
    updated={'novel':novel_payload(db,novel),'chapters':chapters}
    (folder/'fixture.json').write_text(json.dumps(updated,ensure_ascii=False),encoding='utf-8')
    report={'chapter':1,'passage':target.position,'event':next(e for e in chapters[0]['events'] if e.get('cinematic')),'manuscript_sha256':hashlib.sha256((source.parent/'hollow-crown.md').read_bytes()).hexdigest(),'other_chapters_unchanged':True,'audio_credit':credits}
    (folder/'horror-demo.json').write_text(json.dumps(report,indent=2),encoding='utf-8');print(json.dumps(report))
engine.dispose()
