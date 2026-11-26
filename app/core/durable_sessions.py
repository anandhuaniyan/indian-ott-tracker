"""Primary-PostgreSQL session authority. Redis is never authentication evidence."""
import hashlib
from contextlib import contextmanager
from concurrent.futures import ThreadPoolExecutor
from functools import wraps
from threading import BoundedSemaphore

from sqlalchemy import Column, DateTime, String, Table, bindparam, func, insert, select, text, update, create_engine
from sqlalchemy.orm import sessionmaker

from app.database.base import Base
from app.database.connection import SessionLocal
from app.config.settings import settings
from app.core import revocation_fence

# Separate bounded authority connections from account-request transactions.
# PostgreSQL startup options apply on every new connection, avoiding five SET
# round trips per validation while preserving transaction isolation/deadlines.
if settings.DATABASE_URL.startswith('postgresql'):
    _engine = create_engine(
        settings.DATABASE_URL, pool_size=8, max_overflow=0, pool_pre_ping=True,
        isolation_level='READ COMMITTED',
        connect_args={'connect_timeout': 2, 'options':
                      '-c statement_timeout=1500 -c lock_timeout=1000 -c synchronous_commit=on'},
    )
    SessionLocal = sessionmaker(bind=_engine, autoflush=False)


# A paused server can stall pool pre-ping before statement_timeout applies.
# Bound callers AND outstanding work; a failed authority never exhausts all
# request threads or creates an unbounded backlog. Timed-out writes may later
# commit, but are never acknowledged to the caller as successful.
_workers = ThreadPoolExecutor(max_workers=8, thread_name_prefix="session-authority")
_slots = BoundedSemaphore(32)
AUTHORITY_TIMEOUT_SECONDS = 1.5


def _bounded(operation):
    @wraps(operation)
    def call(*args, **kwargs):
        if not _slots.acquire(blocking=False):
            raise RuntimeError("Session authority busy")
        try:
            future = _workers.submit(operation, *args, **kwargs)
        except Exception:
            _slots.release()
            raise
        future.add_done_callback(lambda _: _slots.release())
        try:
            return future.result(timeout=AUTHORITY_TIMEOUT_SECONDS)
        except TimeoutError:
            future.cancel()
            raise RuntimeError("Session authority unavailable") from None
    return call


# No bearer tokens, raw session IDs, passwords, or IP addresses are persisted.
# No FK: deleting an account must not delete security evidence; account existence
# and status are checked separately by HTTP and WebSocket authorization.
sessions = Table(
    "auth_sessions", Base.metadata,
    Column("session_hash", String(64), primary_key=True),
    Column("kind", String(8), nullable=False),
    Column("generation", String(96), nullable=False),
    Column("identity", String(96), nullable=False),
    Column("issued_at", DateTime(timezone=True), nullable=False, server_default=func.now()),
    Column("expires_at", DateTime(timezone=True), nullable=False, index=True),
    Column("revoked_at", DateTime(timezone=True)),
)

# Reuse only the immutable query structure, never an authorization result.
# Building six expression trees and their cache keys on every socket operation
# consumes CPU under concurrent traffic. Bound values and server time remain
# fresh on every execution, including the primary/storage safety predicates.
_validation_query = select(sessions.c.session_hash).where(
    sessions.c.session_hash == bindparam('checked_hash'),
    sessions.c.kind == bindparam('checked_kind'),
    sessions.c.generation == bindparam('checked_generation'),
    sessions.c.identity == bindparam('checked_identity'),
    sessions.c.revoked_at.is_(None), sessions.c.expires_at > func.now(),
)
_primary_validation_query = _validation_query.where(
    text("NOT pg_is_in_recovery() AND current_setting('fsync') = 'on'")
)


def _key(kind, sid):
    return hashlib.sha256((kind + ":" + sid).encode()).hexdigest()


@contextmanager
def _transaction(*, write=False):
    with SessionLocal() as db:
        with db.begin():
            if db.bind.dialect.name == "postgresql":
                # Reads include these primary-safety predicates in their one
                # SELECT. Writes must check them before changing ledger state.
                safe = not write or db.execute(text(
                    "SELECT NOT pg_is_in_recovery() AND current_setting('fsync') = 'on' "
                    "AND current_setting('synchronous_commit') = 'on' "
                    "AND current_setting('transaction_isolation') = 'read committed'"
                )).scalar_one()
                if not safe:
                    raise RuntimeError("Session authority is not a durable primary")
            elif db.bind.dialect.name != "sqlite" or settings.ENVIRONMENT == "production":
                raise RuntimeError("Unsupported session authority")
            yield db


@_bounded
def _issue(kind, sid, generation, identity, ttl):
    from datetime import datetime, timedelta, timezone
    revocation_fence.available()
    with _transaction(write=True) as db:
        # INSERT only. A collision must fail rather than reactivate a revoked row.
        db.execute(insert(sessions).values(
            session_hash=_key(kind, sid), kind=kind, generation=generation,
            identity=identity,
            expires_at=datetime.now(timezone.utc) + timedelta(seconds=ttl),
        ))


@_bounded
def _valid(kind, sid, generation, identity):
    try:
        if revocation_fence.denied(_key(kind, sid)):
            return False
        with _transaction() as db:
            statement = (_primary_validation_query if db.bind.dialect.name == 'postgresql'
                         else _validation_query)
            return db.execute(statement, {
                'checked_hash': _key(kind, sid), 'checked_kind': kind,
                'checked_generation': generation, 'checked_identity': identity,
            }).first() is not None
    except Exception:
        return False


def valid(kind, sid, generation, identity):
    try:
        from app.core import recovery_admission
        return recovery_admission.allowed() and _valid(kind, sid, generation, identity)
    except Exception:
        return False


@_bounded
def _revoke(kind, sid):
    # Independent commit first: a stale PostgreSQL restore cannot erase logout.
    # If PG then fails, denial is conservative and logout is NOT acknowledged.
    revocation_fence.record(_key(kind, sid))
    with _transaction(write=True) as db:
        db.execute(update(sessions).where(
            sessions.c.session_hash == _key(kind, sid),
            sessions.c.revoked_at.is_(None),
        ).values(revoked_at=func.now()))
    # Successful return means COMMIT completed. No Redis/local fallback exists.


def issue(kind, sid, generation, identity, ttl):
    from app.core import recovery_admission
    changes = recovery_admission.mutation_changes.get()
    if changes is not None:
        changes.setdefault('auth_sessions', {})[_key(kind, sid)] = 'row'
        return _issue(kind, sid, generation, identity, ttl)
    return recovery_admission.transition(
        lambda: _issue(kind, sid, generation, identity, ttl),
        {'auth_sessions': {_key(kind, sid): 'row'}},
    )


def revoke(kind, sid):
    from app.core import recovery_admission
    key = _key(kind, sid)
    return recovery_admission.transition(
        lambda: _revoke(kind, sid),
        {'auth_sessions': {key: ['revoked_at']}, 'fence': {key: 'row'}},
    )
