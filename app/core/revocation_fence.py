"""Independent, append-only revocation evidence; never restore with PG/Redis.

Single-host local-filesystem implementation. All API processes must share this
storage. Missing/unverifiable storage is an error, never an empty denylist.
"""
import os
from pathlib import Path
import re
import sqlite3
import threading
from contextlib import contextmanager

_local = threading.local()


def _configuration():
    name = os.environ.get('AUTH_REVOCATION_FENCE_PATH', '')
    identity = os.environ.get('AUTH_REVOCATION_FENCE_ID', '')
    path = Path(name)
    if not name or not path.is_absolute() or not re.fullmatch(r'[A-Za-z0-9_-]{16,96}', identity):
        raise RuntimeError('Independent revocation fence configuration required')
    if path.is_symlink():
        raise RuntimeError('Invalid revocation fence path')
    return path, identity


@contextmanager
def connection():
    path, identity = _configuration()
    info = path.stat()
    if not os.access(path, os.R_OK | os.W_OK):
        raise RuntimeError('Revocation fence storage unavailable')
    fingerprint = (str(path), info.st_dev, info.st_ino, identity)
    cached = getattr(_local, 'connection', None)
    # mode=rw: loss of the file must never silently initialize a fresh fence.
    if cached is None or cached[0] != fingerprint:
        if cached is not None:
            try:
                cached[1].close()
            except sqlite3.Error:
                pass  # Old/unlinked storage is discarded, never consulted.
        db = sqlite3.connect(path.as_uri() + '?mode=rw', uri=True, timeout=0.25,
                             isolation_level=None)
        db.execute('PRAGMA synchronous=FULL')
        _local.connection = (fingerprint, db)
    else:
        db = cached[1]
    try:
        if db.execute('PRAGMA journal_mode').fetchone()[0] != 'wal':
            raise RuntimeError('Unsafe revocation fence journal')
        if db.execute('SELECT format, identity FROM fence_metadata').fetchall() != [(1, identity)]:
            raise RuntimeError('Unverified revocation fence identity')
        yield db
    finally:
        # Autocommit reads leave no pinned snapshot. Reuse the connection only;
        # every caller rechecks file identity/access and reads current evidence.
        if db.in_transaction:
            db.rollback()


def available():
    with connection():
        pass


def denied(session_hash):
    with connection() as db:
        return db.execute('SELECT 1 FROM revoked WHERE session_hash=?', (session_hash,)).fetchone() is not None


def record(session_hash):
    with connection() as db:
        # Never delete or update denial evidence. Concurrent retries are safe.
        try:
            db.execute('BEGIN IMMEDIATE')
            db.execute('INSERT OR IGNORE INTO revoked(session_hash) VALUES (?)', (session_hash,))
            db.commit()
        except Exception:
            db.rollback()
            raise


def provision():
    """Explicit operator action only; no application-path auto-provisioning."""
    path, identity = _configuration()
    descriptor = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    os.close(descriptor)
    try:
        db = sqlite3.connect(path)
        try:
            db.execute('PRAGMA journal_mode=WAL')
            db.execute('PRAGMA synchronous=FULL')
            with db:
                db.execute('CREATE TABLE fence_metadata (format INTEGER NOT NULL, identity TEXT NOT NULL)')
                db.execute('INSERT INTO fence_metadata VALUES (1, ?)', (identity,))
                db.execute('CREATE TABLE revoked (session_hash TEXT PRIMARY KEY CHECK(length(session_hash)=64)) WITHOUT ROWID')
        finally:
            db.close()
        # Retain the directory entry as well as SQLite's committed contents.
        if os.name != 'nt':
            fd = os.open(path.parent, os.O_RDONLY | os.O_DIRECTORY)
            try:
                os.fsync(fd)
            finally:
                os.close(fd)
    except Exception:
        # Preserve partial evidence for investigation; never retry with empty state.
        raise RuntimeError('Revocation fence provisioning failed') from None


if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=['provision', 'verify'])
    args = parser.parse_args()
    provision() if args.action == 'provision' else available()
