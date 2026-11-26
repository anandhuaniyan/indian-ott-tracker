"""Fixture reviewer attestations, never genuine provider qualification."""
from dataclasses import replace
from datetime import datetime, timedelta, timezone
import hashlib
import pytest

from app.services.movie_expiry_receipts import (
    Receipt, SyntheticPolicy, QUALIFIED_SOURCES, verify, fixture_signature,
)

NOW = datetime(2026, 1, 20, 12, tzinfo=timezone.utc)
CONTENT = b'Synthetic provider-scoped end assertion; no actual movie facts'
KEY = b'synthetic-reviewer-test-key-only!!'
POLICY = SyntheticPolicy('fixture', 1, 'IN', 'https://provider.test/receipt',
    (('movie-fixture', 1),), 'synthetic:permitted-fixture')


def receipt(**changes):
    data = dict(id='receipt-1', source_id='fixture', movie_id=1, provider_id=1,
        provider_movie_id='movie-fixture', country='IN', offer_type='SUBSCRIPTION',
        source_reference=POLICY.source_reference, observed_at=NOW-timedelta(hours=2),
        verified_at=NOW-timedelta(hours=1), effective_end=NOW, timezone_name='UTC',
        time_interpretation='EXCLUSIVE_INSTANT', content_sha256=hashlib.sha256(CONTENT).hexdigest(),
        verification_method='SYNTHETIC_REVIEW_HMAC')
    return Receipt(**(data | changes))


def check(row=None, **changes):
    row = row or receipt()
    # Deliberately sign only aware inputs; malformed receipts must fail before signing.
    try:
        signature = fixture_signature(row, KEY)
    except ValueError:
        signature = ''
    args = dict(now=NOW, signature=signature, reviewer_key=KEY, policy=POLICY)
    content = changes.pop('content', CONTENT)
    return verify(row, content, **(args | changes))


def test_authentic_fixture_attestation_is_not_real_evidence():
    outcome = check()
    assert outcome.code == 'TEST_ONLY_VALID'
    assert outcome.source_confidence == 'SYNTHETIC_ONLY'
    assert not outcome.accepted_for_ingestion
    assert QUALIFIED_SOURCES == ()
    assert verify(receipt(), CONTENT, now=NOW).code == 'UNQUALIFIED_SOURCE'


@pytest.mark.parametrize('changes,code', [
    ({'source_id': 'netflix'}, 'SOURCE_SCOPE_MISMATCH'),
    ({'provider_id': 2}, 'SOURCE_SCOPE_MISMATCH'),
    ({'source_reference': 'https://provider.test.evil.example/receipt'}, 'SOURCE_SCOPE_MISMATCH'),
    ({'source_reference': 'https://user:secret@provider.test/receipt'}, 'SOURCE_SCOPE_MISMATCH'),
    ({'source_reference': 'https://provider.test/receipt?token=forbidden'}, 'SOURCE_SCOPE_MISMATCH'),
    ({'source_reference': 'https://[invalid'}, 'SOURCE_SCOPE_MISMATCH'),
    ({'country': ''}, 'TERRITORY_MISMATCH'),
    ({'country': 'SG'}, 'TERRITORY_MISMATCH'),
    ({'country': 'ZZ'}, 'TERRITORY_MISMATCH'),
    ({'movie_id': 2}, 'AMBIGUOUS_IDENTITY'),
    ({'provider_movie_id': ''}, 'AMBIGUOUS_IDENTITY'),
    ({'offer_type': 'UNKNOWN'}, 'UNKNOWN_OFFER'),
    ({'observed_at': NOW+timedelta(hours=1)}, 'STALE_OR_CONFLICTING_TIMESTAMP'),
    ({'verified_at': NOW-timedelta(hours=3)}, 'STALE_OR_CONFLICTING_TIMESTAMP'),
    ({'verified_at': NOW+timedelta(hours=1)}, 'STALE_OR_CONFLICTING_TIMESTAMP'),
    ({'observed_at': NOW-timedelta(days=2)}, 'STALE_OR_CONFLICTING_TIMESTAMP'),
    ({'effective_end': NOW.replace(tzinfo=None)}, 'INVALID_TIMESTAMP'),
    ({'timezone_name': 'Unknown/Zone'}, 'UNKNOWN_TIMEZONE'),
    ({'time_interpretation': 'LAST_DAY_UNRESOLVED'}, 'UNRESOLVED_BOUNDARY'),
    ({'verification_method': 'HASH_ONLY'}, 'MISSING_REVIEW_ATTESTATION'),
    ({'content_sha256': 'b'*64}, 'CONTENT_TAMPERED'),
])
def test_negative_receipts(changes, code):
    result = check(receipt(**changes))
    assert result.code == code and not result.accepted_for_ingestion


def test_ambiguous_identity_mapping():
    assert check(policy=replace(POLICY, movie_mapping=(('movie-fixture', 1), ('movie-fixture', 2)))).code == 'AMBIGUOUS_IDENTITY'


def test_hash_cannot_authenticate_source_or_reviewer():
    assert check(signature='0'*64).code == 'REVIEW_ATTESTATION_MISMATCH'
    assert check(reviewer_key=b'other-reviewer-with-32-byte-key!!!').code == 'REVIEW_ATTESTATION_MISMATCH'
    assert check(content=CONTENT+b'tampered').code == 'CONTENT_TAMPERED'
    row = receipt()
    changed = replace(row, country='SG')
    assert check(changed, signature=fixture_signature(row, KEY), policy=replace(POLICY, country='SG')).code == 'REVIEW_ATTESTATION_MISMATCH'


@pytest.mark.parametrize('policy', [None, object(),
    replace(POLICY, source_reference='https://www.netflix.com/tudum/articles/whats-leaving-netflix'),
    replace(POLICY, permission_reference=''),
])
def test_no_real_source_or_unpermitted_policy_can_be_qualified(policy):
    assert check(policy=policy).code == 'UNQUALIFIED_SOURCE'


def test_unavailable_source_is_not_absence_or_expiry():
    result = check(content=None)
    assert result.code == 'SOURCE_UNAVAILABLE' and not result.accepted_for_ingestion


def test_duplicates_and_explicit_supersession():
    old = receipt()
    assert check(history=(old,)).code == 'DUPLICATE_RECEIPT'
    assert check(receipt(id='copy'), history=(old,)).code == 'DUPLICATE_CAPTURE'
    newer = receipt(id='new', observed_at=NOW-timedelta(minutes=30),
        verified_at=NOW-timedelta(minutes=20), effective_end=NOW+timedelta(days=1))
    assert check(newer, history=(old,)).code == 'UNRESOLVED_CONFLICT'
    assert check(replace(newer, supersedes=old.id), history=(old,)).code == 'TEST_ONLY_VALID'
    assert check(replace(newer, supersedes='missing'), history=(old,)).code == 'INVALID_SUPERSESSION'
    foreign = replace(old, provider_id=2)
    assert check(replace(newer, supersedes=old.id), history=(foreign,)).code == 'INVALID_SUPERSESSION'
    successor = replace(newer, supersedes=old.id)
    fork = replace(successor, id='fork', effective_end=NOW+timedelta(days=2))
    assert check(fork, history=(old, successor)).code == 'SUPERSESSION_FORK'
    assert check(old, history=(successor,)).code == 'SUPERSEDED_RECEIPT'


@pytest.mark.parametrize('offset', [-1, 0, 1])
def test_review_not_confused_with_expiration_boundary(offset):
    # Receipt integrity holds on either side of end; status policy is separate.
    result = check(now=NOW+timedelta(microseconds=offset))
    assert result.code == 'TEST_ONLY_VALID' and not result.accepted_for_ingestion


def test_equivalent_instants_have_same_canonical_signature():
    row = receipt()
    offset = timezone(timedelta(hours=5, minutes=30))
    assert fixture_signature(row, KEY) == fixture_signature(replace(row,
        effective_end=row.effective_end.astimezone(offset)), KEY)
