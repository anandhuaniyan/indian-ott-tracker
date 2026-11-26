"""Admin API endpoints for TV Series curation, visibility moderation, and sync management."""

import logging
from typing import Any

from fastapi import APIRouter, Depends, HTTPException, Query, status
from pydantic import BaseModel, Field
from sqlalchemy import func, or_
from sqlalchemy.orm import Session

from app.core.session_auth import require_admin_session, require_same_origin
from app.database.connection import get_db
from app.models.series import SeriesContentPolicy, SeriesOffer, SeriesSubject
from app.models.tv_show import TVShow
from app.services.series_social import generate_series_social_previews

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/v1/admin/series", tags=["Admin Series"])


class SeriesVisibilityUpdate(BaseModel):
    visibility: str = Field(..., pattern="^(PUBLIC|HIDDEN|DRAFT|RESTRICTED)$")


class SeriesSyncRequest(BaseModel):
    kind: str = Field(
        "availability",
        pattern="^(availability|metadata|announcements|season_premieres|status)$",
    )


@router.get("")
def list_admin_series(
    search: str | None = None,
    visibility: str | None = None,
    language: str | None = None,
    page: int = Query(1, ge=1),
    page_size: int = Query(25, ge=1, le=100),
    db: Session = Depends(get_db),
    _: None = Depends(require_admin_session),
) -> dict[str, Any]:
    """Paginated search/filter list of TV series with summary statistics, policy visibility, and OTT counts."""
    # Global summary counters
    total_series = db.query(func.count(TVShow.id)).scalar() or 0
    public_count = (
        db.query(func.count(TVShow.id))
        .join(SeriesContentPolicy, SeriesContentPolicy.tv_show_id == TVShow.id)
        .filter(SeriesContentPolicy.visibility == "PUBLIC")
        .scalar()
        or 0
    )
    hidden_count = (
        db.query(func.count(TVShow.id))
        .join(SeriesContentPolicy, SeriesContentPolicy.tv_show_id == TVShow.id)
        .filter(SeriesContentPolicy.visibility == "HIDDEN")
        .scalar()
        or 0
    )
    active_ott_count = (
        db.query(func.count(func.distinct(SeriesSubject.tv_show_id)))
        .join(SeriesOffer, SeriesOffer.subject_id == SeriesSubject.id)
        .filter(SeriesOffer.country == "IN", SeriesOffer.state == "PRESENT")
        .scalar()
        or 0
    )

    query = (
        db.query(
            TVShow,
            SeriesContentPolicy.visibility.label("policy_visibility"),
        )
        .outerjoin(SeriesContentPolicy, SeriesContentPolicy.tv_show_id == TVShow.id)
    )

    if search and search.strip():
        term = f"%{search.strip()}%"
        query = query.filter(
            or_(
                TVShow.name.ilike(term),
                TVShow.original_name.ilike(term),
            )
        )

    if visibility and visibility.strip():
        vis = visibility.strip().upper()
        if vis in ("PUBLIC", "HIDDEN", "RESTRICTED"):
            query = query.filter(SeriesContentPolicy.visibility == vis)
        elif vis == "DRAFT":
            query = query.filter(
                or_(
                    SeriesContentPolicy.visibility == "DRAFT",
                    SeriesContentPolicy.visibility.is_(None),
                )
            )

    if language and language.strip():
        query = query.filter(TVShow.original_language == language.strip().lower())

    filtered_total = query.count()

    query = query.order_by(TVShow.popularity.desc().nullslast(), TVShow.id.desc())
    shows_with_policy = query.offset((page - 1) * page_size).limit(page_size).all()

    # Query active OTT offer counts for the returned series
    show_ids = [s[0].id for s in shows_with_policy]
    offer_counts: dict[int, int] = {}
    if show_ids:
        rows = (
            db.query(SeriesSubject.tv_show_id, func.count(SeriesOffer.id))
            .join(SeriesOffer, SeriesOffer.subject_id == SeriesSubject.id)
            .filter(
                SeriesSubject.tv_show_id.in_(show_ids),
                SeriesOffer.country == "IN",
                SeriesOffer.state == "PRESENT",
            )
            .group_by(SeriesSubject.tv_show_id)
            .all()
        )
        offer_counts = {tv_show_id: count for tv_show_id, count in rows}

    items = []
    for show, policy_vis in shows_with_policy:
        items.append({
            "id": show.id,
            "tmdb_id": show.tmdb_id,
            "name": show.name,
            "original_name": show.original_name,
            "original_language": show.original_language,
            "first_air_date": show.first_air_date.isoformat() if show.first_air_date else None,
            "poster_path": show.poster_path,
            "number_of_seasons": show.number_of_seasons or 0,
            "number_of_episodes": show.number_of_episodes or 0,
            "popularity": float(show.popularity or 0.0),
            "visibility": policy_vis or "DRAFT",
            "ott_offer_count": offer_counts.get(show.id, 0),
        })

    return {
        "summary": {
            "total_series": total_series,
            "public_count": public_count,
            "hidden_count": hidden_count,
            "active_ott_count": active_ott_count,
        },
        "items": items,
        "page": page,
        "page_size": page_size,
        "total": filtered_total,
        "pages": (filtered_total + page_size - 1) // page_size if page_size else 1,
    }


@router.patch("/{tv_show_id}/visibility", dependencies=[Depends(require_same_origin)])
def update_series_visibility(
    tv_show_id: int,
    payload: SeriesVisibilityUpdate,
    db: Session = Depends(get_db),
    _: None = Depends(require_admin_session),
) -> dict[str, Any]:
    """Toggle or update SeriesContentPolicy visibility state (PUBLIC, HIDDEN, DRAFT, RESTRICTED)."""
    show = db.get(TVShow, tv_show_id)
    if not show:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="TV show not found")

    policy = db.query(SeriesContentPolicy).filter_by(tv_show_id=tv_show_id).first()
    if not policy:
        policy = SeriesContentPolicy(
            tv_show_id=tv_show_id,
            visibility=payload.visibility,
        )
        db.add(policy)
    else:
        policy.visibility = payload.visibility
    db.commit()
    db.refresh(policy)
    return {
        "status": "SUCCESS",
        "tv_show_id": tv_show_id,
        "visibility": policy.visibility,
    }


@router.post("/sync", dependencies=[Depends(require_same_origin)])
def trigger_series_sync(
    payload: SeriesSyncRequest = SeriesSyncRequest(),
    db: Session = Depends(get_db),
    _: None = Depends(require_admin_session),
) -> dict[str, Any]:
    """Enqueue a bounded series.refresh task on the series_ingestion Celery queue."""
    task_id = None
    try:
        from app.workers.celery_app import celery_app
        queued = celery_app.send_task(
            "series.refresh",
            kwargs={"kind": payload.kind},
            queue="series_ingestion",
        )
        task_id = queued.id
    except Exception as e:
        logger.warning("Could not dispatch series.refresh to Celery: %s", e)

    return {
        "status": "QUEUED" if task_id else "DISPATCH_FAILED",
        "kind": payload.kind,
        "queue": "series_ingestion",
        "task_id": task_id,
        "message": (
            f"Sync job '{payload.kind}' dispatched to series_ingestion queue"
            if task_id
            else "Sync job could not be dispatched to worker"
        ),
    }


@router.get("/social-preview")
def get_series_social_preview(
    platform: str = Query("all", pattern="^(all|pinterest|instagram)$"),
    limit: int = Query(5, ge=1, le=20),
    save_db: bool = Query(False),
    db: Session = Depends(get_db),
    _: None = Depends(require_admin_session),
) -> dict[str, Any]:
    """Return the current shared daily social cap status and next candidate series previews."""
    result = generate_series_social_previews(
        db,
        platform=platform,
        limit=limit,
        save_db=save_db,
    )
    return result
