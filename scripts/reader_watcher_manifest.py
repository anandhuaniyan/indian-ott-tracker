"""Bounded read-only evidence collection from the explicit loopback preview."""
from pathlib import Path
import hashlib, json, sqlite3, urllib.request
folder=Path('output/readers-watcher-20261011')
def fetch(path):
    with urllib.request.urlopen('http://127.0.0.1:8768'+path,timeout=5) as response:
        return response.status,response.headers.get('Content-Type'),response.read()
def get(path):return json.loads(fetch(path)[2])
chapter=get('/api/v1/readers-corner/novels/the-hollow-crown/chapters/1')
cap=get('/api/local-reader-diagnostics')
event=next(e for e in chapter['events'] if e['type']=='corner_watcher')
assert event['passage_id']==chapter['passages'][17]['id'] and event['enabled']
assert event['watcher']['appearance_passage_id']==chapter['passages'][15]['id']
assets={}
for aid in [event['visual_asset_id'],event['watcher']['close_asset_id'],event['asset_id']]:
    status,kind,data=fetch(f'/api/v1/readers-corner/assets/{aid}')
    assets[aid]={'status':status,'type':kind,'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()}
paths=['frontend/src/readers/CornerWatcher.jsx','frontend/src/readers/CinematicOverlay.jsx','frontend/src/readers/horrorTimeline.js','frontend/src/readers/sceneEngine.js','frontend/src/readers/useCinematicReader.js','frontend/src/readers/ReaderView.jsx','frontend/src/readers/readers.css','frontend/src/pages/ReaderAdmin.jsx','app/api/v1/readers_corner.py','app/services/reader.py']
files={p:hashlib.sha256(Path(p).read_bytes()).hexdigest() for p in paths}
current=Path('output/readers-horror-20261011/preview/reader-preview.sqlite').resolve()
before=current.with_name('before-watcher.sqlite')
preserved={}
with sqlite3.connect(f'file:{current.as_posix()}?mode=ro',uri=True) as db,sqlite3.connect(f'file:{before.as_posix()}?mode=ro',uri=True) as old:
    for table in ['reader_progress','reader_bookmarks','reader_preferences']:
        rows=db.execute(f'SELECT * FROM {table} ORDER BY 1 LIMIT 1000').fetchall()
        previous=old.execute(f'SELECT * FROM {table} ORDER BY 1 LIMIT 1000').fetchall()
        assert rows==previous
        preserved[table]={'rows':len(rows),'unchanged':True}
proof={'build':cap,'chapter_revision':chapter['version'],'event':event,'assets':assets,'source_files':files,'preserved_account_records':preserved,'physical_devices_available':False,'production_modified':False}
(folder/'final-manifest.json').write_text(json.dumps(proof,indent=2),encoding='utf-8')
print(json.dumps({'build':cap,'revision':chapter['version'],'assets':assets,'preserved_account_records':preserved}))
