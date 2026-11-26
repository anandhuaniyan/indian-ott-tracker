"""Reader's Corner: bounded public reads, private account state, protected publishing."""
import io
import re
import uuid
import wave
from pathlib import Path
from typing import Literal
from fastapi import APIRouter, Depends, File, Form, HTTPException, Query, Request, Response, UploadFile
from fastapi.responses import FileResponse, HTMLResponse
from PIL import Image, UnidentifiedImageError
from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator
from sqlalchemy import func, or_
from sqlalchemy.orm import Session
from app.config.settings import settings
from app.core.rate_limit import limit
from app.core.session_auth import require_admin_session, require_same_origin
from app.core.user_auth import require_user, require_user_same_origin
from app.database.connection import get_db
from app.models.community_rating import User
from app.models.reader import ReaderNovel, ReaderChapter, ReaderChapterRevision, ReaderPassage, ReaderCinematicEvent, ReaderMediaAsset, ReaderProgress, ReaderBookmark, ReaderPreference
from app.services.reader import ENVIRONMENTS, VISUALS, SOUNDS, EVENT_TYPES, parse_manuscript, revision, passages, write_revision, publish, novel_metadata, novel_payload, chapter_payload

router = APIRouter(prefix="/api/v1/readers-corner", tags=["Reader's Corner"])
admin_router = APIRouter(prefix="/api/v1/admin/readers-corner", tags=["Reader administration"], dependencies=[Depends(require_admin_session), Depends(require_same_origin)])
account_router = APIRouter(prefix="/api/v1/readers-corner/me", tags=["Private reading state"], dependencies=[Depends(require_user_same_origin)])

class Input(BaseModel):
    model_config = ConfigDict(extra="forbid")

class NovelInput(Input):
    title: str = Field(min_length=1, max_length=200)
    slug: str = Field(pattern=r"^[a-z0-9]+(?:-[a-z0-9]+)*$", max_length=120)
    author: str = Field(min_length=1, max_length=120)
    description: str = Field(default="", max_length=5000)
    genres: list[str] = Field(default_factory=list, max_length=8)
    completed: bool = False
    featured: bool = False
    cover_asset_id: int | None = None
    @field_validator("genres")
    @classmethod
    def genre_valid(cls, values):
        if any(not value.strip() or len(value) > 40 for value in values): raise ValueError("Genres must contain 1–40 characters")
        return values

class Atmosphere(Input):
    environment: str = "silence"
    visuals: list[str] = Field(default_factory=list, max_length=4)
    music: bool = False
    musicTone: float = Field(default=130.81, ge=65, le=262)
    music_asset_id: int | None = None
    ambience_asset_id: int | None = None
    @field_validator("environment")
    @classmethod
    def environment_valid(cls, value):
        if value not in ENVIRONMENTS: raise ValueError("Unsupported environment")
        return value
    @field_validator("visuals")
    @classmethod
    def visual_valid(cls, value):
        if any(v not in VISUALS for v in value): raise ValueError("Unsupported visual")
        return value

class ChapterInput(Input):
    title: str = Field(min_length=1, max_length=200)
    passages: list[str] = Field(min_length=1, max_length=1000)
    expected_version: int = Field(default=0, ge=0)
    atmosphere: Atmosphere = Field(default_factory=Atmosphere)
    @field_validator("passages")
    @classmethod
    def passage_valid(cls, values):
        if any(not p.strip() or len(p) > 20_000 for p in values): raise ValueError("Passages must contain 1–20,000 characters")
        if sum(len(p.encode()) for p in values) > 2_000_000: raise ValueError("Chapter too large")
        return values

class ImportInput(Input):
    manuscript: str = Field(min_length=1, max_length=2_000_000)
    replace_drafts: bool = False

class SpatialCue(Input):
    asset_id: int = Field(gt=0)
    channel: Literal['spatial', 'voices', 'horror', 'impact'] = 'horror'
    at: float = Field(default=0, ge=0, le=12)
    duration: float = Field(default=1, ge=0.1, le=8)
    offset: float = Field(default=0, ge=0, le=30)
    gain: float = Field(default=0.5, ge=0, le=1)
    x: float = Field(default=0, ge=-10, le=10)
    endX: float | None = Field(default=None, ge=-10, le=10)
    z: float = Field(default=-1, ge=-10, le=-0.1)
    reverb: bool = False
    lowpass: float | None = Field(default=None, ge=80, le=16000)

class CinematicScene(Input):
    kind: Literal['mirror', 'creature', 'peripheral', 'environment', 'doorway', 'hands'] = 'mirror'
    columns: int = Field(default=4, ge=1, le=8)
    rows: int = Field(default=2, ge=1, le=8)
    frames: int = Field(default=8, ge=2, le=32)
    mobile_asset_id: int | None = Field(default=None, gt=0)
    tension: float = Field(default=3.2, ge=1, le=6)
    hold: float = Field(default=0.7, ge=0.2, le=2)
    cues: list[SpatialCue] = Field(default_factory=list, max_length=4)
    @model_validator(mode='after')
    def bounded_scene(self):
        if self.frames > self.columns * self.rows: raise ValueError('Frame count exceeds sprite grid')
        if len({cue.channel for cue in self.cues}) != len(self.cues): raise ValueError('Use one scheduled cue per independent channel')
        if any(cue.at + cue.duration > self.tension + self.hold + 1 for cue in self.cues): raise ValueError('Audio cue extends beyond scene')
        return self

class CornerWatcher(Input):
    appearance_passage_id: str = Field(min_length=1, max_length=64)
    trigger_passage_id: str = Field(min_length=1, max_length=64)
    close_asset_id: int = Field(gt=0)
    corner: Literal['top-right', 'bottom-right', 'top-left'] = 'top-right'
    size: int = Field(default=112, ge=48, le=160)
    appearance_delay: float = Field(default=0.2, ge=0, le=3)
    stare_duration: float = Field(default=3, ge=1, le=12)
    idle: Literal['still', 'head-tilt', 'disappear'] = 'head-tilt'
    scare: Literal['cut-close', 'snap-forward'] = 'cut-close'
    hold: float = Field(default=0.55, ge=0.2, le=1)
    exit: Literal['cut', 'quick-fade'] = 'cut'
    reduced_motion: Literal['still-corner', 'still-close'] = 'still-corner'
    replay_policy: Literal['once', 'manual-only'] = 'once'

class EventInput(Input):
    passage_id: str = Field(min_length=1, max_length=64)
    type: str
    environment: str | None = None
    visuals: list[str] = Field(default_factory=list, max_length=4)
    sound: str | None = None
    channel: Literal["ambience", "music", "suspense", "effects", "voices"] = "effects"
    asset_id: int | None = None
    visual_asset_id: int | None = None
    intensity: float = Field(default=0.35, ge=0, le=1)
    duration: float = Field(default=4, ge=0.2, le=60)
    fade: float = Field(default=1.5, ge=0.1, le=10)
    delay: float = Field(default=0, ge=0, le=3)
    priority: int = Field(default=1, ge=0, le=5)
    replay: Literal["once", "scene"] = "once"
    persistent: bool = False
    enabled: bool = True
    cinematic: bool = False
    scene: CinematicScene | None = None
    watcher: CornerWatcher | None = None
    buildup: float = Field(default=0.8, ge=0, le=5)
    entrance: Literal["approach", "materialize", "cross"] = "approach"
    direction: Literal["center", "left", "right"] = "center"
    entranceDuration: float = Field(default=0.12, ge=0.05, le=2)
    exit: Literal["dissolve", "retreat"] = "dissolve"
    exitDuration: float = Field(default=0.5, ge=0.1, le=2)
    @model_validator(mode="after")
    def cinematic_valid(self):
        if self.type == 'corner_watcher':
            if not self.cinematic or not self.watcher or self.scene: raise ValueError('Corner watchers require cinematic watcher configuration only')
            if self.watcher.trigger_passage_id != self.passage_id: raise ValueError('Watcher trigger must match the assigned passage')
        elif self.watcher: raise ValueError('Watcher configuration requires corner_watcher type')
        if self.scene and not self.cinematic: raise ValueError('Animated scenes require cinematic mode')
        if self.cinematic:
            if not self.visual_asset_id or not self.asset_id:
                raise ValueError("Cinematic appearances require a creature image and a recorded sound asset")
            if self.persistent or self.type == "scene" or self.replay != "once":
                raise ValueError("Cinematic appearances must be nonpersistent, once per chapter session")
            if self.duration > 8 or self.entranceDuration > self.duration:
                raise ValueError("Cinematic appearances must last at most 8 seconds and fit their entrance")
            if self.channel not in {"effects", "voices", "suspense"}:
                raise ValueError("Cinematic recordings require an effects, voices or suspense channel")
        return self
    @field_validator("type")
    @classmethod
    def type_valid(cls, v):
        if v not in EVENT_TYPES: raise ValueError("Unsupported event type")
        return v
    @field_validator("environment")
    @classmethod
    def env_valid(cls, v):
        if v is not None and v not in ENVIRONMENTS: raise ValueError("Unsupported environment")
        return v
    @field_validator("sound")
    @classmethod
    def sound_valid(cls, v):
        if v is not None and v not in SOUNDS: raise ValueError("Unsupported sound")
        return v
    @field_validator("visuals")
    @classmethod
    def visuals_valid(cls, v):
        if any(x not in VISUALS for x in v): raise ValueError("Unsupported visual")
        return v

class EventsInput(Input):
    expected_version: int = Field(ge=1)
    events: list[EventInput] = Field(max_length=300)

class OrderInput(Input):
    chapter_ids: list[int] = Field(min_length=1, max_length=100)

class LocationInput(Input):
    novel_id: int
    chapter_id: int
    passage_id: str = Field(min_length=1, max_length=64)

class PreferenceInput(Input):
    theme: Literal["light", "dark", "cinematic", "plain"] = "cinematic"
    fontSize: int = Field(default=20, ge=16, le=32)
    lineHeight: float = Field(default=1.85, ge=1.4, le=2.4)
    width: int = Field(default=720, ge=480, le=920)
    sound: bool = False
    bgmEnabled: bool = True
    ambienceEnabled: bool = True
    ambienceVolume: float = Field(default=0.3, ge=0, le=0.6)
    effectsVolume: float = Field(default=0.3, ge=0, le=0.6)
    musicVolume: float = Field(default=0.15, ge=0, le=0.6)
    intensity: float = Field(default=0.4, ge=0, le=1)
    jumpScares: bool = False
    horrorMode: bool = False
    horrorVolume: float = Field(default=0.3, ge=0, le=0.6)
    spatialVolume: float = Field(default=0.2, ge=0, le=0.6)
    voicesVolume: float = Field(default=0.25, ge=0, le=0.6)
    impactVolume: float = Field(default=0.3, ge=0, le=0.6)
    flashing: bool = False
    reducedMotion: bool = False

def _novel(db, novel_id, lock=False):
    query = db.query(ReaderNovel).filter_by(id=novel_id)
    novel = query.with_for_update().first() if lock else query.first()
    if not novel: raise HTTPException(404, "Novel not found")
    return novel

def _public(db, slug):
    novel = db.query(ReaderNovel).filter(ReaderNovel.slug==slug, ReaderNovel.status.in_(["published", "coming-soon"])).first()
    if not novel or not novel.published_metadata: raise HTTPException(404, "Novel not published")
    return novel

def _chapter(db, novel, chapter_id, draft=False):
    chapter = db.query(ReaderChapter).filter_by(id=chapter_id, novel_id=novel.id).first()
    if not chapter or (not draft and chapter.id not in (novel.published_metadata or {}).get("chapter_order", [])):
        raise HTTPException(404, "Chapter not found")
    return chapter

def _asset_owner(db, novel, asset_id, kind=None):
    if asset_id is None: return
    asset = db.query(ReaderMediaAsset).filter_by(id=asset_id, novel_id=novel.id).first()
    if not asset or (kind and not asset.media_type.startswith(kind)): raise HTTPException(422, "Invalid novel media asset")
    return asset

@router.get("")
def catalogue(request: Request, q: str = Query(default="", max_length=120), genre: str = Query(default="", max_length=40), page: int = Query(default=1, ge=1, le=1000), db: Session = Depends(get_db)):
    limit(request, "reader-catalogue", 120, 60)
    # Filter published snapshot metadata, never draft fields.
    query = db.query(ReaderNovel).filter(ReaderNovel.status.in_(["published", "coming-soon"]), ReaderNovel.published_metadata.is_not(None))
    if q:
        pattern = '%' + q.replace('\\', '\\\\').replace('%', '\\%').replace('_', '\\_') + '%'
        query = query.filter(or_(*[ReaderNovel.published_metadata[key].as_string().ilike(pattern, escape='\\') for key in ["title", "author", "description"]]))
    if genre: query = query.filter(ReaderNovel.published_metadata["genres"].as_string().ilike('%"' + genre.replace('%', '\\%').replace('_', '\\_') + '"%', escape='\\'))
    total = query.count()
    rows = query.order_by(ReaderNovel.created_at.desc(), ReaderNovel.id.desc()).offset((page-1)*50).limit(50).all()
    counts = dict(db.query(ReaderProgress.novel_id, func.count(ReaderProgress.id)).filter(ReaderProgress.novel_id.in_([n.id for n in rows])).group_by(ReaderProgress.novel_id).all()) if rows else {}
    return {"items": [{**novel_payload(db, n), "reader_count": counts.get(n.id, 0)} for n in rows], "total": total, "page": page, "pages": max(1, (total+49)//50)}

@router.get("/novels/{slug}")
def novel_detail(slug: str, db: Session = Depends(get_db)):
    novel = _public(db, slug)
    return novel_payload(db, novel)

@router.get("/novels/{slug}/chapters/{chapter_id}")
def read_chapter(slug: str, chapter_id: int, request: Request, db: Session = Depends(get_db)):
    limit(request, "reader-chapter", 180, 60)
    novel = _public(db, slug)
    if novel.status != "published": raise HTTPException(404, "Chapter not published")
    return chapter_payload(db, novel, _chapter(db, novel, chapter_id))

@admin_router.get("")
def admin_catalogue(db: Session = Depends(get_db)):
    return {"items": [novel_payload(db, n, True) for n in db.query(ReaderNovel).filter(ReaderNovel.status != "archived").order_by(ReaderNovel.id.desc()).limit(100).all()]}

@admin_router.post("/novels", status_code=201)
def create_novel(body: NovelInput, db: Session = Depends(get_db)):
    if db.query(ReaderNovel).filter_by(slug=body.slug).first(): raise HTTPException(409, "Slug already exists")
    if body.cover_asset_id: raise HTTPException(422, "Upload a cover after creating the novel")
    novel = ReaderNovel(**body.model_dump()); db.add(novel); db.commit()
    return novel_payload(db, novel, True)

@admin_router.post("/flagship", status_code=201)
def import_original_flagship(request: Request, db: Session = Depends(get_db)):
    from app.services.reader_flagship import import_flagship
    limit(request, "reader-flagship", 5, 60)
    try: novel, _coverage = import_flagship(db)
    except ValueError as exc: db.rollback(); raise HTTPException(409, str(exc))
    db.commit(); return novel_payload(db, novel, True)

@admin_router.get("/novels/{novel_id}")
def admin_novel(novel_id: int, db: Session = Depends(get_db)):
    return novel_payload(db, _novel(db, novel_id), True)

@admin_router.put("/novels/{novel_id}")
def edit_novel(novel_id: int, body: NovelInput, db: Session = Depends(get_db)):
    novel = _novel(db, novel_id, True)
    if body.slug != novel.slug: raise HTTPException(422, "The stable novel URL cannot be changed")
    _asset_owner(db, novel, body.cover_asset_id, "image/")
    for key, value in body.model_dump().items(): setattr(novel, key, value)
    db.commit(); return novel_payload(db, novel, True)

@admin_router.delete("/novels/{novel_id}")
def archive_novel(novel_id: int, db: Session = Depends(get_db)):
    novel = _novel(db, novel_id, True)
    novel.status = "archived"
    db.commit(); return {"archived": True, "preserved_content": True}

@admin_router.post("/novels/{novel_id}/import")
def import_manuscript(novel_id: int, body: ImportInput, request: Request, db: Session = Depends(get_db)):
    limit(request, "reader-import", 10, 60)
    novel = _novel(db, novel_id, True)
    try: parsed = parse_manuscript(body.manuscript)
    except ValueError as exc: raise HTTPException(422, str(exc))
    existing = db.query(ReaderChapter).filter_by(novel_id=novel.id).order_by(ReaderChapter.position).all()
    if existing and not body.replace_drafts: raise HTTPException(409, "Select replace drafts to import over existing chapters")
    if existing and len(existing) != len(parsed): raise HTTPException(422, "Chapter counts differ; edit chapters individually to preserve stable locations")
    for index, item in enumerate(parsed):
        chapter = existing[index] if existing else ReaderChapter(novel_id=novel.id, position=item["position"], draft_version=0)
        if not existing: db.add(chapter); db.flush()
        write_revision(db, chapter, item["title"], item["passages"])
    db.commit(); return novel_payload(db, novel, True)

@admin_router.post("/novels/{novel_id}/chapters", status_code=201)
def create_chapter(novel_id: int, body: ChapterInput, db: Session = Depends(get_db)):
    novel = _novel(db, novel_id, True)
    count = db.query(ReaderChapter).filter_by(novel_id=novel.id).count()
    if count >= 100: raise HTTPException(422, "Maximum 100 chapters")
    _asset_owner(db, novel, body.atmosphere.music_asset_id, "audio/"); _asset_owner(db, novel, body.atmosphere.ambience_asset_id, "audio/")
    chapter = ReaderChapter(novel_id=novel.id, position=count+1, draft_version=0)
    db.add(chapter); db.flush(); write_revision(db, chapter, body.title, body.passages, body.atmosphere.model_dump(), 0)
    db.commit(); return chapter_payload(db, novel, chapter, True)

@admin_router.get("/novels/{novel_id}/chapters/{chapter_id}")
def draft_chapter(novel_id: int, chapter_id: int, db: Session = Depends(get_db)):
    novel = _novel(db, novel_id)
    return chapter_payload(db, novel, _chapter(db, novel, chapter_id, True), True)

@admin_router.put("/novels/{novel_id}/chapters/{chapter_id}")
def edit_chapter(novel_id: int, chapter_id: int, body: ChapterInput, db: Session = Depends(get_db)):
    novel = _novel(db, novel_id, True); chapter = _chapter(db, novel, chapter_id, True)
    _asset_owner(db, novel, body.atmosphere.music_asset_id, "audio/"); _asset_owner(db, novel, body.atmosphere.ambience_asset_id, "audio/")
    write_revision(db, chapter, body.title, body.passages, body.atmosphere.model_dump(), body.expected_version)
    db.commit(); return chapter_payload(db, novel, chapter, True)

@admin_router.put("/novels/{novel_id}/order")
def reorder(novel_id: int, body: OrderInput, db: Session = Depends(get_db)):
    novel = _novel(db, novel_id, True)
    chapters = db.query(ReaderChapter).filter_by(novel_id=novel.id).all()
    if set(body.chapter_ids) != {ch.id for ch in chapters} or len(body.chapter_ids) != len(chapters): raise HTTPException(422, "Include each chapter exactly once")
    for ch in chapters: ch.position = -ch.id
    db.flush()
    by_id = {ch.id: ch for ch in chapters}
    for i, cid in enumerate(body.chapter_ids): by_id[cid].position = i+1
    db.commit(); return novel_payload(db, novel, True)

@admin_router.put("/novels/{novel_id}/chapters/{chapter_id}/events")
def assign_events(novel_id: int, chapter_id: int, body: EventsInput, db: Session = Depends(get_db)):
    novel = _novel(db, novel_id, True); chapter = _chapter(db, novel, chapter_id, True)
    old = revision(db, chapter, True); records = passages(db, old)
    ids = {p.stable_id for p in records}
    for event in body.events:
        if event.passage_id not in ids: raise HTTPException(422, "Event passage does not belong to this chapter")
        if event.watcher:
            positions = {p.stable_id: i for i, p in enumerate(records)}
            if event.watcher.appearance_passage_id not in positions or positions[event.watcher.appearance_passage_id] >= positions[event.passage_id]: raise HTTPException(422, 'Watcher appearance must precede its trigger in the same chapter')
            _asset_owner(db, novel, event.watcher.close_asset_id, 'image/')
        _asset_owner(db, novel, event.asset_id, "audio/"); _asset_owner(db, novel, event.visual_asset_id, "image/")
        if event.scene:
            _asset_owner(db, novel, event.scene.mobile_asset_id, 'image/')
            for cue in event.scene.cues: _asset_owner(db, novel, cue.asset_id, 'audio/')
    rev = write_revision(db, chapter, old.title, [p.content for p in records], old.atmosphere, body.expected_version)
    db.query(ReaderCinematicEvent).filter_by(revision_id=rev.id).delete()
    for event in body.events:
        config = event.model_dump(exclude={"passage_id", "type"})
        db.add(ReaderCinematicEvent(revision_id=rev.id, passage_id=event.passage_id, event_type=event.type, config=config))
    db.commit(); return chapter_payload(db, novel, chapter, True)

@admin_router.post("/novels/{novel_id}/publication/{action}")
def publication(novel_id: int, action: Literal["publish", "unpublish", "coming-soon"], db: Session = Depends(get_db)):
    novel = _novel(db, novel_id, True)
    if action == "publish": publish(db, novel)
    elif action == "coming-soon":
        novel.published_metadata = {**novel_metadata(novel), "chapter_order": []}
        novel.status = "coming-soon"
    else: novel.status = "draft"
    db.commit(); return novel_payload(db, novel, True)

def _location(db, body):
    novel = _novel(db, body.novel_id)
    if novel.status != "published": raise HTTPException(404, "Novel not published")
    chapter = _chapter(db, novel, body.chapter_id)
    rev = revision(db, chapter)
    passage = db.query(ReaderPassage).filter_by(revision_id=rev.id, stable_id=body.passage_id).first()
    if not passage: raise HTTPException(422, "Unknown published passage")
    ids = novel.published_metadata["chapter_order"]
    count = db.query(ReaderPassage).filter_by(revision_id=rev.id).count()
    return (ids.index(chapter.id) + passage.position / count) / len(ids) * 100

def _lock_reader(db, user):
    # Serialize same-account mutations (including first-time upserts) across tabs.
    db.query(User.id).filter(User.id == user.id).with_for_update().one()

@account_router.get("")
def account_state(response: Response, user=Depends(require_user), db: Session = Depends(get_db)):
    response.headers["Cache-Control"] = "no-store, private"
    progress = db.query(ReaderProgress).filter_by(user_id=user.id).order_by(ReaderProgress.updated_at.desc()).limit(100).all()
    bookmarks = db.query(ReaderBookmark).filter_by(user_id=user.id).order_by(ReaderBookmark.created_at.desc()).limit(200).all()
    preference = db.get(ReaderPreference, user.id)
    return {"progress": [{"novel_id": p.novel_id, "chapter_id": p.chapter_id, "passage_id": p.passage_id, "percent": p.percent, "updated_at": p.updated_at.isoformat()} for p in progress],
        "bookmarks": [{"id": b.id, "novel_id": b.novel_id, "chapter_id": b.chapter_id, "passage_id": b.passage_id} for b in bookmarks], "preferences": preference.settings if preference else {}}

@account_router.post("/progress")
def save_progress(body: LocationInput, request: Request, response: Response, user=Depends(require_user), db: Session = Depends(get_db)):
    limit(request, "reader-progress", 60, 60, identity=user.id)
    _lock_reader(db, user)
    percent = _location(db, body)
    row = db.query(ReaderProgress).filter_by(user_id=user.id, novel_id=body.novel_id).first()
    if not row: row = ReaderProgress(user_id=user.id, **body.model_dump()); db.add(row)
    else:
        row.chapter_id = body.chapter_id; row.passage_id = body.passage_id
    row.percent = percent; db.commit(); response.headers["Cache-Control"] = "no-store, private"
    return {"saved": True, "percent": percent}

@account_router.post("/bookmarks")
def save_bookmark(body: LocationInput, user=Depends(require_user), db: Session = Depends(get_db)):
    _lock_reader(db, user)
    _location(db, body)
    row = db.query(ReaderBookmark).filter_by(user_id=user.id, chapter_id=body.chapter_id, passage_id=body.passage_id).first()
    if not row:
        if db.query(ReaderBookmark).filter_by(user_id=user.id).count() >= 200: raise HTTPException(422, "Maximum 200 bookmarks")
        row = ReaderBookmark(user_id=user.id, **body.model_dump()); db.add(row); db.commit()
    return {"id": row.id, **body.model_dump()}

@account_router.delete("/bookmarks/{bookmark_id}")
def remove_bookmark(bookmark_id: int, user=Depends(require_user), db: Session = Depends(get_db)):
    row = db.query(ReaderBookmark).filter_by(id=bookmark_id, user_id=user.id).first()
    if not row: raise HTTPException(404, "Bookmark not found")
    db.delete(row); db.commit(); return {"removed": True}

@account_router.post("/preferences")
def save_preferences(body: PreferenceInput, user=Depends(require_user), db: Session = Depends(get_db)):
    _lock_reader(db, user)
    row = db.get(ReaderPreference, user.id)
    if not row: row = ReaderPreference(user_id=user.id); db.add(row)
    row.settings = body.model_dump(); db.commit(); return row.settings

@admin_router.get("/analytics")
def analytics(db: Session = Depends(get_db)):
    # Aggregate only; no user IDs, names, emails or passage histories.
    return {"items": [{"novel_id": nid, "readers": readers, "average_progress": round(average or 0, 1)} for nid, readers, average in db.query(ReaderProgress.novel_id, func.count(ReaderProgress.id), func.avg(ReaderProgress.percent)).group_by(ReaderProgress.novel_id).limit(100).all()]}

def media_root():
    return Path(settings.REPORT_ISSUE_UPLOAD_ROOT).parent / "readers"

@admin_router.get("/novels/{novel_id}/assets")
def list_assets(novel_id: int, db: Session = Depends(get_db)):
    _novel(db, novel_id)
    return {"items": [{"id": a.id, "filename": a.filename, "media_type": a.media_type, "size": a.size, "duration": a.duration, "usage": a.usage, "license": a.license, "url": f"/api/v1/admin/readers-corner/assets/{a.id}"} for a in db.query(ReaderMediaAsset).filter_by(novel_id=novel_id).order_by(ReaderMediaAsset.id.desc()).limit(200).all()]}

@admin_router.post("/novels/{novel_id}/assets", status_code=201)
async def upload_asset(novel_id: int, request: Request, file: UploadFile = File(...), license: str = Form(..., min_length=1, max_length=500), usage: str = Form(..., min_length=1, max_length=120), db: Session = Depends(get_db)):
    limit(request, "reader-upload", 20, 60)
    _novel(db, novel_id)
    data = await file.read(12_000_001); await file.close()
    if not data or len(data) > 12_000_000: raise HTTPException(413, "Upload exceeds 12 MB")
    duration = None
    if data.startswith(b"RIFF") and data[8:12] == b"WAVE":
        try:
            with wave.open(io.BytesIO(data)) as audio:
                duration = audio.getnframes() / audio.getframerate()
                if audio.getnchannels() > 2 or not 0 < duration <= 180: raise ValueError()
        except (wave.Error, ValueError, EOFError): raise HTTPException(422, "Invalid WAV audio; maximum 180 seconds")
        media_type = "audio/wav"
    else:
        if len(data) > 5_000_000: raise HTTPException(413, "Images must be at most 5 MB")
        try:
            with Image.open(io.BytesIO(data)) as image:
                if image.format not in {"PNG", "JPEG", "WEBP"} or image.width * image.height > 16_000_000: raise ValueError()
                frames = getattr(image, "n_frames", 1)
                if frames > 48 or image.width * image.height * frames > 32_000_000: raise ValueError()
                if frames > 1:
                    duration = 0
                    for frame in range(frames):
                        image.seek(frame)
                        duration += max(10, image.info.get("duration", 100)) / 1000
                    if duration > 8: raise ValueError()
                    image.seek(0)
                media_type = Image.MIME[image.format]; image.verify()
        except (UnidentifiedImageError, ValueError, OSError, Image.DecompressionBombError): raise HTTPException(422, "Use a valid PNG, JPEG, WebP or WAV file")
    storage = uuid.uuid4().hex
    asset = ReaderMediaAsset(novel_id=novel_id, filename=Path(file.filename or "asset").name[:200], storage_name=storage, media_type=media_type, size=len(data), duration=duration, usage=usage, license=license)
    root = media_root(); root.mkdir(parents=True, exist_ok=True)
    target = root / storage
    target.write_bytes(data)
    try: db.add(asset); db.commit()
    except Exception:
        target.unlink(missing_ok=True); db.rollback(); raise
    return {"id": asset.id, "media_type": media_type}

def asset_response(db, asset_id, private=False):
    asset = db.get(ReaderMediaAsset, asset_id)
    if not asset: raise HTTPException(404, "Asset not found")
    novel = _novel(db, asset.novel_id)
    if not private:
        if novel.status not in {"published", "coming-soon"}: raise HTTPException(404, "Asset not published")
        referenced = (novel.published_metadata or {}).get("cover_asset_id") == asset.id
        for chapter in db.query(ReaderChapter).filter_by(novel_id=novel.id).limit(100).all():
            if chapter.id not in (novel.published_metadata or {}).get("chapter_order", []): continue
            rev = revision(db, chapter)
            if rev:
                referenced = referenced or asset.id in [rev.atmosphere.get("music_asset_id"), rev.atmosphere.get("ambience_asset_id")]
                referenced = referenced or any(asset.id in [e.config.get("asset_id"), e.config.get("visual_asset_id"), (e.config.get("watcher") or {}).get("close_asset_id"), (e.config.get("scene") or {}).get("mobile_asset_id"), *[cue.get("asset_id") for cue in (e.config.get("scene") or {}).get("cues", [])]] for e in db.query(ReaderCinematicEvent).filter_by(revision_id=rev.id).limit(300).all())
        if not referenced: raise HTTPException(404, "Asset not published")
    if not re.fullmatch(r"[0-9a-f]{32}", asset.storage_name): raise HTTPException(404, "Asset not found")
    file = media_root() / asset.storage_name
    if not file.is_file(): raise HTTPException(404, "Asset unavailable")
    return FileResponse(file, media_type=asset.media_type, headers={"Cache-Control": "no-store, private" if private else "public, max-age=300", "X-Content-Type-Options": "nosniff"})

@router.get("/assets/{asset_id}")
def public_asset(asset_id: int, db: Session = Depends(get_db)):
    return asset_response(db, asset_id)

@admin_router.get("/assets/{asset_id}")
def private_asset(asset_id: int, db: Session = Depends(get_db)):
    return asset_response(db, asset_id, True)
