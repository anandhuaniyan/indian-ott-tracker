"""Explicit observation/decision writes; never interpret failed fetches as removal."""

from datetime import timezone
from urllib.parse import urlsplit
from sqlalchemy import select
from app.models.series import (
    SeriesAvailabilityObservation,
    SeriesOffer,
    SeriesOfferDecision,
    SeriesSourceAssertion,
    SeriesSubject,
)


def observe(
    db,
    *,
    subject_id,
    provider_id,
    country,
    offer_type,
    state,
    observed_at,
    assertion_id,
    complete,
    idempotency_key,
    accept=False,
    watch_url=None
):
    if state not in {"PRESENT", "ABSENT", "UNKNOWN"} or offer_type not in {
        "SUBSCRIPTION",
        "FREE",
        "ADS",
        "RENT",
        "BUY",
    }:
        raise ValueError("Invalid offer observation")
    if (
        len(country) != 2
        or not country.isascii()
        or not country.isupper()
        or not country.isalpha()
    ):
        raise ValueError("Explicit ISO country required")
    if observed_at.tzinfo is None:
        raise ValueError("Observation timestamp must be timezone aware")
    assertion = db.get(SeriesSourceAssertion, assertion_id)
    subject = db.get(SeriesSubject, subject_id)
    if assertion is None or subject is None or assertion.subject_id != subject_id:
        raise ValueError("Evidence scope mismatch")
    if watch_url:
        url = urlsplit(watch_url)
        if (
            url.scheme != "https"
            or url.hostname != "www.themoviedb.org"
            or url.username
            or url.password
            or url.query
            or url.fragment
        ):
            raise ValueError("Only supplied TMDB availability links are supported")
    prior = (
        db.query(SeriesAvailabilityObservation)
        .filter_by(idempotency_key=idempotency_key)
        .one_or_none()
    )
    if prior:
        if (
            prior.subject_id,
            prior.provider_id,
            prior.country,
            prior.offer_type,
            prior.state,
            prior.source_assertion_id,
            prior.complete,
        ) != (
            subject_id,
            provider_id,
            country,
            offer_type,
            state,
            assertion_id,
            complete,
        ):
            raise ValueError("Observation idempotency conflict")
        return prior
    row = SeriesAvailabilityObservation(
        subject_id=subject_id,
        provider_id=provider_id,
        country=country,
        offer_type=offer_type,
        state=state,
        observed_at=observed_at,
        source_assertion_id=assertion_id,
        source_scope=(
            "SERIES"
            if subject.tv_show_id
            else "SEASON" if subject.season_id else "EPISODE"
        ),
        complete=complete,
        idempotency_key=idempotency_key,
    )
    db.add(row)
    db.flush()
    if not accept or state == "UNKNOWN" or not complete:
        return row
    # Serialize offer decisions for this subject across workers, including initial creation.
    db.execute(
        select(SeriesSubject).where(SeriesSubject.id == subject_id).with_for_update()
    ).scalar_one()
    offer = (
        db.query(SeriesOffer)
        .filter_by(
            subject_id=subject_id,
            provider_id=provider_id,
            country=country,
            offer_type=offer_type,
        )
        .one_or_none()
    )
    if offer and (
        offer.review_locked
        or observed_at
        <= (
            offer.last_observed_at.replace(tzinfo=timezone.utc)
            if offer.last_observed_at.tzinfo is None
            else offer.last_observed_at
        )
    ):
        return row
    if state == "ABSENT":
        previous = (
            db.query(SeriesAvailabilityObservation)
            .filter_by(
                subject_id=subject_id,
                provider_id=provider_id,
                country=country,
                offer_type=offer_type,
                state="ABSENT",
                complete=True,
            )
            .filter(SeriesAvailabilityObservation.observed_at < observed_at)
            .first()
        )
        if previous is None:
            return row
    decision = SeriesOfferDecision(
        observation_id=row.id,
        decision="ACCEPT",
        policy_version="series-v1-two-absence",
        reason="Complete scoped observation; absence requires corroboration",
        identity_confidence=0,
        platform_confidence=0,
        date_confidence=0,
    )
    db.add(decision)
    db.flush()
    if offer is None:
        offer = SeriesOffer(
            subject_id=subject_id,
            provider_id=provider_id,
            country=country,
            offer_type=offer_type,
            state=state,
            first_observed_at=observed_at,
            last_observed_at=observed_at,
            checked_at=observed_at,
            decision_id=decision.id,
        )
        db.add(offer)
    else:
        offer.state = state
        offer.last_observed_at = observed_at
        offer.checked_at = observed_at
        offer.decision_id = decision.id
        offer.revision += 1
    offer.watch_url = watch_url
    offer.link_kind = "TMDB_AVAILABILITY" if watch_url else None
    db.flush()
    return row
