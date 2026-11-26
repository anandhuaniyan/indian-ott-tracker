"""Manuscript parsing, immutable revisions and publication snapshots."""
import hashlib
import re
import uuid
from difflib import SequenceMatcher
from fastapi import HTTPException
from sqlalchemy import and_, or_
from sqlalchemy.orm import Session
from app.models.reader import ReaderNovel, ReaderChapter, ReaderChapterRevision, ReaderPassage, ReaderCinematicEvent, ReaderMediaAsset

ENVIRONMENTS = {"forest", "wind", "rain", "thunderstorm", "cave", "haunted-building", "underground-chamber", "temple", "night-insects", "silence"}
VISUALS = {"fog", "mist", "rain", "lightning", "shadows", "candle", "dust", "eyes", "symbols", "particles", "glow", "silhouette", "blackout"}
SOUNDS = {"heartbeat", "footsteps", "breathing", "whisper", "scream", "door-creak", "door-slam", "metallic-impact", "drone", "impact", "thunder", "music"}
EVENT_TYPES = {"corner_watcher", "scene", "suspense", "reveal", "appearance", "jump-scare", "transformation", "ritual", "blackout", "chapter-ending"}

def parse_manuscript(source: str) -> list[dict]:
    if len(source.encode("utf-8")) > 2_000_000:
        raise ValueError("Manuscript exceeds 2 MB")
    normalized = source.lstrip("\ufeff").replace("\r\n", "\n").replace("\r", "\n")
    matches = list(re.finditer(r"^# CHAPTER ([A-Z]+|\d+)\s*\n## ([^\n]+)\n", normalized, re.MULTILINE))
    if not matches or len(matches) > 100:
        raise ValueError("Use # CHAPTER ONE (or a number), followed by ## Chapter title; maximum 100 chapters")
    result = []
    for index, match in enumerate(matches):
        body = normalized[match.end():matches[index + 1].start() if index + 1 < len(matches) else len(normalized)]
        paragraphs = [p.strip() for p in re.split(r"\n\s*\n", body) if p.strip() and p.strip() != "---"]
        if not paragraphs or len(paragraphs) > 1000 or any(len(p) > 20_000 for p in paragraphs):
            raise ValueError("Each chapter needs 1–1000 passages, each at most 20,000 characters")
        result.append({"position": index + 1, "title": match[2].strip(), "passages": paragraphs})
    return result

def revision(db: Session, chapter: ReaderChapter, draft=False):
    version = chapter.draft_version if draft else chapter.published_version
    return db.query(ReaderChapterRevision).filter_by(chapter_id=chapter.id, version=version).first() if version else None

def passages(db: Session, rev: ReaderChapterRevision):
    return db.query(ReaderPassage).filter_by(revision_id=rev.id).order_by(ReaderPassage.position).limit(1000).all()

def write_revision(db, chapter, title, texts, atmosphere=None, expected_version=None):
    if expected_version is not None and chapter.draft_version != expected_version:
        raise HTTPException(409, "This draft changed. Reload before saving.")
    previous = revision(db, chapter, True)
    old = passages(db, previous) if previous else []
    matched = {}
    for block in SequenceMatcher(a=[p.content for p in old], b=texts, autojunk=False).get_matching_blocks():
        for offset in range(block.size): matched[block.b + offset] = old[block.a + offset].stable_id
    for tag, old_start, old_end, new_start, new_end in SequenceMatcher(a=[p.content for p in old], b=texts, autojunk=False).get_opcodes():
        if tag == "replace":
            # Editing an existing paragraph keeps its identity; unchanged blocks
            # remain matched independently, so inserted prose never shifts their IDs.
            for offset in range(min(old_end-old_start, new_end-new_start)):
                matched[new_start+offset] = old[old_start+offset].stable_id
    chapter.draft_version += 1
    rev = ReaderChapterRevision(chapter_id=chapter.id, version=chapter.draft_version, title=title,
        atmosphere=atmosphere if atmosphere is not None else previous.atmosphere if previous else {"environment": "silence", "visuals": []},
        content_hash=hashlib.sha256("\n\n".join(texts).encode()).hexdigest())
    db.add(rev); db.flush()
    ids = set()
    for index, text in enumerate(texts):
        stable = matched.get(index) or str(uuid.uuid5(uuid.NAMESPACE_URL, f"ott-reader:{chapter.id}:{hashlib.sha256(text.encode()).hexdigest()}:{index}"))
        if stable in ids: stable = str(uuid.uuid4())
        ids.add(stable)
        db.add(ReaderPassage(revision_id=rev.id, stable_id=stable, position=index + 1, content=text))
    if previous:
        for event in db.query(ReaderCinematicEvent).filter_by(revision_id=previous.id).all():
            if event.passage_id in ids:
                db.add(ReaderCinematicEvent(revision_id=rev.id, passage_id=event.passage_id, event_type=event.event_type, config=dict(event.config)))
    db.flush()
    return rev

def novel_metadata(novel):
    return {"title": novel.title, "author": novel.author, "description": novel.description, "genres": novel.genres,
        "completed": novel.completed, "featured": novel.featured, "cover_asset_id": novel.cover_asset_id}

def publish(db, novel):
    chapters = db.query(ReaderChapter).filter_by(novel_id=novel.id).order_by(ReaderChapter.position).with_for_update().all()
    if not chapters or any(not revision(db, ch, True) for ch in chapters):
        raise HTTPException(422, "Add a draft chapter before publishing")
    for ch in chapters: ch.published_version = ch.draft_version
    novel.published_metadata = {**novel_metadata(novel), "chapter_order": [ch.id for ch in chapters]}
    novel.status = "published"

def novel_payload(db, novel, draft=False):
    metadata = novel_metadata(novel) if draft else novel.published_metadata or {}
    chapters = db.query(ReaderChapter).filter_by(novel_id=novel.id).order_by(ReaderChapter.position).limit(100).all()
    by_id = {ch.id: ch for ch in chapters}
    ordered = chapters if draft else [by_id[i] for i in metadata.get("chapter_order", []) if i in by_id]
    revisions = db.query(ReaderChapterRevision).filter(or_(*[and_(ReaderChapterRevision.chapter_id == ch.id, ReaderChapterRevision.version == (ch.draft_version if draft else ch.published_version)) for ch in ordered])).limit(100).all() if ordered else []
    by_revision = {(r.chapter_id, r.version): r for r in revisions}
    result = []
    for ch in ordered:
        rev = by_revision.get((ch.id, ch.draft_version if draft else ch.published_version))
        if rev: result.append({"id": ch.id, "position": len(result) + 1, "title": rev.title, "version": rev.version})
    cover = metadata.get("cover_asset_id")
    return {"id": novel.id, "slug": novel.slug, **metadata, "status": novel.status,
        "cover_url": f"/api/v1/readers-corner/assets/{cover}" if cover else "/readers/hollow-crown.svg" if novel.slug == "the-hollow-crown" else "/readers/book.svg",
        "chapters": result, "chapter_count": len(result), "created_at": novel.created_at.isoformat()}

def chapter_payload(db, novel, chapter, draft=False):
    rev = revision(db, chapter, draft)
    if not rev: raise HTTPException(404, "Chapter not published")
    records = passages(db, rev)
    events = db.query(ReaderCinematicEvent).filter_by(revision_id=rev.id).order_by(ReaderCinematicEvent.id).limit(300).all()
    position = chapter.position if draft else novel.published_metadata["chapter_order"].index(chapter.id) + 1
    asset_ids = {value for e in events for value in [e.config.get("asset_id"), e.config.get("visual_asset_id")] if value}
    for e in events:
        watcher=e.config.get('watcher') or {}
        if watcher.get('close_asset_id'):asset_ids.add(watcher['close_asset_id'])
        scene=e.config.get('scene') or {}
        if scene.get('mobile_asset_id'):asset_ids.add(scene['mobile_asset_id'])
        asset_ids.update(cue['asset_id'] for cue in scene.get('cues',[]) if cue.get('asset_id'))
    asset_ids.update(value for value in [rev.atmosphere.get("music_asset_id"), rev.atmosphere.get("ambience_asset_id")] if value)
    credits = [{"filename": a.filename, "license": a.license} for a in db.query(ReaderMediaAsset).filter(ReaderMediaAsset.novel_id == novel.id, ReaderMediaAsset.id.in_(asset_ids)).order_by(ReaderMediaAsset.id).limit(200).all()] if asset_ids else []
    return {"id": chapter.id, "novel_id": novel.id, "position": position, "version": rev.version, "title": rev.title,
        "atmosphere": rev.atmosphere, "content_hash": rev.content_hash, "media_credits": credits,
        "passages": [{"id": p.stable_id, "position": p.position, "content": p.content} for p in records],
        "events": [{"id": str(e.id), "passage_id": e.passage_id, "type": e.event_type, **e.config} for e in events]}
