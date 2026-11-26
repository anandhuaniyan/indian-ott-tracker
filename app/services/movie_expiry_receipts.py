"""Offline receipt checks; no source adapter, persistence, or enabled capability.

There are no qualified real sources. HMAC below authenticates a test reviewer
attestation, not a provider response. Synthetic success never emits VERIFIED.
"""
from dataclasses import asdict, dataclass
from datetime import datetime, timedelta, timezone
import hashlib
import hmac
import json
import re
from urllib.parse import urlsplit
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from app.services.movie_expiry_evidence import aware

QUALIFIED_SOURCES = ()  # Intentionally empty; documentation is not qualification.


@dataclass(frozen=True)
class Receipt:
    id: str
    source_id: str
    movie_id: int
    provider_id: int
    provider_movie_id: str
    country: str
    offer_type: str
    source_reference: str
    observed_at: datetime
    verified_at: datetime
    effective_end: datetime
    timezone_name: str
    time_interpretation: str
    content_sha256: str
    verification_method: str
    supersedes: str | None = None


@dataclass(frozen=True)
class SyntheticPolicy:
    """Fixture-only trust/mapping input. Never qualifies a real provider."""
    source_id: str
    provider_id: int
    country: str
    source_reference: str
    movie_mapping: tuple[tuple[str, int], ...]
    permission_reference: str
    max_age: timedelta = timedelta(hours=24)


@dataclass(frozen=True)
class Outcome:
    code: str
    accepted_for_ingestion: bool = False
    source_confidence: str = 'UNQUALIFIED'


def canonical_bytes(receipt):
    fields = asdict(receipt)
    for key in ('observed_at', 'verified_at', 'effective_end'):
        value = fields[key]
        if not aware(value):
            raise ValueError('Aware timestamps required')
        fields[key] = value.astimezone(timezone.utc).isoformat()
    return json.dumps(fields, sort_keys=True, separators=(',', ':'), ensure_ascii=True).encode('ascii')


def fixture_signature(receipt, reviewer_key):
    """Test reviewer signature over every field, including capture fingerprint."""
    return hmac.new(reviewer_key, canonical_bytes(receipt), hashlib.sha256).hexdigest()


def verify(receipt, content, *, now, signature='', reviewer_key=b'', policy=None, history=()):
    """Pure negative boundary plus fixture verification; never marks real evidence valid.

    History must be an already validated, complete fixture history. A real adapter
    would also need authenticated capture, a trusted mapping/permission registry,
    independent recheck and durable append-only review storage. None is supplied.
    """
    if content is None:
        return Outcome('SOURCE_UNAVAILABLE')
    if type(policy) is not SyntheticPolicy:
        return Outcome('UNQUALIFIED_SOURCE')
    # Fixture policies are restricted to reserved .test hosts, not provider URLs.
    try:
        url = urlsplit(receipt.source_reference)
        allowed = urlsplit(policy.source_reference)
    except ValueError:
        return Outcome('SOURCE_SCOPE_MISMATCH')
    if (not allowed.hostname or
            not allowed.hostname.endswith('.test') or allowed.scheme != 'https' or
            not policy.permission_reference.startswith('synthetic:')):
        return Outcome('UNQUALIFIED_SOURCE')
    if (receipt.source_id != policy.source_id or receipt.provider_id != policy.provider_id or
            receipt.source_reference != policy.source_reference or url.scheme != 'https' or
            url.username or url.password or url.query or url.fragment or url.netloc != allowed.netloc):
        return Outcome('SOURCE_SCOPE_MISMATCH')
    if not re.fullmatch('[A-Z]{2}', receipt.country) or receipt.country != policy.country or receipt.country == 'ZZ':
        return Outcome('TERRITORY_MISMATCH')
    mapping = [mid for external, mid in policy.movie_mapping if external == receipt.provider_movie_id]
    if len(mapping) != 1 or mapping[0] != receipt.movie_id or receipt.movie_id <= 0:
        return Outcome('AMBIGUOUS_IDENTITY')
    if receipt.offer_type not in {'SUBSCRIPTION', 'RENTAL', 'PURCHASE'}:
        return Outcome('UNKNOWN_OFFER')
    if not receipt.id or not aware(now) or not all(aware(t) for t in (receipt.observed_at, receipt.verified_at, receipt.effective_end)):
        return Outcome('INVALID_TIMESTAMP')
    if (policy.max_age <= timedelta(0) or not receipt.observed_at <= receipt.verified_at <= now or
            now - receipt.observed_at > policy.max_age):
        return Outcome('STALE_OR_CONFLICTING_TIMESTAMP')
    try:
        ZoneInfo(receipt.timezone_name)
    except (ValueError, ZoneInfoNotFoundError):
        return Outcome('UNKNOWN_TIMEZONE')
    if receipt.time_interpretation != 'EXCLUSIVE_INSTANT':
        return Outcome('UNRESOLVED_BOUNDARY')
    if receipt.verification_method != 'SYNTHETIC_REVIEW_HMAC' or len(reviewer_key) < 32:
        return Outcome('MISSING_REVIEW_ATTESTATION')
    if (not isinstance(content, bytes) or not re.fullmatch('[0-9a-f]{64}', receipt.content_sha256) or
            not hmac.compare_digest(hashlib.sha256(content).hexdigest(), receipt.content_sha256)):
        return Outcome('CONTENT_TAMPERED')
    expected = fixture_signature(receipt, reviewer_key)
    if not hmac.compare_digest(signature, expected):
        return Outcome('REVIEW_ATTESTATION_MISMATCH')
    if any(old.id == receipt.id for old in history):
        return Outcome('DUPLICATE_RECEIPT')
    scope = lambda r: (r.source_id, r.movie_id, r.provider_id, r.country, r.offer_type)
    if any(scope(old) == scope(receipt) and old.content_sha256 == receipt.content_sha256 and
           old.effective_end == receipt.effective_end for old in history):
        return Outcome('DUPLICATE_CAPTURE')
    if any(scope(old) == scope(receipt) and old.supersedes == receipt.id for old in history):
        return Outcome('SUPERSEDED_RECEIPT')
    if receipt.supersedes:
        matches = [old for old in history if old.id == receipt.supersedes]
        if (len(matches) != 1 or scope(matches[0]) != scope(receipt) or
                matches[0].observed_at >= receipt.observed_at or matches[0].verified_at >= receipt.verified_at):
            return Outcome('INVALID_SUPERSESSION')
        if any(old.supersedes == receipt.supersedes for old in history):
            return Outcome('SUPERSESSION_FORK')
    elif any(scope(old) == scope(receipt) and old.effective_end != receipt.effective_end for old in history):
        return Outcome('UNRESOLVED_CONFLICT')
    return Outcome('TEST_ONLY_VALID', source_confidence='SYNTHETIC_ONLY')
