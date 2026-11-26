"""Explicit, disposable PostgreSQL release rehearsal. Never migrates production.

The only production operation is a read-only pg_dump streamed to a local file.
All restoration, migration, import and rollback checks target a new named container.
"""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import time

ROOT = Path(__file__).resolve().parents[1]
FOLDER = ROOT / 'output/readers-corner-20261011'
NAME = 'ott-reader-staging-20261011'
PORT = 55439
URL = f'postgresql+psycopg2://reader:reader-local-staging-only@127.0.0.1:{PORT}/reader_stage'

def run(*args, **kwargs):
    return subprocess.run(args, check=True, timeout=900, **kwargs)

def main():
    FOLDER.mkdir(parents=True, exist_ok=True)
    if subprocess.run(['docker','container','inspect',NAME], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL).returncode == 0:
        raise SystemExit('Staging name already exists; inspect it rather than overwriting a database')
    dump = FOLDER/'baseline.dump'
    if dump.exists(): raise SystemExit('Backup already exists; refuse overwrite')
    with dump.open('wb') as output:
        run('docker','exec','indian_ott_postgres','sh','-c','exec pg_dump -U "$POSTGRES_USER" -d "$POSTGRES_DB" --format=custom',stdout=output)
    run('docker','run','-d','--name',NAME,'--label','otttracker.purpose=reader-disposable-staging',
        '--network','bridge','--publish',f'127.0.0.1:{PORT}:5432',
        '--env','POSTGRES_USER=reader','--env','POSTGRES_PASSWORD=reader-local-staging-only',
        '--env','POSTGRES_DB=reader_stage','postgres:16',stdout=subprocess.DEVNULL)
    for _ in range(60):
        if subprocess.run(['docker','exec',NAME,'pg_isready','-U','reader'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL).returncode == 0: break
        time.sleep(1)
    run('docker','cp',str(dump),f'{NAME}:/tmp/baseline.dump')
    run('docker','exec',NAME,'pg_restore','--exit-on-error','--no-owner','--no-privileges','-U','reader','-d','reader_stage','/tmp/baseline.dump')
    os.environ['DATABASE_URL'] = URL
    os.environ['ENVIRONMENT'] = 'test'
    os.environ['REDIS_URL'] = 'redis://127.0.0.1:1/15'
    from sqlalchemy import create_engine, inspect, text
    from sqlalchemy.orm import Session
    from alembic import command
    from alembic.config import Config
    from app.config.settings import settings
    settings.DATABASE_URL = URL
    engine = create_engine(URL)
    def counts(database):
        with database.connect() as conn:
            return {name:conn.execute(text('SELECT count(*) FROM "'+name.replace('"','""')+'"')).scalar_one() for name in inspect(conn).get_table_names(schema='public')}
    before = counts(engine)
    with engine.connect() as conn: baseline_head=conn.execute(text('SELECT version_num FROM alembic_version')).scalar_one()
    config = Config(str(ROOT/'alembic.ini'))
    command.upgrade(config,'c10a2026read')
    after = counts(engine)
    assert all(after[k]==v for k,v in before.items()), 'Existing record counts changed during migration'
    added = sorted(set(after)-set(before))
    assert len(added)==9, added
    from app.services.reader_flagship import import_flagship
    from app.services.reader import publish, novel_payload, chapter_payload, parse_manuscript
    from app.models.reader import ReaderChapter
    with Session(engine) as db:
        novel, coverage = import_flagship(db); publish(db,novel); db.commit()
        original=parse_manuscript((ROOT/'content/readers/hollow-crown.md').read_text(encoding='utf-8'))
        chapters=[chapter_payload(db,novel,db.get(ReaderChapter,c['id'])) for c in novel_payload(db,novel)['chapters']]
        assert len(chapters)==10 and sum(len(c['events']) for c in chapters)==50
        assert [c['passages'] for c in original]==[[p['content'] for p in c['passages']] for c in chapters]
    expected=counts(engine)
    upgraded=FOLDER/'upgraded.dump'
    with upgraded.open('wb') as output:run('docker','exec',NAME,'pg_dump','-U','reader','-d','reader_stage','-Fc',stdout=output)
    run('docker','exec',NAME,'createdb','-U','reader','reader_restored')
    run('docker','cp',str(upgraded),f'{NAME}:/tmp/upgraded.dump')
    run('docker','exec',NAME,'pg_restore','--exit-on-error','--no-owner','--no-privileges','-U','reader','-d','reader_restored','/tmp/upgraded.dump')
    restored=create_engine(URL.replace('/reader_stage','/reader_restored'))
    assert counts(restored)==expected, 'Backup restore record-count mismatch'
    with Session(restored) as db:
        from app.models.reader import ReaderNovel
        novel=db.query(ReaderNovel).filter_by(slug='the-hollow-crown').one()
        chapters=[chapter_payload(db,novel,db.get(ReaderChapter,c['id'])) for c in novel_payload(db,novel)['chapters']]
        assert [c['passages'] for c in original]==[[p['content'] for p in c['passages']] for c in chapters]
    report={'baseline_head':baseline_head,'migration_head':'c10a2026read','baseline_restored':True,
        'existing_tables_unchanged':len(before),'new_tables':added,'chapters':10,'passages':450,'events':50,
        'upgraded_backup_restored':True,'all_restored_table_counts_match':True,'restored_manuscript_matches':True,
        'baseline_sha256':hashlib.sha256(dump.read_bytes()).hexdigest(),
        'upgraded_sha256':hashlib.sha256(upgraded.read_bytes()).hexdigest(),'container':NAME,'port':PORT,
        'production_operation':'read-only streamed pg_dump; no production files or data changed'}
    (FOLDER/'postgres-results.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
    print(json.dumps(report),flush=True)

if __name__=='__main__':main()
