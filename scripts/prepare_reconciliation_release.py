"""Prepare a scoped review candidate from the deployed API sources, never deploy."""

import ast
import argparse
import difflib
import hashlib
import json
import shutil
from pathlib import Path

ROOT = Path("ops/odiyan-reconciliation-20261012")
parser = argparse.ArgumentParser()
parser.add_argument("--baseline", default="production-baseline")
parser.add_argument("--candidate", default="release-candidate")
parser.add_argument("--prefix", default="")
args = parser.parse_args()
baseline = ROOT / args.baseline
candidate = ROOT / args.candidate
shutil.copytree(baseline, candidate, dirs_exist_ok=True)
changed = []


def transform(path, fn):
    target = candidate / path
    original = target.read_text(encoding="utf-8")
    result = fn(original)
    if original == result:
        return
    target.write_text(result, encoding="utf-8")
    changed.append(path)


def replace_function(path, name):
    def extract(source):
        nodes = [
            x
            for x in ast.walk(ast.parse(source))
            if isinstance(x, (ast.FunctionDef, ast.AsyncFunctionDef)) and x.name == name
        ]
        assert len(nodes) == 1, (path, name)
        node = nodes[0]
        start = min([node.lineno] + [x.lineno for x in node.decorator_list]) - 1
        return start, node.end_lineno

    local = Path(path).read_text(encoding="utf-8")
    start, end = extract(local)
    new = "".join(local.splitlines(keepends=True)[start:end])

    def patch(old):
        start, end = extract(old)
        lines = old.splitlines(keepends=True)
        return "".join(lines[:start]) + new + "".join(lines[end:])

    transform(path, patch)


local_settings = Path("app/config/settings.py").read_text(encoding="utf-8")
config_lines = [
    line
    for line in local_settings.splitlines()
    if line.startswith("    MOVIE_RECONCILIATION_")
]


def settings_patch(old):
    # An independent API release picked up a preliminary local snapshot during
    # this task. Replace only its reconciliation fields; preserve other settings.
    nodes = [
        x
        for x in ast.walk(ast.parse(old))
        if isinstance(x, ast.AnnAssign)
        and isinstance(x.target, ast.Name)
        and x.target.id.startswith("MOVIE_RECONCILIATION_")
    ]
    lines = old.splitlines(keepends=True)
    for node in sorted(nodes, key=lambda x: x.lineno, reverse=True):
        del lines[node.lineno - 1 : node.end_lineno]
    old = "".join(lines)
    anchor = "    MOVIE_DISCOVERY_REGULAR_PAGES_PER_YEAR: int = 2\n"
    assert old.count(anchor) == 1
    if "from pydantic import Field\n" not in old:
        old = "from pydantic import Field\n" + old
    return old.replace(anchor, anchor + "\n" + "\n".join(config_lines) + "\n")


transform("app/config/settings.py", settings_patch)
replace_function("app/services/movie_discovery.py", "_process_tmdb_candidate")
replace_function("app/services/tmdb/bulk_importer.py", "_process_item")
tasks = Path("app/workers/tasks.py").read_text(encoding="utf-8")
node = next(
    x
    for x in ast.walk(ast.parse(tasks))
    if isinstance(x, ast.FunctionDef) and x.name == "missing_movie_reconciliation"
)
start = min([node.lineno] + [x.lineno for x in node.decorator_list]) - 1
new_task = "".join(tasks.splitlines(keepends=True)[start : node.end_lineno])


def tasks_patch(old):
    if "def missing_movie_reconciliation(" in old:
        return old
    anchor = "CATALOGUE_RECONCILIATION_LOCK = "
    assert old.count(anchor) == 1
    return old.replace(anchor, new_task + "\n\n" + anchor)


transform("app/workers/tasks.py", tasks_patch)


def schedule_patch(old):
    if '"missing-movie-reconciliation"' in old:
        return old
    anchor = "        **_imdb_rating_refresh_entry,\n"
    assert old.count(anchor) == 1
    return old.replace(
        anchor,
        '        **({"missing-movie-reconciliation": {"task": "movies.missing_reconciliation", "schedule": max(3600, settings.MOVIE_RECONCILIATION_INTERVAL_SECONDS), "kwargs": {"dry_run": False}}} if settings.MOVIE_RECONCILIATION_ENABLED else {}),\n'
        + anchor,
    )


transform("app/workers/celery_app.py", schedule_patch)


def signal_patch(old):
    if 'if getattr(sender, "name", "") == "movies.missing_reconciliation"' in old:
        return old
    failure = '    """Persist and fan out important worker failures without affecting task handling."""\n'
    success = "def record_task_success(sender=None, **_):\n"
    assert old.count(failure) == 1 and old.count(success) == 1
    old = old.replace(
        failure,
        failure
        + '    if getattr(sender, "name", "") == "movies.missing_reconciliation" and _.get("kwargs", {}).get("dry_run", True):\n        return\n',
    )
    return old.replace(
        success,
        success
        + '    if getattr(sender, "name", "") == "movies.missing_reconciliation":\n        return\n',
    )


transform("app/workers/celery_app.py", signal_patch)
for path in [
    "app/services/movie_reconciliation.py",
    "scripts/reconcile_missing_movies.py",
]:
    dest = candidate / path
    dest.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(path, dest)
    changed.append(path)
manifest = []
patch = []
for path in dict.fromkeys(changed):
    old_path = baseline / path
    new_path = candidate / path
    old = old_path.read_bytes() if old_path.exists() else b""
    new = new_path.read_bytes()
    ast.parse(new.decode("utf-8"))
    manifest.append(
        {
            "path": path,
            "before_sha256": hashlib.sha256(old).hexdigest() if old else None,
            "after_sha256": hashlib.sha256(new).hexdigest(),
        }
    )
    patch.extend(
        difflib.unified_diff(
            old.decode("utf-8").splitlines(keepends=True),
            new.decode("utf-8").splitlines(keepends=True),
            fromfile="a/" + path,
            tofile="b/" + path,
        )
    )
(ROOT / (args.prefix + "release-scope.json")).write_text(
    json.dumps(
        {
            "deployed_by_this_task": False,
            "migration_required": False,
            "files": manifest,
        },
        indent=2,
    ),
    encoding="utf-8",
)
(ROOT / (args.prefix + "reconciliation-only.patch")).write_text(
    "".join(patch), encoding="utf-8"
)
print(
    json.dumps({"files": len(manifest), "candidate": str(candidate), "deployed": False})
)
