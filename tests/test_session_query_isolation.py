"""Reused query structures must never reuse an earlier authorization verdict."""
import pytest
from sqlalchemy import update
from app.core import durable_sessions as ledger


@pytest.mark.parametrize('field', ['kind', 'generation', 'identity', 'sid'])
def test_query_reuse_does_not_accept_changed_identity(field):
    arguments={'kind':'user','sid':'synthetic-binding','generation':'legacy','identity':'1:0'}
    ledger.issue(**arguments,ttl=3600)
    assert ledger.valid(**arguments)
    changed={**arguments,field:"' OR 1=1 --"}
    assert not ledger.valid(**changed)
    assert ledger.valid(**arguments)


def test_query_reuse_observes_database_expiry_without_fence_change():
    from datetime import datetime,timedelta,timezone
    arguments=('user','synthetic-expiry','legacy','1:0')
    ledger.issue(*arguments,3600)
    assert ledger.valid(*arguments)
    with ledger.SessionLocal.begin() as db:
        db.execute(update(ledger.sessions).values(expires_at=datetime.now(timezone.utc)-timedelta(seconds=1)))
    assert not ledger.valid(*arguments)
