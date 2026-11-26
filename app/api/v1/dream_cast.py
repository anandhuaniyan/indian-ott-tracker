"""Bounded community reads and transactional fantasy-casting mutations."""
from datetime import datetime, timedelta, timezone
import hashlib
import hmac
import json
import re
import secrets
import unicodedata
from typing import Literal
from fastapi import APIRouter, Cookie, Depends, HTTPException, Query, Request, Response
from pydantic import BaseModel, ConfigDict, Field, field_validator
from sqlalchemy import case, func, or_
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from app.core.rate_limit import limit
from app.core.movie_visibility import public_movie_condition, require_public_movie
from app.core.session_auth import require_admin_session, require_same_origin
from app.core.user_auth import USER_COOKIE, require_user, require_user_same_origin
from app.database.connection import get_db
from app.config.settings import settings
from app.models.community_rating import User
from app.models.movie import Movie
from app.models.movie_metadata import Person
from app.models.operations import AdminAuditLog
from app.models.dream_cast import DreamCastProfile as Profile, DreamCastSuggestion as Suggestion, DreamCastReaction as Reaction, DreamCastReport as Report, DreamCastSnapshot as Snapshot

router = APIRouter(prefix="/api/v1/dream-cast", tags=["Dream Cast"])
writes = [Depends(require_user_same_origin)]
admin_router = APIRouter(prefix="/api/v1/admin/dream-cast", tags=["Dream Cast moderation"], dependencies=[Depends(require_admin_session), Depends(require_same_origin)])


def clean(value):
    value = unicodedata.normalize("NFKC", value).strip()
    if any(unicodedata.category(c).startswith("C") for c in value) or re.search(r"[<>]|https?://|www\.", value, re.I):
        raise ValueError("Use plain text without links or markup")
    return " ".join(value.split())


def normalized(value):
    return " ".join(unicodedata.normalize("NFKC", value).casefold().split())


class Input(BaseModel):
    model_config = ConfigDict(extra="forbid")


class Nickname(Input):
    nickname: str = Field(min_length=3, max_length=40)
    @field_validator("nickname")
    @classmethod
    def safe(cls, value):
        value = clean(value)
        if not 3 <= len(value) <= 40 or not all(c.isalnum() or c in " _-." for c in value) or "@" in value:
            raise ValueError("Nickname must contain 3–40 letters, numbers, spaces, dots, dashes or underscores")
        # A small baseline; administrators can suspend abusive nicknames in any language.
        words = set(re.split(r"[\W_]+", value.casefold()))
        if words & {"admin", "administrator", "moderator", "fuck", "shit", "nigger", "nazi"}:
            raise ValueError("Choose a respectful nickname without staff impersonation")
        return value


class Proposal(Input):
    role: str = Field(min_length=1, max_length=150)
    original_person_id: int | None = Field(default=None, gt=0)
    replacement_person_id: int | None = Field(default=None, gt=0)
    original_name: str = Field(min_length=1, max_length=255)
    replacement_name: str = Field(min_length=1, max_length=255)
    explanation: str = Field(default="", max_length=500)
    nickname: str = Field(min_length=3, max_length=40)
    @field_validator("role", "original_name", "replacement_name", "explanation")
    @classmethod
    def plain(cls, value, info):
        value = clean(value)
        if not value and info.field_name != "explanation": raise ValueError("This field is required")
        if "@" in value: raise ValueError("Do not include email addresses")
        return value
    @field_validator("nickname")
    @classmethod
    def nick(cls, value):
        return Nickname(nickname=value).nickname


class Vote(Input):
    value: Literal[-1, 0, 1]


class ReportInput(Input):
    reason: str = Field(min_length=3, max_length=500)
    @field_validator("reason")
    @classmethod
    def plain(cls, value):
        value = clean(value)
        if len(value) < 3: raise ValueError("Explain the issue in at least three characters")
        return value


class Moderation(ReportInput):
    hidden: bool = True
    suspend_owner: bool = False


def viewer(token: str | None = Cookie(default=None, alias=USER_COOKIE), db: Session = Depends(get_db)):
    try: return require_user(token, db)
    except HTTPException as exc:
        if exc.status_code != 401: raise
        return None


def default_nickname(user_id):
    pseudonym = hmac.new(settings.SECRET_KEY.encode(), f"dream-cast:{user_id}".encode(), hashlib.sha256).hexdigest()[:10]
    return f"MovieFan_{pseudonym}"


def profile(db, user):
    row = db.get(Profile, user.id)
    if not row:
        row = Profile(user_id=user.id, nickname=default_nickname(user.id))
        db.add(row)
        db.flush()
    return row


def write_guard(request, user, db, bucket="write", maximum=20):
    limit(request, "dream-cast-" + bucket, maximum, 3600, identity=user.id)
    limit(request, "dream-cast-ip-" + bucket, maximum * 5, 3600)
    # Lock one account's profile creation and nickname changes across concurrent submissions.
    db.query(User).filter(User.id == user.id).with_for_update().one()
    row = profile(db, user)
    if row.suspended: raise HTTPException(403, "Dream Cast participation is suspended; contact support")
    return row


def movie_exists(db, movie_id):
    require_public_movie(db, movie_id)


def locked(db, suggestion_id, user=None, admin=False):
    row = db.query(Suggestion).join(Movie, Movie.id == Suggestion.movie_id).filter(Suggestion.id == suggestion_id, public_movie_condition()).with_for_update(of=Suggestion).first()
    if not row or (row.hidden and not admin): raise HTTPException(404, "Suggestion not found")
    require_public_movie(db, row.movie_id)
    if user and row.user_id != user.id: raise HTTPException(403, "Only the author can change this suggestion")
    return row


def apply_proposal(db, row, payload):
    names = []
    for kind in ("original", "replacement"):
        person_id = getattr(payload, kind + "_person_id")
        person = db.get(Person, person_id) if person_id else None
        if person_id and not person: raise HTTPException(422, "Selected person no longer exists")
        name = person.name if person else getattr(payload, kind + "_name")
        names.append(name)
        setattr(row, kind + "_person_id", person_id)
        setattr(row, kind + "_name", name)
    if (payload.original_person_id is not None and payload.original_person_id == payload.replacement_person_id) or (not (payload.original_person_id and payload.replacement_person_id) and normalized(names[0]) == normalized(names[1])):
        raise HTTPException(422, "Choose a different replacement actor")
    row.role, row.explanation = payload.role, payload.explanation
    identities = [f"person:{person_id}" if person_id else f"text:{normalized(name)}" for person_id, name in zip((payload.original_person_id, payload.replacement_person_id), names)]
    row.proposal_key = hashlib.sha256(json.dumps([normalized(payload.role), *identities], ensure_ascii=False).encode()).hexdigest()
    row.updated_at = datetime.now(timezone.utc)


def commit(db):
    try: db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(409, "You already submitted this proposal or report")


def vote_counts(db, movie_id):
    return db.query(Reaction.suggestion_id.label("sid"), func.sum(case((Reaction.value == 1, 1), else_=0)).label("likes"), func.sum(case((Reaction.value == -1, 1), else_=0)).label("dislikes")).join(Suggestion, Suggestion.id == Reaction.suggestion_id).filter(Suggestion.movie_id == movie_id).group_by(Reaction.suggestion_id).subquery()


def serialize(db, rows, user=None):
    if not rows: return []
    movie_ids = {r.movie_id for r in rows}
    accessible = {r.id for r in db.query(Movie.id).filter(Movie.id.in_(movie_ids), public_movie_condition()).with_for_update(read=True).all()}
    if accessible != movie_ids: raise HTTPException(404, "Movie not found")
    ids = [r.id for r in rows]
    owners = {r.user_id for r in rows}
    profiles = {p.user_id: p for p in db.query(Profile).filter(Profile.user_id.in_(owners)).all()}
    people_ids = {p for r in rows for p in (r.original_person_id, r.replacement_person_id) if p}
    people = {p.id: p for p in db.query(Person).filter(Person.id.in_(people_ids)).all()} if people_ids else {}
    counts = {sid: (int(likes), int(dislikes)) for sid, likes, dislikes in db.query(Reaction.suggestion_id, func.sum(case((Reaction.value == 1, 1), else_=0)), func.sum(case((Reaction.value == -1, 1), else_=0))).filter(Reaction.suggestion_id.in_(ids)).group_by(Reaction.suggestion_id)}
    mine = {r.suggestion_id: r.value for r in db.query(Reaction).filter(Reaction.suggestion_id.in_(ids), Reaction.user_id == user.id)} if user else {}
    result = []
    for row in rows:
        def actor(kind):
            person = people.get(getattr(row, kind + "_person_id"))
            return {"person_id": person.id if person else None, "name": person.name if person else getattr(row, kind + "_name"), "profile_path": person.profile_path if person else None}
        likes, dislikes = counts.get(row.id, (0, 0))
        result.append({"id": row.id, "movie_id": row.movie_id, "role": row.role, "original": actor("original"), "replacement": actor("replacement"), "explanation": row.explanation, "nickname": profiles[row.user_id].nickname if row.user_id in profiles else "MovieFan", "proposal_key": row.proposal_key, "likes": likes, "dislikes": dislikes, "my_reaction": mine.get(row.id, 0), "is_owner": bool(user and row.user_id == user.id), "created_at": row.created_at.isoformat()})
    return result


@router.get("/people")
def search_people(request: Request, q: str = Query(min_length=2, max_length=80), db: Session = Depends(get_db)):
    limit(request, "dream-cast-search", 120, 60)
    term = q.strip().replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")
    if len(term) < 2: raise HTTPException(422, "Enter at least two characters")
    rows = db.query(Person).filter(func.lower(Person.name).like(f"%{term.lower()}%", escape="\\")).order_by(Person.name, Person.id).limit(10).all()
    return {"items": [{"id": p.id, "name": p.name, "profile_path": p.profile_path, "department": p.known_for_department, "birthday": p.birthday, "place_of_birth": p.place_of_birth} for p in rows]}


@router.get("/me")
def me(response: Response, user: User = Depends(require_user), db: Session = Depends(get_db)):
    response.headers["Cache-Control"] = "no-store, private"
    row = db.get(Profile, user.id)
    return {"nickname": row.nickname if row else default_nickname(user.id), "suspended": row.suspended if row else False}


@router.put("/me", dependencies=writes)
def change_nickname(payload: Nickname, request: Request, user: User = Depends(require_user), db: Session = Depends(get_db)):
    row = write_guard(request, user, db, "nickname", 10)
    row.nickname = payload.nickname
    commit(db)
    return {"nickname": row.nickname}


@router.get("/movies/{movie_id}")
def listing(movie_id: int, request: Request, response: Response, sort: Literal["popular", "newest", "liked"] = "popular", cursor: str | None = Query(default=None, max_length=100), page_size: int = Query(default=3, ge=1, le=20), user: User | None = Depends(viewer), db: Session = Depends(get_db)):
    response.headers["Cache-Control"] = "no-store, private"
    movie_exists(db, movie_id)
    now = datetime.now(timezone.utc)
    offset = 0
    if cursor:
        try:
            token, position = cursor.split(":")
            offset = int(position)
            if offset < 0: raise ValueError()
        except ValueError: raise HTTPException(422, "Invalid page cursor")
        snap = db.query(Snapshot).filter(Snapshot.token == token, Snapshot.movie_id == movie_id, Snapshot.sort == sort, Snapshot.expires_at > now).first()
        if not snap: raise HTTPException(410, "This page expired. Refresh Dream Cast.")
    else:
        limit(request, "dream-cast-snapshot", 30, 60)
        db.query(Snapshot).filter(Snapshot.expires_at <= now).delete(synchronize_session=False)
        counts = vote_counts(db, movie_id)
        likes, dislikes = func.coalesce(counts.c.likes, 0), func.coalesce(counts.c.dislikes, 0)
        query = db.query(Suggestion.id).outerjoin(counts, counts.c.sid == Suggestion.id).filter(Suggestion.movie_id == movie_id, Suggestion.hidden.is_(False))
        order = [(likes - dislikes).desc(), likes.desc()] if sort == "popular" else [likes.desc()] if sort == "liked" else []
        ids = [r.id for r in query.order_by(*order, Suggestion.created_at.desc(), Suggestion.id.desc()).all()]
        snap = Snapshot(token=secrets.token_urlsafe(32), movie_id=movie_id, sort=sort, ids=ids, expires_at=now + timedelta(minutes=15))
        db.add(snap)
        db.commit()
    # Advance over hidden/deleted entries and refill a bounded page.
    rows = []
    while len(rows) < page_size and offset < len(snap.ids):
        batch = snap.ids[offset:offset + 100]
        found = {r.id: r for r in db.query(Suggestion).filter(Suggestion.id.in_(batch), Suggestion.hidden.is_(False)).all()}
        for entry_id in batch:
            offset += 1
            if entry_id in found: rows.append(found[entry_id])
            if len(rows) == page_size: break
    return {"items": serialize(db, rows, user), "next_cursor": f"{snap.token}:{offset}" if offset < len(snap.ids) else None, "total": len(snap.ids)}


@router.post("/movies/{movie_id}", dependencies=writes, status_code=201)
def create(movie_id: int, payload: Proposal, request: Request, user: User = Depends(require_user), db: Session = Depends(get_db)):
    movie_exists(db, movie_id)
    public = write_guard(request, user, db)
    row = Suggestion(movie_id=movie_id, user_id=user.id)
    apply_proposal(db, row, payload)
    public.nickname = payload.nickname
    db.add(row)
    commit(db)
    return serialize(db, [row], user)[0]


@router.put("/suggestions/{suggestion_id}", dependencies=writes)
def edit(suggestion_id: int, payload: Proposal, request: Request, user: User = Depends(require_user), db: Session = Depends(get_db)):
    public = write_guard(request, user, db)
    row = locked(db, suggestion_id, user)
    previous_key = row.proposal_key
    apply_proposal(db, row, payload)
    if row.proposal_key != previous_key:
        db.query(Reaction).filter(Reaction.suggestion_id == row.id).delete()
    public.nickname = payload.nickname
    commit(db)
    return serialize(db, [row], user)[0]


@router.delete("/suggestions/{suggestion_id}", dependencies=writes)
def delete(suggestion_id: int, request: Request, user: User = Depends(require_user), db: Session = Depends(get_db)):
    write_guard(request, user, db)
    row = locked(db, suggestion_id, user)
    # Explicit deletes also keep SQLite isolated tests faithful without FK pragmas.
    db.query(Reaction).filter(Reaction.suggestion_id == row.id).delete()
    db.query(Report).filter(Report.suggestion_id == row.id).delete()
    db.delete(row)
    commit(db)
    return {"deleted": True}


@router.put("/suggestions/{suggestion_id}/reaction", dependencies=writes)
def react(suggestion_id: int, payload: Vote, request: Request, user: User = Depends(require_user), db: Session = Depends(get_db)):
    write_guard(request, user, db, "vote", 120)
    row = locked(db, suggestion_id)
    if row.user_id == user.id: raise HTTPException(403, "You cannot vote on your own suggestion")
    current = db.get(Reaction, (suggestion_id, user.id))
    # PUT sets the desired state, making retries idempotent. UI toggles to zero.
    if payload.value == 0:
        if current: db.delete(current)
    elif current: current.value = payload.value
    else: db.add(Reaction(suggestion_id=suggestion_id, user_id=user.id, value=payload.value))
    commit(db)
    return serialize(db, [row], user)[0]


@router.post("/suggestions/{suggestion_id}/reports", dependencies=writes, status_code=201)
def report(suggestion_id: int, payload: ReportInput, request: Request, user: User = Depends(require_user), db: Session = Depends(get_db)):
    write_guard(request, user, db, "report", 10)
    locked(db, suggestion_id)
    db.add(Report(suggestion_id=suggestion_id, user_id=user.id, reason=payload.reason))
    commit(db)
    return {"reported": True}


@admin_router.get("")
def admin_list(q: str = Query(default="", max_length=100), reported: bool = False, user_id: int | None = None, after: int = Query(default=0, ge=0), db: Session = Depends(get_db)):
    query = db.query(Suggestion).join(Movie, Movie.id == Suggestion.movie_id).outerjoin(Profile, Profile.user_id == Suggestion.user_id).filter(Suggestion.id > after, public_movie_condition())
    if q:
        term = "%" + q.replace("%", "\\%").replace("_", "\\_") + "%"
        query = query.filter(or_(*[col.ilike(term, escape="\\") for col in (Movie.title, Profile.nickname, Suggestion.original_name, Suggestion.replacement_name, Suggestion.role)]))
    if user_id: query = query.filter(Suggestion.user_id == user_id)
    if reported: query = query.filter(db.query(Report.id).filter(Report.suggestion_id == Suggestion.id, Report.resolved.is_(False)).exists())
    rows = query.order_by(Suggestion.id).limit(21).all()
    page = rows[:20]
    items = serialize(db, page)
    ids = [r.id for r in page]
    reports = db.query(Report).filter(Report.suggestion_id.in_(ids)).order_by(Report.id).all() if ids else []
    movies = {m.id: m.title for m in db.query(Movie).filter(Movie.id.in_({r.movie_id for r in page}))} if page else {}
    profiles = {p.user_id: p for p in db.query(Profile).filter(Profile.user_id.in_({r.user_id for r in page}))} if page else {}
    for row, item in zip(page, items):
        item.update(user_id=row.user_id, hidden=row.hidden, movie_title=movies[row.movie_id], suspended=bool(profiles.get(row.user_id) and profiles[row.user_id].suspended), reports=[{"id": r.id, "user_id": r.user_id, "reason": r.reason, "resolved": r.resolved} for r in reports if r.suggestion_id == row.id])
    return {"items": items, "next_after": page[-1].id if len(rows) > 20 else None}


@admin_router.put("/{suggestion_id}")
def moderate(suggestion_id: int, payload: Moderation, db: Session = Depends(get_db)):
    owner_id = db.query(Suggestion.user_id).join(Movie, Movie.id == Suggestion.movie_id).filter(Suggestion.id == suggestion_id, public_movie_condition()).scalar()
    if owner_id is None: raise HTTPException(404, "Suggestion not found")
    db.query(User).filter(User.id == owner_id).with_for_update().one()
    row = locked(db, suggestion_id, admin=True)
    row.hidden = payload.hidden
    public = db.get(Profile, row.user_id)
    if public:
        public.suspended = payload.suspend_owner
        if payload.suspend_owner: public.nickname = f"MovieFan_{secrets.token_hex(4)}"
    db.query(Report).filter(Report.suggestion_id == row.id).update({Report.resolved: True})
    db.add(AdminAuditLog(action="dream_cast_moderate", target_type="dream_cast", target_id=str(row.id), summary=f"hidden={payload.hidden}; suspended={payload.suspend_owner}; {payload.reason}"))
    commit(db)
    return {"moderated": True}


@admin_router.get("/users/{user_id}/activity")
def account_activity(user_id: int, db: Session = Depends(get_db)):
    reactions = db.query(Reaction).join(Suggestion, Suggestion.id == Reaction.suggestion_id).join(Movie, Movie.id == Suggestion.movie_id).filter(Reaction.user_id == user_id, public_movie_condition())
    rows = reactions.order_by(Reaction.created_at.desc(), Reaction.suggestion_id.desc()).limit(50).all()
    submissions = db.query(Suggestion).join(Movie, Movie.id == Suggestion.movie_id).filter(Suggestion.user_id == user_id, public_movie_condition()).count()
    reports = db.query(Report).join(Suggestion, Suggestion.id == Report.suggestion_id).join(Movie, Movie.id == Suggestion.movie_id).filter(Report.user_id == user_id, public_movie_condition()).count()
    return {"user_id": user_id, "submissions": submissions, "reactions": reactions.count(), "reports": reports, "recent_reactions": [{"suggestion_id": r.suggestion_id, "value": r.value, "created_at": r.created_at.isoformat()} for r in rows]}
