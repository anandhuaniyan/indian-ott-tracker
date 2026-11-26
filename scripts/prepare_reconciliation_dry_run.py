"""Build a stdin-only inspection script; never copy code into production."""

import json
from pathlib import Path
from app.config.settings import settings

source = Path("app/services/movie_reconciliation.py").read_text(encoding="utf-8")
defaults = {
    k: v
    for k, v in settings.model_dump().items()
    if k.startswith("MOVIE_RECONCILIATION_")
}
script = f"""
import json, types, sys
print('Read-only reconciliation inspection started',file=sys.stderr,flush=True)
from sqlalchemy import text
from app.database.connection import SessionLocal
module=types.ModuleType('dry_run_movie_reconciliation')
exec({source!r},module.__dict__)
module.settings=types.SimpleNamespace(**{{**module.settings.model_dump(),**{defaults!r}}})
reference_export_ids={{'1541720':False,'461166':False}}
original_loader=module.json.loads
def track_export_line(value,*args,**kwargs):
    parsed=original_loader(value,*args,**kwargs)
    if isinstance(parsed,dict) and str(parsed.get('id')) in reference_export_ids:
        reference_export_ids[str(parsed['id'])]=True
    return parsed
module.json.loads=track_export_line
db=SessionLocal()
db.execute(text('SET SESSION default_transaction_read_only = on'))
db.commit()
before=db.execute(text('select count(*) from movies')).scalar()
identity=dict(db.execute(text("select current_database() as database, inet_server_addr()::text as server, current_setting('transaction_read_only') as read_only")).mappings().one())
result=module.MovieReconciliationService(db).run(dry_run=True)
result['production_database']=identity
result['reference_ids_seen_in_movie_export']=reference_export_ids
result['identifier_constraints']=[dict(r) for r in db.execute(text("select conname, pg_get_constraintdef(oid) as definition from pg_constraint where conrelid in ('movies'::regclass,'external_ids'::regclass) and contype='u'")).mappings()]
result['before_movies']=before
result['after_movies']=db.execute(text('select count(*) from movies')).scalar()
result['read_only_after']=db.execute(text("select current_setting('transaction_read_only')")).scalar()
print(json.dumps(result,default=str,ensure_ascii=True))
db.rollback()
db.close()
"""
Path("ops/odiyan-reconciliation-20261012/dry-run-stdin.py").write_text(
    script, encoding="utf-8"
)
