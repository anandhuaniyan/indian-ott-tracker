"""Inactive expiry contract evaluator. No database, network, or discovery writes.

Verified means a separately reviewed source receipt, not a confidence score.
This module deliberately does not enable the discovery expiry capability.
"""
from dataclasses import dataclass
from datetime import datetime, timezone
import re
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

AUTHORITIES = frozenset({'PROVIDER_NOTICE', 'PROVIDER_WINDOW', 'LICENSED_WINDOW', 'PROVIDER_REMOVAL'})
OFFERS = frozenset({'SUBSCRIPTION', 'RENTAL', 'PURCHASE'})


@dataclass(frozen=True)
class Evidence:
    id: str
    movie_id: int
    provider_id: int
    country: str
    offer_type: str
    assertion: str  # END or PRESENT; absence is never END
    verification: str  # VERIFIED, PENDING, REJECTED, CONFLICT
    identity_verified: bool
    scope_verified: bool
    source_type: str
    source_reference: str
    receipt_sha256: str
    reviewer_reference: str
    observed_at: datetime
    verified_at: datetime | None
    effective_end: datetime | None = None  # exclusive, aware instant only
    effective_start: datetime | None = None
    timezone_name: str | None = None
    time_interpretation: str = 'UNKNOWN'
    supersedes: str | None = None


@dataclass(frozen=True)
class Result:
    status: str
    review_required: bool
    reasons: tuple[str, ...]
    evidence_ids: tuple[str, ...]


def aware(value):
    return isinstance(value, datetime) and value.tzinfo is not None and value.utcoffset() is not None


def valid(row, now):
    if not (row.id and row.movie_id > 0 and row.provider_id > 0 and
            re.fullmatch('[A-Z]{2}', row.country) and row.country != 'ZZ' and
            row.offer_type in OFFERS and row.assertion in {'END', 'PRESENT'} and
            row.verification == 'VERIFIED' and row.identity_verified and row.scope_verified and
            row.source_type in AUTHORITIES and row.source_reference.strip() and
            re.fullmatch('[0-9a-f]{64}', row.receipt_sha256) and row.reviewer_reference.strip()):
        return False
    if not (aware(row.observed_at) and aware(row.verified_at) and
            row.observed_at <= row.verified_at <= now):
        return False
    if row.effective_start is not None and (not aware(row.effective_start) or row.effective_start > now):
        return False
    if row.assertion == 'PRESENT' and row.effective_end is not None:
        return False  # A presence observation is not an end assertion/window.
    if row.assertion == 'END':
        if not aware(row.effective_end) or row.time_interpretation != 'EXCLUSIVE_INSTANT':
            return False
        try:
            ZoneInfo(row.timezone_name or '')
        except (ZoneInfoNotFoundError, ValueError):
            return False
        if row.effective_start is not None and row.effective_start >= row.effective_end:
            return False
    return True


def classify(rows, *, movie_id, country, now, provider_id=None, offer_type='SUBSCRIPTION'):
    """Evaluate a complete supplied snapshot; never infer missing-provider coverage.

    Supersession must explicitly link a strictly later verified receipt in the
    identical offer scope. Unlinked disagreement remains reviewable. A verified
    present provider prevents country-wide expiry, even when another conflicts.
    """
    if not aware(now):
        raise ValueError('An aware evaluation instant is required')
    if not re.fullmatch('[A-Z]{2}', country) or country == 'ZZ' or offer_type not in OFFERS:
        raise ValueError('Explicit normalized country and offer type required')
    scoped = [r for r in rows if r.movie_id == movie_id and r.country == country and
              r.offer_type == offer_type and (provider_id is None or r.provider_id == provider_id)]
    ids = tuple(sorted(r.id for r in scoped))
    if len(ids) != len(set(ids)):
        return Result('unknown', True, ('duplicate evidence identity',), ids)
    by_id = {r.id: r for r in scoped}
    accepted = {r.id: r for r in scoped if valid(r, now)}
    removed = set()
    bad_providers = {r.provider_id for r in scoped if r.verification == 'CONFLICT' or
                     (r.verification == 'VERIFIED' and r.id not in accepted)}
    reasons = []
    for row in accepted.values():
        if row.supersedes:
            old = by_id.get(row.supersedes)
            if (old is None or old.id not in accepted or old.provider_id != row.provider_id or
                    old.verified_at >= row.verified_at or old.observed_at >= row.observed_at):
                bad_providers.add(row.provider_id)
                reasons.append('invalid supersession')
            else:
                removed.add(old.id)
    states = []
    for provider in sorted({r.provider_id for r in scoped}):
        current = [r for r in accepted.values() if r.provider_id == provider and r.id not in removed]
        ends = [r for r in current if r.assertion == 'END']
        present = any(r.assertion == 'PRESENT' for r in current)
        end_values = {r.effective_end.astimezone(timezone.utc) for r in ends}
        if provider in bad_providers or len(end_values) > 1 or (present and any(r.effective_end <= now for r in ends)):
            states.append('conflict')
        elif present:
            states.append('available_now')
        elif ends and all(r.effective_end <= now for r in ends):
            states.append('expired')
        else:
            states.append('unknown')
    conflict = 'conflict' in states
    if conflict:
        reasons.append('unresolved scoped evidence conflict')
    if 'available_now' in states:
        status = 'available_now'
    elif conflict or not states or 'unknown' in states:
        status = 'unknown'
    else:
        status = 'expired'
    return Result(status, conflict, tuple(sorted(set(reasons))), ids)
