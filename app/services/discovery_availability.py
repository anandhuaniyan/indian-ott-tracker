"""Conservative read-only country/scope status projections. No collection or writes."""
from datetime import datetime, timezone
import re
from fastapi import HTTPException
from sqlalchemy import and_, or_, case, select, false, func

STATUSES=('available_now','coming_soon','expired','unknown')
def normalize_status(value):
    if value is None or value=='':return None
    value=value.strip().lower().replace('-','_')
    if value not in STATUSES:raise HTTPException(422,'Unknown availability status')
    return value

def normalize_country(value):
    value=value.strip().upper()
    if not re.fullmatch('[A-Z]{2}',value) or value=='ZZ':raise HTTPException(422,'Choose a specific country')
    return value

def movie_status(country,providers=None,now=None):
    from app.models.movie import Movie
    from app.models.ott_availability import OttAvailability as O
    now=now or datetime.now(timezone.utc)
    scope=[O.movie_id==Movie.id,func.upper(O.country)==country]
    if providers is not None:scope.append(O.provider.in_(providers))
    def has(*terms):return select(O.id).where(*scope,*terms).exists()
    conflict=has(func.upper(O.verification_status).in_(['CONFLICTING','NEEDS_REVIEW']))
    accepted=func.upper(O.verification_status).in_(['CONFIRMED','PLATFORM_CONFIRMED'])
    available=has(accepted,O.status.in_(['available','confirmed','released']),
        or_(O.release_state=='OBSERVED_AVAILABLE',and_(O.observed_available_from.is_not(None),O.last_seen_at.is_not(None))),
        or_(O.ott_release_date.is_(None),O.ott_release_date<=now.date()),
        or_(O.last_seen_at.is_(None),O.last_seen_at<=now),or_(O.observed_available_from.is_(None),O.observed_available_from<=now))
    coming=has(O.verification_status=='CONFIRMED',O.release_state=='UPCOMING_CONFIRMED',O.ott_release_date>now.date())
    # No movie end-of-availability/accepted removal projection exists. Never
    # fabricate expiration from release age, free-form status or missing rows.
    return case((conflict,'unknown'),(available,'available_now'),(coming,'coming_soon'),else_='unknown')

def series_status(country,provider=None,now=None):
    from app.models.tv_show import TVShow
    from app.models.series import SeriesSubject
    from app.services.series_projection import subject_status
    return subject_status(SeriesSubject.tv_show_id == TVShow.id, country, provider, now)
