"""Invented receipts only; no provider collection or configured database access."""
from dataclasses import asdict, replace
from datetime import datetime, timedelta, timezone
import importlib.util
from pathlib import Path

import pytest
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql
from sqlalchemy.schema import CreateTable
from app.services.movie_expiry_evidence import Evidence, classify

NOW = datetime(2026, 1, 20, 12, tzinfo=timezone.utc)


def receipt(**changes):
    data = dict(id='synthetic-end', movie_id=1, provider_id=1, country='IN',
        offer_type='SUBSCRIPTION', assertion='END', verification='VERIFIED',
        identity_verified=True, scope_verified=True, source_type='PROVIDER_WINDOW',
        source_reference='synthetic://receipt/not-a-real-title', receipt_sha256='a' * 64,
        reviewer_reference='synthetic-review-only', observed_at=NOW-timedelta(days=3),
        verified_at=NOW-timedelta(days=2), effective_end=NOW,
        timezone_name='UTC', time_interpretation='EXCLUSIVE_INSTANT')
    return Evidence(**(data | changes))


def evaluate(rows, **changes):
    return classify(rows, **(dict(movie_id=1, country='IN', now=NOW) | changes))


def test_exact_boundary():
    row = receipt()
    assert evaluate([row], now=NOW-timedelta(microseconds=1)).status == 'unknown'
    assert evaluate([row]).status == 'expired'
    assert evaluate([row], now=NOW+timedelta(microseconds=1)).status == 'expired'


@pytest.mark.parametrize('changes', [
    {'effective_end': None}, {'effective_end': NOW.replace(tzinfo=None)},
    {'timezone_name': None}, {'timezone_name': 'Unknown/Nowhere'},
    {'time_interpretation': 'LAST_DAY_UNRESOLVED'}, {'identity_verified': False},
    {'scope_verified': False}, {'verification': 'PENDING'}, {'verification': 'REJECTED'},
    {'source_type': 'AGGREGATOR'}, {'source_reference': ''}, {'receipt_sha256': 'bad'},
    {'reviewer_reference': ''}, {'observed_at': NOW+timedelta(days=1)},
    {'verified_at': None}, {'verified_at': NOW+timedelta(days=1)},
    {'verified_at': NOW-timedelta(days=4)}, {'observed_at': NOW.replace(tzinfo=None)},
    {'effective_start': NOW+timedelta(days=1)}, {'effective_start': NOW},
    {'assertion': 'ABSENT'}, {'provider_id': 0},
])
def test_insufficient_evidence_never_expires(changes):
    assert evaluate([receipt(**changes)]).status == 'unknown'


@pytest.mark.parametrize('changes', [{'movie_id': 2}, {'country': 'SG'},
    {'country': 'in'}, {'offer_type': 'RENTAL'}, {'offer_type': 'PURCHASE'}])
def test_scopes_do_not_leak(changes):
    assert evaluate([receipt(**changes)]).status == 'unknown'


@pytest.mark.parametrize('offer', ['SUBSCRIPTION', 'RENTAL', 'PURCHASE'])
def test_explicit_offer_scope(offer):
    assert evaluate([receipt(offer_type=offer)], offer_type=offer).status == 'expired'


def test_provider_isolation_and_aggregate():
    ended = receipt()
    present = receipt(id='present-other', provider_id=2, assertion='PRESENT', effective_end=None)
    assert evaluate([ended, present], provider_id=1).status == 'expired'
    assert evaluate([ended, present], provider_id=2).status == 'available_now'
    assert evaluate([ended, present]).status == 'available_now'
    assert evaluate([ended], provider_id=2).status == 'unknown'
    assert evaluate([ended, receipt(id='other-unknown', provider_id=2, effective_end=None)]).status == 'unknown'


def test_explicit_supersession_preserves_audit():
    end = receipt()
    present = receipt(id='new', assertion='PRESENT', effective_end=None,
        observed_at=NOW-timedelta(hours=2), verified_at=NOW-timedelta(hours=1), supersedes=end.id)
    rows = [end, present]
    assert evaluate(rows).status == 'available_now'
    assert len(rows) == 2 and rows[0] == end
    assert evaluate(list(reversed(rows))) == evaluate(rows)


def test_unlinked_disagreement_is_reviewable():
    result = evaluate([receipt(), receipt(id='present', assertion='PRESENT', effective_end=None)])
    assert result.status == 'unknown' and result.review_required


def test_other_present_provider_prevents_aggregate_expiry_but_keeps_review_flag():
    result = evaluate([receipt(), receipt(id='conflict', assertion='PRESENT', effective_end=None),
        receipt(id='other', provider_id=2, assertion='PRESENT', effective_end=None)])
    assert result.status == 'available_now' and result.review_required


def test_different_end_instants_conflict():
    result = evaluate([receipt(), receipt(id='different', effective_end=NOW-timedelta(days=1))])
    assert result.status == 'unknown' and result.review_required


@pytest.mark.parametrize('changes', [
    {'supersedes': 'missing'}, {'provider_id': 2}, {'country': 'SG'},
    {'offer_type': 'RENTAL'}, {'verified_at': NOW-timedelta(days=2)},
    {'observed_at': NOW-timedelta(days=3)},
])
def test_invalid_supersession_cannot_erase_end(changes):
    old = receipt()
    new = receipt(id='new', assertion='PRESENT', effective_end=None, supersedes=old.id,
        observed_at=NOW-timedelta(hours=2), verified_at=NOW-timedelta(hours=1))
    new = replace(new, **changes)
    if new.country != 'IN' or new.offer_type != 'SUBSCRIPTION':
        assert evaluate([old, new]).status == 'expired'
    else:
        assert evaluate([old, new]).status == 'unknown'
        assert evaluate([old, new]).review_required


def test_explicit_conflict_and_duplicates():
    assert evaluate([receipt(verification='CONFLICT')]).review_required
    assert evaluate([receipt(), receipt()]).status == 'unknown'
    assert evaluate([]).status == 'unknown'


def test_equivalent_offset_instants_and_order():
    offset = timezone(timedelta(hours=5, minutes=30))
    row = receipt(id='offset', effective_end=NOW.astimezone(offset), timezone_name='Asia/Kolkata')
    assert evaluate([row]).status == 'expired'
    assert evaluate([row, receipt()]).status == 'expired'  # equivalent instants


def test_pending_cannot_supersede_verified_and_future_extension_is_not_presence():
    old = receipt()
    pending = receipt(id='pending', assertion='PRESENT', effective_end=None,
        verification='PENDING', supersedes=old.id)
    assert evaluate([old, pending]).status == 'expired'
    extension = receipt(id='extension', effective_end=NOW+timedelta(days=1),
        observed_at=NOW-timedelta(hours=2), verified_at=NOW-timedelta(hours=1), supersedes=old.id)
    assert evaluate([old, extension]).status == 'unknown'


def test_country_specific_conflict_and_expiry():
    rows = [receipt(), receipt(id='sg', country='SG', effective_end=NOW+timedelta(days=1)),
            receipt(id='other-conflict', country='SG', verification='CONFLICT')]
    assert evaluate(rows).status == 'expired'
    assert not evaluate(rows).review_required
    assert evaluate(rows, country='SG').status == 'unknown'
    assert evaluate(rows, country='SG').review_required


def test_presence_with_an_ignored_end_is_rejected():
    result = evaluate([receipt(assertion='PRESENT')])
    assert result.status == 'unknown' and result.review_required


@pytest.mark.parametrize('args', [{'now': NOW.replace(tzinfo=None)}, {'country': 'ALL'},
    {'country': 'ZZ'}, {'offer_type': 'UNKNOWN'}])
def test_invalid_evaluation_scope_rejected(args):
    with pytest.raises(ValueError):
        evaluate([], **args)


def schema_module():
    path = Path(__file__).resolve().parents[1]/'ops/tv-series-phase44/schema.py'
    spec = importlib.util.spec_from_file_location('expiry_schema', path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_standalone_migration_roundtrip_and_history_guard():
    module = schema_module()
    engine = sa.create_engine('sqlite:///:memory:')
    with engine.begin() as connection:
        connection.exec_driver_sql('PRAGMA foreign_keys=ON')
        connection.exec_driver_sql('CREATE TABLE movies (id INTEGER PRIMARY KEY, title TEXT)')
        connection.exec_driver_sql('CREATE TABLE ott_platforms (id INTEGER PRIMARY KEY)')
        connection.exec_driver_sql("INSERT INTO movies VALUES (1, 'Synthetic sentinel')")
        connection.exec_driver_sql('INSERT INTO ott_platforms VALUES (1)')
        module.upgrade(connection)
        table = sa.Table('movie_expiry_evidence', sa.MetaData(), autoload_with=connection)
        connection.execute(table.insert().values(**asdict(receipt())))
        with pytest.raises(sa.exc.IntegrityError):
            connection.execute(table.insert().values(**asdict(receipt(id='foreign', movie_id=999))))
        with pytest.raises(sa.exc.IntegrityError):
            connection.execute(table.insert().values(**asdict(receipt(id='invalid', offer_type='UNKNOWN'))))
        with pytest.raises(RuntimeError, match='Nonempty audit history'):
            module.downgrade(connection)
        assert connection.execute(sa.select(table.c.receipt_sha256)).scalar_one() == 'a'*64
        # Clear only the invented fixture to exercise empty-schema rollback.
        connection.execute(table.delete())
        module.downgrade(connection)
        assert 'movie_expiry_evidence' not in sa.inspect(connection).get_table_names()
        assert connection.exec_driver_sql('SELECT title FROM movies').scalar_one() == 'Synthetic sentinel'
        module.upgrade(connection)
        module.downgrade(connection)
    engine.dispose()


def test_postgres_ddl_compiles_without_connection():
    meta = sa.MetaData()
    sa.Table('movies', meta, sa.Column('id', sa.Integer, primary_key=True))
    sa.Table('ott_platforms', meta, sa.Column('id', sa.Integer, primary_key=True))
    table = schema_module().definition(meta)
    ddl = str(CreateTable(table).compile(dialect=postgresql.dialect()))
    assert 'TIMESTAMP WITH TIME ZONE' in ddl and 'ON DELETE RESTRICT' in ddl
