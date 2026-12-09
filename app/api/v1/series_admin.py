"""Admin API endpoints for TV Series curation, visibility moderation, and sync management."""

import logging
from typing import Any

from fastapi import APIRouter, Depends, HTTPException, Query, Request, status
from pydantic import BaseModel, Field
from sqlalchemy import func, or_
from sqlalchemy.orm import Session

from app.core.rate_limit import limit as rate_limit
from app.core.session_auth import require_admin_session, require_same_origin
from app.database.connection import get_db
from app.models.operations import AdminAuditLog, RequestNotificationDelivery, SeriesRequest
from app.models.series import SeriesContentPolicy, SeriesOffer, SeriesSubject
from app.models.tv_show import TVShow
from app.services.series_requests import (
    SERIES_EMAIL_KINDS,
    SERIES_REQUEST_STATUSES,
    SeriesRequestEmailService,
    normalize_series_title,
    notify_new_series_request,
    serialize_series_request,
)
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


class SeriesRequestUpdate(BaseModel):
    status: str | None = None
    admin_notes: str | None = Field(default=None, max_length=2000)
    public_rejection_reason: str | None = Field(default=None, max_length=2000)
    internal_rejection_reason: str | None = Field(default=None, max_length=2000)
    resolved_series_id: int | None = Field(default=None, ge=1)


class SeriesRequestTmdbImport(BaseModel):
    tmdb_id: int | None = Field(default=None, ge=1, le=2_147_483_647)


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


@router.get("/requests")
def list_series_requests(
    status_filter: str | None = Query(None, alias="status"),
    language: str | None = None,
    search: str | None = None,
    sort: str = Query("most_requested", pattern="^(most_requested|newest|oldest)$"),
    page: int = Query(1, ge=1),
    page_size: int = Query(25, ge=1, le=100),
    db: Session = Depends(get_db),
    _: None = Depends(require_admin_session),
) -> dict[str, Any]:
    """List and filter user-submitted series requests for admin moderation."""
    query = db.query(SeriesRequest)

    if status_filter and status_filter.strip():
        norm_status = status_filter.strip().lower()
        if norm_status not in SERIES_REQUEST_STATUSES:
            raise HTTPException(422, "Unknown series request status")
        query = query.filter(SeriesRequest.status == norm_status)

    if language and language.strip():
        query = query.filter(
            func.lower(SeriesRequest.original_language) == language.strip().lower()
        )

    if search and search.strip():
        term = f"%{search.strip()}%"
        digits_match = (
            SeriesRequest.tmdb_id == int(search.strip())
            if search.strip().isdigit()
            else False
        )
        query = query.filter(
            or_(
                SeriesRequest.title.ilike(term),
                SeriesRequest.request_id.ilike(term),
                SeriesRequest.requester_email.ilike(term),
                SeriesRequest.platform.ilike(term),
                SeriesRequest.imdb_id.ilike(term),
                digits_match,
            )
        )

    total = query.count()
    order_by = {
        "most_requested": (
            SeriesRequest.request_count.desc(),
            SeriesRequest.created_at.desc(),
            SeriesRequest.id.desc(),
        ),
        "newest": (SeriesRequest.created_at.desc(), SeriesRequest.id.desc()),
        "oldest": (SeriesRequest.created_at.asc(), SeriesRequest.id.asc()),
    }[sort]

    rows = (
        query.order_by(*order_by)
        .offset((page - 1) * page_size)
        .limit(page_size)
        .all()
    )

    counts = dict(
        db.query(SeriesRequest.status, func.count(SeriesRequest.id))
        .group_by(SeriesRequest.status)
        .all()
    )
    counters = {"ALL": sum(counts.values())} | {
        key: counts.get(key, 0) for key in SERIES_REQUEST_STATUSES
    }

    return {
        "counters": counters,
        "items": [serialize_series_request(item, db) for item in rows],
        "page": page,
        "page_size": page_size,
        "total": total,
        "pages": (total + page_size - 1) // page_size if page_size else 1,
    }


@router.patch("/requests/{request_id}", dependencies=[Depends(require_same_origin)])
def update_series_request(
    request_id: str,
    payload: SeriesRequestUpdate,
    db: Session = Depends(get_db),
    _: None = Depends(require_admin_session),
) -> dict[str, Any]:
    """Update series request moderation status, notes, or resolved series link."""
    item = db.query(SeriesRequest).filter_by(request_id=request_id).first()
    if not item:
        raise HTTPException(404, "Series request not found")

    if payload.status is not None:
        norm_status = payload.status.strip().lower()
        if norm_status not in SERIES_REQUEST_STATUSES:
            raise HTTPException(422, "Unknown series request status")
        item.status = norm_status

    if payload.admin_notes is not None:
        item.admin_notes = payload.admin_notes.strip() or None

    if payload.public_rejection_reason is not None:
        item.public_rejection_reason = payload.public_rejection_reason.strip() or None

    if payload.internal_rejection_reason is not None:
        item.internal_rejection_reason = payload.internal_rejection_reason.strip() or None

    if payload.resolved_series_id is not None:
        show = db.get(TVShow, payload.resolved_series_id)
        if not show:
            raise HTTPException(404, "Resolved TV series not found")
        item.resolved_series_id = show.id
    elif item.status == "added" and item.resolved_series_id is None:
        show = None
        if item.tmdb_id is not None:
            show = db.query(TVShow).filter(TVShow.tmdb_id == item.tmdb_id).first()
        if show is None:
            norm = normalize_series_title(item.title)
            show = (
                db.query(TVShow)
                .filter(
                    or_(
                        func.lower(func.trim(TVShow.name)) == norm,
                        func.lower(func.trim(TVShow.original_name)) == norm,
                    )
                )
                .first()
            )
        if show is not None:
            item.resolved_series_id = show.id

    db.add(
        AdminAuditLog(
            action="series_request_updated",
            target_type="series_request",
            target_id=request_id,
            summary=f"Status: {item.status}; resolved_series_id: {item.resolved_series_id}",
        )
    )
    db.commit()
    db.refresh(item)
    if item.status == "rejected":
        SeriesRequestEmailService(db).send(item, "rejection", respect_cooldown=False)
    return serialize_series_request(item, db)


@router.delete("/requests/{request_id}", dependencies=[Depends(require_same_origin)])
def delete_series_request(
    request_id: str,
    db: Session = Depends(get_db),
    _: None = Depends(require_admin_session),
) -> dict[str, Any]:
    """Delete a series request from the admin moderation queue."""
    item = db.query(SeriesRequest).filter_by(request_id=request_id).first()
    if not item:
        raise HTTPException(404, "Series request not found")

    db.delete(item)
    db.add(
        AdminAuditLog(
            action="series_request_deleted",
            target_type="series_request",
            target_id=request_id,
            summary=f"Deleted request for {item.title}",
        )
    )
    db.commit()
    return {"status": "DELETED", "request_id": request_id}


@router.post("/requests/{request_id}/tmdb-import", dependencies=[Depends(require_same_origin)])
def import_series_request_from_tmdb(
    request_id: str,
    payload: SeriesRequestTmdbImport = SeriesRequestTmdbImport(),
    db: Session = Depends(get_db),
    _: None = Depends(require_admin_session),
) -> dict[str, Any]:
    """Search or import the requested TV series from TMDB and link it as ADDED."""
    from fastapi.responses import JSONResponse
    from app.config.settings import settings
    from app.services.series_ingestion import apply_bundle, fetch_bundle
    from app.services.series_jobs import quota
    from app.database.connection import SessionLocal
    from app.services.tmdb.client import TMDbClient, TMDbRequestError

    item = db.query(SeriesRequest).filter_by(request_id=request_id).first()
    if not item:
        raise HTTPException(404, "Series request not found")

    if not (settings.TMDB_API_KEY or settings.TMDB_ACCESS_TOKEN):
        raise HTTPException(503, "TMDB credentials are not configured")

    tmdb_id = payload.tmdb_id or item.tmdb_id
    client = TMDbClient(request_delay=0.1, max_retries=2, timeout=15.0)

    if tmdb_id is None:
        try:
            search_res = client.get("/search/tv", query=item.title)
        except TMDbRequestError as exc:
            raise HTTPException(503, "TMDB search is temporarily unavailable") from exc
        results = search_res.get("results") or []
        norm = normalize_series_title(item.title)
        exact = [
            r
            for r in results
            if norm
            in {
                normalize_series_title(r.get("name")),
                normalize_series_title(r.get("original_name")),
            }
        ]
        candidates = exact or results[:5]
        if not candidates:
            raise HTTPException(404, f"No TMDB TV series matched '{item.title}'")
        if len(candidates) > 1:
            return JSONResponse(
                status_code=409,
                content={
                    "detail": "Multiple TMDB matches found. Select the matching series ID to import.",
                    "candidates": [
                        {
                            "tmdb_id": c.get("id"),
                            "name": c.get("name"),
                            "original_name": c.get("original_name"),
                            "first_air_date": c.get("first_air_date"),
                            "original_language": c.get("original_language"),
                            "poster_path": c.get("poster_path"),
                        }
                        for c in candidates[:5]
                    ],
                },
            )
        tmdb_id = int(candidates[0]["id"])

    existing_show = db.query(TVShow).filter(TVShow.tmdb_id == tmdb_id).first()
    if existing_show is not None:
        policy = db.query(SeriesContentPolicy).filter_by(tv_show_id=existing_show.id).first()
        if policy is None:
            db.add(SeriesContentPolicy(tv_show_id=existing_show.id, visibility="PUBLIC"))
        else:
            policy.visibility = "PUBLIC"
        item.tmdb_id = tmdb_id
        item.resolved_series_id = existing_show.id
        item.status = "added"
        db.add(
            AdminAuditLog(
                action="series_request_linked_existing",
                target_type="series_request",
                target_id=request_id,
                summary=f"Linked existing TVShow #{existing_show.id} (TMDB {tmdb_id})",
            )
        )
        db.commit()
        db.refresh(item)
        return {"status": "ADDED", "request": serialize_series_request(item, db)}

    if not settings.SERIES_INGESTION_ENABLED or not settings.SERIES_SOURCE_RIGHTS_REFERENCE:
        raise HTTPException(
            503,
            "Series ingestion is not enabled in server configuration",
        )

    season_nums = (item.season_number,) if item.season_number is not None else (1,)
    try:
        bundle = fetch_bundle(
            client,
            tmdb_id,
            rights_reference=settings.SERIES_SOURCE_RIGHTS_REFERENCE,
            reserve_quota=quota(SessionLocal),
            season_numbers=season_nums,
            discover_seasons=False,
            availability=bool(
                settings.SERIES_AVAILABILITY_ENABLED
                and settings.SERIES_AVAILABILITY_RIGHTS_REFERENCE
            ),
        )
    except Exception as exc:
        raise HTTPException(502, f"Could not fetch series from TMDB: {exc}") from exc

    run = apply_bundle(
        db,
        bundle,
        idempotency_key=f"admin-series-req:{request_id}:{tmdb_id}",
    )
    show = db.query(TVShow).filter(TVShow.tmdb_id == tmdb_id).first()
    if show is not None:
        policy = db.query(SeriesContentPolicy).filter_by(tv_show_id=show.id).first()
        if policy is None:
            db.add(SeriesContentPolicy(tv_show_id=show.id, visibility="PUBLIC"))
        else:
            policy.visibility = "PUBLIC"
        item.resolved_series_id = show.id
    item.tmdb_id = tmdb_id
    item.status = "added"
    db.add(
        AdminAuditLog(
            action="series_request_imported_tmdb",
            target_type="series_request",
            target_id=request_id,
            summary=f"Imported TMDB TV {tmdb_id} via run #{run.id}",
        )
    )
    db.commit()
    db.refresh(item)
    return {"status": "IMPORTED", "request": serialize_series_request(item, db)}


@router.post("/requests/{request_id}/notify-requester", dependencies=[Depends(require_same_origin)])
def notify_series_requester_added(
    request_id: str,
    request: Request,
    db: Session = Depends(get_db),
    _: None = Depends(require_admin_session),
) -> dict[str, Any]:
    """Send completion email and Discord notification after admin verifies series is added."""
    from app.services.request_discord import RequestDiscordService

    rate_limit(request, "series-request-notify-requester", 6, 3600, identity=request_id)
    item = db.query(SeriesRequest).filter_by(request_id=request_id).first()
    if not item:
        raise HTTPException(404, "Series request not found")
    if not item.requester_email:
        raise HTTPException(409, "This series request has no requester email")
    if item.status != "added" or not item.resolved_series_id:
        raise HTTPException(409, "Requester notification requires an added local TV series")

    result = SeriesRequestEmailService(db).send(item, "completion", respect_cooldown=False)
    if result.get("status") in {"FAILED", "NOT_CONFIGURED"}:
        raise HTTPException(
            502 if result["status"] == "FAILED" else 503,
            item.completion_email_last_error or "Requester notification could not be sent",
        )
    discord = RequestDiscordService(db).schedule_completion(item)
    db.add(
        AdminAuditLog(
            action="series_requester_added_notification_sent",
            target_type="series_request",
            target_id=request_id,
            summary="Series-added email sent" if result.get("sent") else "Already sent; duplicate suppressed",
        )
    )
    db.commit()
    db.refresh(item)
    return result | {"request": serialize_series_request(item, db), "discord_status": discord.status}


@router.post("/requests/{request_id}/emails/{kind}/retry", dependencies=[Depends(require_same_origin)])
def retry_series_request_email(
    request_id: str,
    kind: str,
    request: Request,
    db: Session = Depends(get_db),
    _: None = Depends(require_admin_session),
) -> dict[str, Any]:
    if kind not in SERIES_EMAIL_KINDS or kind == "completion":
        raise HTTPException(422, "Unknown email type")
    item = db.query(SeriesRequest).filter_by(request_id=request_id).first()
    if not item:
        raise HTTPException(404, "Series request not found")
    if kind == "rejection" and item.status != "rejected":
        raise HTTPException(409, "Rejection email requires a rejected series request")
    rate_limit(request, "series-request-email-retry", 6, 3600, identity=f"{request_id}:{kind}")
    result = SeriesRequestEmailService(db).send(item, kind)
    if result.get("skipped") == "already_sent":
        raise HTTPException(409, "This email was already sent")
    if result.get("skipped") == "cooldown":
        raise HTTPException(429, "Please wait before retrying this email")
    db.add(
        AdminAuditLog(
            action="series_request_email_retried",
            target_type="series_request",
            target_id=request_id,
            summary=f"{kind} email: {result.get('status', 'attempted')}",
        )
    )
    db.commit()
    return result | {"request": serialize_series_request(item, db)}


@router.post("/requests/{request_id}/notifications/{channel}/retry", dependencies=[Depends(require_same_origin)])
def retry_series_request_notification(
    request_id: str,
    channel: str,
    request: Request,
    db: Session = Depends(get_db),
    _: None = Depends(require_admin_session),
) -> dict[str, Any]:
    from app.services.request_discord import RequestDiscordService

    if channel not in {"discord", "telegram"}:
        raise HTTPException(422, "Unknown notification channel")
    item = db.query(SeriesRequest).filter_by(request_id=request_id).first()
    if not item:
        raise HTTPException(404, "Series request not found")
    rate_limit(request, "series-request-notification-retry", 10, 3600, identity=f"{request_id}:{channel}")
    if channel == "discord":
        delivery = RequestDiscordService(db).schedule_admin_resend(item)
        db.add(
            AdminAuditLog(
                action="series_request_notification_retried",
                target_type="series_request",
                target_id=request_id,
                summary=f"discord: {delivery.status}",
            )
        )
        db.commit()
        return {"channel": "discord", "status": delivery.status, "delivery_id": delivery.id}

    sent = notify_new_series_request(db, item)
    db.add(
        AdminAuditLog(
            action="series_request_notification_retried",
            target_type="series_request",
            target_id=request_id,
            summary=f"telegram: {'SENT' if sent else 'NOT_CONFIGURED_OR_FAILED'}",
        )
    )
    db.commit()
    return {"channel": "telegram", "status": "SENT" if sent else "NOT_CONFIGURED_OR_FAILED"}
