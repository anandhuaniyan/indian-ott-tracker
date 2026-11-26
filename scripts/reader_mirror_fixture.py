"""Install only the approved-scope Chapter 1 demo in the explicit loopback SQLite fixture."""
from pathlib import Path
import json,sqlite3,uuid
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
import app.models
from app.models.reader import ReaderMediaAsset,ReaderChapter,ReaderNovel,ReaderCinematicEvent
from app.services.reader import revision,passages,write_revision,publish,novel_payload,chapter_payload
from app.api.v1.readers_corner import EventInput
folder=Path('output/readers-horror-20261011/preview').resolve();database=folder/'reader-preview.sqlite';source=Path('content/readers/horror').resolve()
if folder != Path(__file__).resolve().parents[1]/'output'/'readers-horror-20261011'/'preview':raise SystemExit('Unexpected local fixture')
if (folder/'mirror-installed.json').exists():raise SystemExit('Already installed; do not duplicate')
with sqlite3.connect(database) as origin,sqlite3.connect(folder/'before-mirror.sqlite') as backup:origin.backup(backup)
oldfixture=json.loads((folder/'fixture.json').read_text(encoding='utf-8'))
engine=create_engine(f'sqlite:///{database.as_posix()}')
with Session(engine) as db:
 novel=db.get(ReaderNovel,oldfixture['novel']['id']);chapter=db.get(ReaderChapter,1);old=revision(db,chapter,True);records=passages(db,old)
 assert novel.slug=='the-hollow-crown' and len(oldfixture['chapters'])==10
 assets=[]
 for name in ['queen-performance-atlas.webp','queen-performance-mobile.webp']:
  content=(source/name).read_bytes();storage=uuid.uuid4().hex;(folder/'private_uploads'/'readers'/storage).write_bytes(content)
  asset=ReaderMediaAsset(novel_id=novel.id,filename=name,storage_name=storage,media_type='image/webp',size=len(content),usage='Original eight-pose Chapter 1 performance atlas',license='Original built-in imagegen artwork; eight distinct authored poses, not video or skeletal rig. See queen-performance-manifest.json.')
  db.add(asset);db.flush();assets.append(asset)
 new=write_revision(db,chapter,old.title,[p.content for p in records],old.atmosphere)
 event=db.query(ReaderCinematicEvent).filter_by(revision_id=new.id,passage_id=records[17].stable_id).one()
 scene={'kind':'mirror','columns':4,'rows':2,'frames':8,'mobile_asset_id':assets[1].id,'tension':3.2,'hold':.7,'cues':[{'asset_id':2,'channel':'spatial','at':.15,'duration':2.6,'offset':2,'gain':.45,'x':-3,'endX':2,'z':-2,'reverb':True,'lowpass':420},{'asset_id':2,'channel':'impact','at':3.2,'duration':.7,'gain':.7,'x':0,'z':-.5},{'asset_id':2,'channel':'horror','at':3.24,'duration':.6,'offset':.15,'gain':.22,'x':1.5,'z':-1,'reverb':True}]}
 validated=EventInput(passage_id=event.passage_id,type=event.event_type,**{**event.config,'visual_asset_id':assets[0].id,'scene':scene})
 event.config=validated.model_dump(exclude={'passage_id','type'});db.flush()
 publish(db,novel);db.commit()
 chapters=[chapter_payload(db,novel,db.get(ReaderChapter,c['id'])) for c in oldfixture['chapters']]
 assert [c['events'] for c in chapters[1:9]]==[c['events'] for c in oldfixture['chapters'][1:9]]
 assert [[p['content'] for p in c['passages']] for c in chapters]==[[p['content'] for p in c['passages']] for c in oldfixture['chapters']]
 assert sum(len(c['events']) for c in chapters)==50
 result={'novel':novel_payload(db,novel),'chapters':chapters};(folder/'fixture.json').write_text(json.dumps(result,ensure_ascii=False),encoding='utf-8')
 (folder/'mirror-installed.json').write_text(json.dumps({'version':new.version,'asset_ids':[a.id for a in assets],'scene':scene,'preserved':[10,450,50],'other_chapters_unchanged':True},indent=2))
 (source/'chapter-1-mirror-scene.json').write_text(json.dumps(validated.model_dump(),indent=2))
 print(new.version,[a.id for a in assets])
