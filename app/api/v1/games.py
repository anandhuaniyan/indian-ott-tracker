"""Public game metadata, leaderboards, and authenticated score submission."""

from datetime import datetime, timedelta, timezone
import hashlib
import secrets

from fastapi import APIRouter, Cookie, Depends, HTTPException, Query, Request, status
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy import desc, func, or_
from sqlalchemy.orm import Session

from app.core.rate_limit import limit
from app.core.session_auth import require_admin_session
from app.core.user_auth import USER_COOKIE, _session_identity, require_user, require_user_same_origin
from app.database.connection import get_db
from app.models.community_rating import User
from app.models.game import GameScore, GameSession
from app.models.movie import Movie
from app.models.ott_availability import OttAvailability

router = APIRouter(prefix="/api/v1/games", tags=["Games"])

GAMES = {
    "farm-build": ("Farm & Build", 150_000),
    "bubble-shooter": ("Bubble Shooter", 500_000),
    "fruit-merge": ("Fruit Merge", 500_000),
    "color-sort": ("Color Sort", 250_000),
    "pixel-art": ("Pixel Art Puzzle", 250_000),
    "block-key": ("Block & Key Puzzle", 250_000),
    "snake": ("Classic Snake", 14_250),
    "neon-lane": ("Neon Lane", 100_000),
    "tower-drop": ("Tower Drop", 250_000),
    "orbit-escape": ("Orbit Escape", 200_000),
    "color-rush": ("Color Rush", 200_000),
    "meteor-defender": ("Meteor Defender", 200_000),
    "bridge-runner": ("Bridge Runner", 100_000),
    "memory-blitz": ("Memory Blitz", 250_000),
    "gravity-flip": ("Gravity Flip", 100_000),
    "number-merge-rush": ("Number Merge Rush", 1_000_000),
    "laser-maze": ("Laser Maze", 100_000),
    "movie-rush": ("Movie Rush", 50_000),
    "cine-guess": ("CineGuess OTT", 250_000),
}
SESSION_TTL = timedelta(hours=2)


class ScoreSubmission(BaseModel):
    model_config = ConfigDict(extra="forbid")
    score: int = Field(ge=0, strict=True)
    session_token: str = Field(min_length=32, max_length=256)


def _game(game_key: str) -> tuple[str, int]:
    if game_key not in GAMES:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Unsupported game")
    return GAMES[game_key]


def _name(user: User) -> str:
    return _public_name(user.display_name)


def _public_name(display_name: str | None) -> str:
    name = (display_name or "Player").strip() or "Player"
    # A display name can itself be an email address; never publish it as such.
    return "Player" if "@" in name else name[:80]


def _leaderboard(db: Session, game_key: str, limit_count: int) -> list[dict]:
    rows = (
        db.query(GameScore.best_score, User.display_name)
        .join(User, User.id == GameScore.user_id)
        .filter(GameScore.game_key == game_key, User.is_active.is_(True))
        .order_by(desc(GameScore.best_score), GameScore.updated_at, GameScore.id)
        .limit(limit_count)
        .all()
    )
    return [
        {"rank": index, "player": _public_name(display_name), "score": score}
        for index, (score, display_name) in enumerate(rows, 1)
    ]


def _optional_user(token: str | None, db: Session) -> User | None:
    identity = _session_identity(token)
    user = db.get(User, identity[0]) if identity else None
    return user if user and user.is_active and identity[1] == user.auth_session_version else None


@router.get("")
def games(db: Session = Depends(get_db)):
    result = []
    for key, (title, maximum) in GAMES.items():
        leaders = _leaderboard(db, key, 1)
        result.append({"key": key, "title": title, "max_score": maximum, "top_scorer": leaders[0] if leaders else None})
    # Room games use authoritative match outcomes, never the arcade score API.
    for key, title in [("property-empire", "Property Empire"), ("five-lines", "Five Lines"),
                       ("color-clash", "Color Clash"), ("reverse-chaos", "Reverse Chaos"), ("chess", "Chess"),
                       ("sequence-finder", "Sequence Finder")]:
        result.append({"key": key, "title": title, "max_score": None, "top_scorer": None,
                       "scoring": "chess-rating" if key == "chess" else "unranked" if key == "sequence-finder" else "match-outcome"})
    return {"games": result}


@router.get("/{game_key}/leaderboard")
def leaderboard(game_key: str, count: int = Query(default=5, alias="limit", ge=1, le=25), db: Session = Depends(get_db)):
    _game(game_key)
    return {"game_key": game_key, "leaders": _leaderboard(db, game_key, count)}


@router.get("/{game_key}/me")
def personal_best(game_key: str, user: User = Depends(require_user), db: Session = Depends(get_db)):
    _game(game_key)
    row = db.query(GameScore).filter_by(user_id=user.id, game_key=game_key).first()
    return {"game_key": game_key, "personal_best": row.best_score if row else 0}


@router.post("/{game_key}/session", dependencies=[Depends(require_user_same_origin)])
def start_session(
    game_key: str,
    request: Request,
    token: str | None = Cookie(default=None, alias=USER_COOKIE),
    db: Session = Depends(get_db),
):
    _game(game_key)
    user = _optional_user(token, db)
    limit(request, "game-session", 30, 300, identity=user.id if user else None)
    raw_token = secrets.token_urlsafe(32)
    now = datetime.now(timezone.utc)
    db.add(GameSession(
        token_hash=hashlib.sha256(raw_token.encode()).hexdigest(),
        user_id=user.id if user else None,
        game_key=game_key,
        created_at=now,
        expires_at=now + SESSION_TTL,
    ))
    db.commit()
    return {"session_token": raw_token, "expires_at": (now + SESSION_TTL).isoformat(), "can_submit": bool(user)}


@router.post("/{game_key}/score", dependencies=[Depends(require_user_same_origin)])
def submit_score(
    game_key: str,
    payload: ScoreSubmission,
    request: Request,
    user: User = Depends(require_user),
    db: Session = Depends(get_db),
):
    _, maximum = _game(game_key)
    limit(request, "game-score", 20, 300, identity=user.id)
    if payload.score > maximum:
        raise HTTPException(status.HTTP_422_UNPROCESSABLE_ENTITY, "Score exceeds this game's allowed maximum")
    now = datetime.now(timezone.utc)
    token_hash = hashlib.sha256(payload.session_token.encode()).hexdigest()
    session = db.query(GameSession).filter(GameSession.token_hash == token_hash).with_for_update().first()
    if not session or session.game_key != game_key:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "Invalid game session")
    if session.submitted_at is not None:
        raise HTTPException(status.HTTP_409_CONFLICT, "This game session was already submitted")
    comparison_now = now if session.expires_at.tzinfo else now.replace(tzinfo=None)
    if session.expires_at < comparison_now:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "Game session expired")
    if session.user_id != user.id:
        raise HTTPException(status.HTTP_403_FORBIDDEN, "Game session belongs to another player")

    # Lock an existing parent row as well: SELECT FOR UPDATE on a missing score
    # cannot serialize two first-ever submissions from different sessions.
    db.query(User.id).filter(User.id == user.id).with_for_update().first()
    previous_top = db.query(func.max(GameScore.best_score)).join(User, User.id == GameScore.user_id).filter(
        GameScore.game_key == game_key, User.is_active.is_(True),
    ).scalar() or 0
    session.submitted_at = now
    score = db.query(GameScore).filter_by(user_id=user.id, game_key=game_key).with_for_update().first()
    previous = score.best_score if score else 0
    is_personal_best = payload.score > previous
    if score is None:
        score = GameScore(user_id=user.id, game_key=game_key, best_score=payload.score)
        db.add(score)
    elif is_personal_best:
        score.best_score = payload.score
    db.commit()

    leaders = _leaderboard(db, game_key, 5)
    # Use the exact same database ordering as the public board, including ties.
    # Avoid comparing a driver-normalized datetime against its stored text form
    # in SQLite (and avoid assigning six tied players the same Top-5 rank).
    top_ids = [row[0] for row in db.query(GameScore.id).join(User, User.id == GameScore.user_id).filter(
        GameScore.game_key == game_key, User.is_active.is_(True),
    ).order_by(desc(GameScore.best_score), GameScore.updated_at, GameScore.id).limit(5).all()]
    rank = top_ids.index(score.id) + 1 if score.id in top_ids else None
    return {
        "personal_best": score.best_score,
        "new_personal_best": is_personal_best,
        "rank": rank,
        "top_five": rank is not None,
        "new_high_score": is_personal_best and payload.score > previous_top,
        "leaders": leaders,
    }


admin_router = APIRouter(prefix="/api/v1/admin/games", tags=["Admin games"])


@admin_router.get("/scores")
def admin_scores(q: str = Query(default="", max_length=100), game_key: str | None = None, db: Session = Depends(get_db), _=Depends(require_admin_session)):
    query = db.query(GameScore, User).join(User, User.id == GameScore.user_id)
    if game_key:
        _game(game_key)
        query = query.filter(GameScore.game_key == game_key)
    if q.strip():
        search = q.strip()
        condition = User.display_name.ilike(f"%{search}%")
        if search.isdecimal() and len(search) < 10:
            condition = or_(condition, GameScore.best_score == int(search))
        query = query.filter(condition)
    rows = query.order_by(GameScore.game_key, desc(GameScore.best_score)).limit(200).all()
    return {"scores": [{"id": score.id, "game_key": score.game_key, "player": _name(user), "score": score.best_score} for score, user in rows]}


@admin_router.delete("/scores/{score_id}", dependencies=[Depends(require_user_same_origin)])
def delete_score(score_id: int, db: Session = Depends(get_db), _=Depends(require_admin_session)):
    score = db.get(GameScore, score_id)
    if not score:
        raise HTTPException(404, "Score not found")
    db.delete(score)
    db.commit()
    return {"deleted": True}


# ── CineGuess OTT live-data endpoint ─────────────────────────────────────────

# Map DB provider strings → CineGuess platformKey values
_PROVIDER_KEY_MAP: dict[str, str] = {
    "disney+ hotstar": "hotstar",
    "hotstar": "hotstar",
    "netflix": "netflix",
    "prime video": "prime",
    "amazon prime video": "prime",
    "prime": "prime",
    "zee5": "zee5",
    "sonyliv": "sonyliv",
    "sony liv": "sonyliv",
    "sony liv - free": "sonyliv",
    "jiocinema": "jiocinema",
    "jio cinema": "jiocinema",
    "aha": "aha",
    "aha video": "aha",
    "sun nxt": "sunnxt",
    "apple tv": "appletv",
    "apple tv+": "appletv",
    "apple tv plus": "appletv",
}


@router.get("/cine-guess/ott-platform")
def cine_guess_ott_platform(
    title: str = Query(min_length=1, max_length=200),
    db: Session = Depends(get_db),
):
    """Return the live OTT platform for a movie title from the production database.

    Used by CineGuess OTT to verify the current streaming platform rather than
    relying on the hardcoded dataset. Returns null platform_key if unknown.
    """
    # Case-insensitive title match
    movie = (
        db.query(Movie)
        .filter(Movie.title.ilike(title.strip()))
        .order_by(Movie.vote_count.desc().nulls_last())
        .first()
    )
    if not movie:
        return {"title": title, "platform_key": None, "platform": None, "source": "not_found"}

    # Find best IN-country subscription/free availability
    availability = (
        db.query(OttAvailability)
        .filter(
            OttAvailability.movie_id == movie.id,
            OttAvailability.country == "IN",
            OttAvailability.status == "available",
            OttAvailability.watch_type.in_(["subscription", "free"]),
        )
        .order_by(
            (OttAvailability.verification_status == "VERIFIED").desc(),
            OttAvailability.confidence.desc(),
        )
        .first()
    )

    if not availability:
        return {"title": title, "platform_key": None, "platform": None, "source": "no_ott"}

    platform_key = _PROVIDER_KEY_MAP.get(availability.provider.lower())
    return {
        "title": title,
        "platform_key": platform_key,
        "platform": availability.provider,
        "source": "live_db",
        "verified": availability.manually_verified,
    }
