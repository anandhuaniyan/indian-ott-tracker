"""Recovery fence semantics using exclusively per-test synthetic storage."""
import os
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import subprocess
import sys

import pytest
from sqlalchemy import update
from app.core import durable_sessions as ledger, revocation_fence as fence


@pytest.mark.parametrize('kind', ['user', 'admin'])
def test_stale_postgres_cannot_remove_independent_revocation(kind):
    ledger.issue(kind, 'snapshot-cookie', 'legacy', '1:0', 3600)
    ledger.revoke(kind, 'snapshot-cookie')
    # Restore the old valid row, as an older PostgreSQL snapshot would do.
    with ledger.SessionLocal.begin() as db:
        db.execute(update(ledger.sessions).values(revoked_at=None))
    assert not ledger.valid(kind, 'snapshot-cookie', 'legacy', '1:0')


def test_other_valid_sessions_are_preserved():
    ledger.issue('user', 'revoked', 'legacy', '1:0', 3600)
    ledger.issue('user', 'preserved', 'legacy', '1:0', 3600)
    ledger.revoke('user', 'revoked')
    assert ledger.valid('user', 'preserved', 'legacy', '1:0')


@pytest.mark.parametrize('fault', ['missing', 'identity', 'journal', 'configuration'])
def test_unverified_fence_fails_closed(monkeypatch, fault):
    ledger.issue('user', 'before-failure', 'legacy', '1:0', 3600)
    if fault == 'missing':
        Path(os.environ['AUTH_REVOCATION_FENCE_PATH']).unlink()
    elif fault == 'identity':
        monkeypatch.setenv('AUTH_REVOCATION_FENCE_ID', 'different-fence-identity')
    elif fault == 'configuration':
        monkeypatch.delenv('AUTH_REVOCATION_FENCE_PATH')
    else:
        import sqlite3
        path = Path(os.environ['AUTH_REVOCATION_FENCE_PATH'])
        replacement = path.with_suffix('.replacement')
        with sqlite3.connect(path) as original, sqlite3.connect(replacement) as db:
            original.backup(db)
            db.execute('PRAGMA journal_mode=DELETE')
        os.replace(replacement, path)
    assert not ledger.valid('user', 'before-failure', 'legacy', '1:0')
    with pytest.raises(Exception):
        ledger.issue('user', 'new', 'legacy', '1:0', 3600)
    with pytest.raises(Exception):
        ledger.revoke('user', 'before-failure')


def test_pg_failure_does_not_erase_fence(monkeypatch):
    ledger.issue('user', 'pg-failure', 'legacy', '1:0', 3600)
    original = ledger.SessionLocal
    monkeypatch.setattr(ledger, 'SessionLocal', lambda: (_ for _ in ()).throw(RuntimeError('QA outage')))
    with pytest.raises(RuntimeError):
        ledger.revoke('user', 'pg-failure')
    monkeypatch.setattr(ledger, 'SessionLocal', original)
    assert not ledger.valid('user', 'pg-failure', 'legacy', '1:0')


def test_concurrent_idempotent_revocation_and_process_replacement():
    keys = [ledger._key('user', str(i)) for i in range(32)]
    with ThreadPoolExecutor(max_workers=8) as workers:
        list(workers.map(fence.record, keys + keys))
    assert all(fence.denied(key) for key in keys)
    program = 'from app.core import revocation_fence as f; import sys; assert f.denied(sys.argv[1])'
    subprocess.run([sys.executable, '-c', program, keys[0]], check=True, capture_output=True, timeout=10)


def test_existing_fence_cannot_be_reinitialized():
    fence.record('a' * 64)
    with pytest.raises(FileExistsError):
        fence.provision()
    assert fence.denied('a' * 64)


def test_reused_connection_observes_other_process_commit():
    key = 'b' * 64
    assert not fence.denied(key)  # Open and reuse the same reader connection.
    program = 'from app.core import revocation_fence as f; import sys; f.record(sys.argv[1])'
    subprocess.run([sys.executable, '-c', program, key], check=True, capture_output=True, timeout=10)
    assert fence.denied(key)
