"""Read-only TV evidence predicates shared by catalogue and scoped details.

Release events describe schedules, not observed availability. Historical raw
offers remain stored; only a valid current projection may expose a watch link.
"""
from datetime import datetime, timezone

from sqlalchemy import and_, case, func, or_, select

from app.models.ott_platform import OttPlatform as P
from app.models.series import (
    SeriesAvailabilityObservation as A, SeriesOffer as O,
    SeriesOfferDecision as D, SeriesReleaseEvent as E, SeriesSubject as S,
)
from app.models.tv_show import TVShow


def offer_status(now):
    valid = and_(
        P.is_active.is_(True), D.decision == 'ACCEPT', A.complete.is_(True),
        A.subject_id == O.subject_id, A.provider_id == O.provider_id,
        A.country == O.country, A.offer_type == O.offer_type, A.state == O.state,
        A.observed_at <= now, O.checked_at <= now,
        or_(D.manual_override_expires_at.is_(None), D.manual_override_expires_at > now),
    )
    # CASE(valid, ...) deliberately treats SQL NULL/missing joins as untrusted.
    return case((valid, case(
        (O.state == 'ABSENT', 'absent'),
        (and_(O.state == 'PRESENT', O.effective_end.is_not(None), O.effective_end <= now), 'expired'),
        (and_(O.state == 'PRESENT', O.effective_start > now), 'coming_soon'),
        (O.state == 'PRESENT', 'available_now'),
        else_='unknown',
    )), else_='unknown')


def subject_status(subject_scope, country, provider=None, now=None):
    now = now or datetime.now(timezone.utc)
    scope = [subject_scope, O.country == country, P.is_active.is_(True)]
    if provider:
        norm_prov = provider.strip().lower()
        scope.append(
            or_(
                P.slug == norm_prov,
                func.lower(P.name) == norm_prov,
                func.replace(func.lower(P.name), " ", "") == norm_prov.replace("-", "").replace(" ", ""),
            )
        )
    query = (select(O.id).join(S, S.id == O.subject_id)
             .join(P, P.id == O.provider_id)
             .outerjoin(D, D.id == O.decision_id)
             .outerjoin(A, A.id == D.observation_id).correlate(TVShow))
    projected = offer_status(now)

    def has(value):
        return query.where(*scope, projected == value).exists()

    upcoming = (select(E.id).join(S, S.id == E.subject_id)
                .join(P, P.id == E.provider_id).where(
                    subject_scope, E.country == country, P.is_active.is_(True),
                    E.kind == 'STREAMING_RELEASE', E.is_current.is_(True),
                    E.state == 'CONFIRMED',
                    or_(and_(E.precision == 'TIME', E.scheduled_at > now),
                        and_(E.precision == 'DAY',
                             E.year * 10000 + E.month * 100 + E.day > int(now.strftime('%Y%m%d')))),
                ).correlate(TVShow))
    if provider:
        norm_prov = provider.strip().lower()
        upcoming = upcoming.where(
            or_(
                P.slug == norm_prov,
                func.lower(P.name) == norm_prov,
                func.replace(func.lower(P.name), " ", "") == norm_prov.replace("-", "").replace(" ", ""),
            )
        )
    return case(
        (has('unknown'), 'unknown'),
        (has('available_now'), 'available_now'),
        (or_(has('coming_soon'), upcoming.exists()), 'coming_soon'),
        (has('expired'), 'expired'),
        else_='unknown',
    )
