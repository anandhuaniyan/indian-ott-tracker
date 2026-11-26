"""Fingerprint restored staging tables without exporting record contents."""
import json
from pathlib import Path
from sqlalchemy import create_engine,inspect,text
root=Path(__file__).resolve().parents[1]/'output/readers-corner-20261011'
def fingerprint(database):
    engine=create_engine('postgresql+psycopg://reader:reader-local-staging-only@127.0.0.1:55439/'+database)
    with engine.connect() as conn:
        result={}
        for name in inspect(conn).get_table_names(schema='public'):
            quoted='"'+name.replace('"','""')+'"'
            digest=conn.execute(text(f"SELECT md5(coalesce(string_agg(h, '' ORDER BY h),'')) FROM (SELECT md5(to_jsonb(t)::text) AS h FROM {quoted} t) s")).scalar_one()
            result[name]=digest
    engine.dispose();return result
baseline=fingerprint('reader_baseline');upgraded=fingerprint('reader_stage');restored=fingerprint('reader_restored')
assert all(upgraded[name]==value for name,value in baseline.items() if name!='alembic_version'), 'Existing records changed'
assert upgraded==restored,'Restored backup content differs'
report={'baseline_existing_tables_content_identical':len(baseline)-1,'restored_tables_content_identical':len(upgraded),
 'method':'MD5 of sorted per-row JSONB MD5 values; record contents were not printed',
 'baseline':baseline,'upgraded':upgraded,'restored':restored}
(root/'postgres-integrity.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
print(json.dumps({key:value for key,value in report.items() if key not in ['baseline','upgraded','restored']}))
