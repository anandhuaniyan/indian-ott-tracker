"""Read-only migration planning; deliberately cannot upgrade a database."""
import sys,json
from pathlib import Path
from alembic.config import Config
from alembic.script import ScriptDirectory
root=Path(__file__).resolve().parents[1]
current=sys.argv[1] if len(sys.argv)>1 else None
if current not in {"f1a4c8d20501","c11a2026chess"}:
    raise SystemExit("STOP: current production revision must be re-inspected/reconciled before this Chess-only plan")
graph=ScriptDirectory.from_config(Config(str(root/"alembic.ini")))
target="c11a2026chess"
revisions=[r.revision for r in graph.iterate_revisions(target,current)]
assert set(revisions)<={target},"STOP: unrelated migration in targeted path"
head_path=[r.revision for r in graph.iterate_revisions("heads",current)]
report={"production_current_revision":current,"chess_target_revision":target,
    "intermediate_revisions_that_would_apply":revisions,"targeted_chain_safe":True,
    "local_heads":graph.get_heads(),"unsafe_generic_head_path":head_path,
    "forbidden_command":"alembic upgrade head","production_writes":False}
output=root/"tmp/multiplayer-final-20261011/migration-plan.json"
output.parent.mkdir(parents=True,exist_ok=True);output.write_text(json.dumps(report,indent=2),encoding="utf-8")
print(json.dumps(report,indent=2))
