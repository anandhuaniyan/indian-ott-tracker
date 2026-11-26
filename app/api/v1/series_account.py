"""Private series state using the existing authentication and origin dependencies."""

from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException, Path, Query, Request, Response
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from fastapi.routing import APIRoute
from fastapi.exceptions import RequestValidationError
from fastapi.exception_handlers import request_validation_exception_handler

from app.config.settings import settings
from app.core.rate_limit import limit as rate_limit
from app.core.user_auth import require_user, require_user_same_origin
from app.database.connection import get_db
from app.models.community_rating import User
from app.models.series import (
    SeriesEpisode,
    SeriesEpisodeProgress,
    SeriesSeason,
    SeriesUserState,
)
from app.repositories import series_repository as repo
from app.schemas.series import (
    Page,
    ProgressEntry,
    ProgressWrite,
    WatchlistEntry,
    WatchlistWrite,
)


def require_account(request: Request, response: Response):
    response.headers["Cache-Control"] = "no-store, private"
    if not settings.SERIES_ENABLED or not settings.SERIES_ACCOUNT_ENABLED:
        raise HTTPException(404, "Not found")
    rate_limit(request, "series-account", 120, 60)


class PrivateSeriesRoute(APIRoute):
    def get_route_handler(self):
        handler = super().get_route_handler()

        async def private_handler(request):
            try:
                response = await handler(request)
            except HTTPException as error:
                error.headers = {
                    **(error.headers or {}),
                    "Cache-Control": "no-store, private",
                }
                raise
            except RequestValidationError as error:
                response = await request_validation_exception_handler(request, error)
            response.headers["Cache-Control"] = "no-store, private"
            return response

        return private_handler


router = APIRouter(
    prefix="/api/v1/me/series",
    tags=["Series account"],
    route_class=PrivateSeriesRoute,
    dependencies=[Depends(require_account)],
)


def progress_item(row):
    return dict(
        episode_id=row.episode_id,
        watched=row.watched,
        completed_at=row.completed_at,
        revision=row.revision,
    )


def commit(db):
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(409, "Concurrent update; refresh and retry") from None


@router.get("/watchlist", response_model=Page[WatchlistEntry])
def watchlist(
    cursor: str | None = Query(None, max_length=2048),
    limit: int = Query(24, ge=1, le=50),
    db: Session = Depends(get_db),
    user: User = Depends(require_user),
):
    binding = repo.binding_for(["watchlist", user.id])
    query = db.query(SeriesUserState).filter_by(user_id=user.id)
    if cursor:
        key = repo.cursor_decode(cursor, binding)
        if len(key) != 1 or type(key[0]) is not int:
            raise HTTPException(422, "Invalid cursor key")
        query = query.filter(SeriesUserState.tv_show_id > key[0])
    rows = query.order_by(SeriesUserState.tv_show_id).limit(limit + 1).all()
    items = []
    for row in rows[:limit]:
        try:
            show = repo.get_show(db, row.tv_show_id)
        except HTTPException:
            continue
        items.append(
            dict(
                series=repo.summary(show),
                watchlist_status=row.watchlist_status,
                revision=row.revision,
            )
        )
    return {
        "items": items,
        "next_cursor": (
            repo.cursor_encode([rows[limit - 1].tv_show_id], binding)
            if len(rows) > limit
            else None
        ),
    }


@router.put(
    "/{series_id}/watchlist",
    response_model=WatchlistEntry,
    dependencies=[Depends(require_user_same_origin)],
)
def save_watchlist(
    payload: WatchlistWrite,
    series_id: int = Path(gt=0),
    db: Session = Depends(get_db),
    user: User = Depends(require_user),
):
    show = repo.get_show(db, series_id)
    row = db.execute(
        select(SeriesUserState)
        .filter_by(user_id=user.id, tv_show_id=series_id)
        .with_for_update()
    ).scalar_one_or_none()
    if payload.revision != (row.revision if row else 0):
        raise HTTPException(412, "Watchlist revision changed")
    if row is None:
        row = SeriesUserState(
            user_id=user.id,
            tv_show_id=series_id,
            revision=1,
            watchlist_status=payload.watchlist_status,
        )
        db.add(row)
    elif row.watchlist_status != payload.watchlist_status:
        row.watchlist_status = payload.watchlist_status
        row.revision += 1
    row.updated_at = datetime.now(timezone.utc)
    commit(db)
    return dict(
        series=repo.summary(show),
        watchlist_status=row.watchlist_status,
        revision=row.revision,
    )


@router.delete(
    "/{series_id}/watchlist", dependencies=[Depends(require_user_same_origin)]
)
def delete_watchlist(
    series_id: int = Path(gt=0),
    revision: int = Query(ge=1),
    db: Session = Depends(get_db),
    user: User = Depends(require_user),
):
    row = db.execute(
        select(SeriesUserState)
        .filter_by(user_id=user.id, tv_show_id=series_id)
        .with_for_update()
    ).scalar_one_or_none()
    if row is not None:
        if row.revision != revision:
            raise HTTPException(412, "Watchlist revision changed")
        db.delete(row)
        commit(db)
    return {"removed": True}


@router.put(
    "/episodes/{episode_id}/progress",
    response_model=ProgressEntry,
    dependencies=[Depends(require_user_same_origin)],
)
def save_progress(
    payload: ProgressWrite,
    episode_id: int = Path(gt=0),
    db: Session = Depends(get_db),
    user: User = Depends(require_user),
):
    episode = db.get(SeriesEpisode, episode_id)
    if episode is None or episode.visibility != "PUBLIC":
        raise HTTPException(404, "Episode not found")
    repo.get_season(db, episode.season.tv_show_id, episode.season.season_number)
    row = db.execute(
        select(SeriesEpisodeProgress)
        .filter_by(user_id=user.id, episode_id=episode_id)
        .with_for_update()
    ).scalar_one_or_none()
    if payload.revision != (row.revision if row else 0):
        raise HTTPException(412, "Progress revision changed")
    if row is None:
        row = SeriesEpisodeProgress(
            user_id=user.id, episode_id=episode_id, revision=1, watched=payload.watched
        )
        db.add(row)
        row.completed_at = datetime.now(timezone.utc) if payload.watched else None
    elif row.watched != payload.watched:
        row.watched = payload.watched
        row.revision += 1
        row.completed_at = datetime.now(timezone.utc) if payload.watched else None
    row.updated_at = datetime.now(timezone.utc)
    commit(db)
    return progress_item(row)


@router.get("/{series_id}/progress", response_model=Page[dict])
def progress(
    series_id: int = Path(gt=0),
    cursor: str | None = Query(None, max_length=2048),
    limit: int = Query(24, ge=1, le=50),
    db: Session = Depends(get_db),
    user: User = Depends(require_user),
):
    repo.get_show(db, series_id)
    binding = repo.binding_for(["progress", series_id, user.id])
    query = (
        db.query(SeriesEpisode, SeriesEpisodeProgress)
        .select_from(SeriesEpisode)
        .join(SeriesSeason, SeriesSeason.id == SeriesEpisode.season_id)
        .outerjoin(
            SeriesEpisodeProgress,
            (SeriesEpisodeProgress.episode_id == SeriesEpisode.id)
            & (SeriesEpisodeProgress.user_id == user.id),
        )
        .filter(
            SeriesSeason.tv_show_id == series_id,
            SeriesSeason.visibility == "PUBLIC",
            SeriesEpisode.visibility == "PUBLIC",
        )
    )
    if cursor:
        key = repo.cursor_decode(cursor, binding)
        if len(key) != 1 or type(key[0]) is not int:
            raise HTTPException(422, "Invalid cursor key")
        query = query.filter(SeriesEpisode.id > key[0])
    rows = query.order_by(SeriesEpisode.id).limit(limit + 1).all()
    return {
        "items": [
            (
                progress_item(p)
                if p
                else dict(episode_id=e.id, watched=False, completed_at=None, revision=0)
            )
            for e, p in rows[:limit]
        ],
        "next_cursor": (
            repo.cursor_encode([rows[limit - 1][0].id], binding)
            if len(rows) > limit
            else None
        ),
    }
