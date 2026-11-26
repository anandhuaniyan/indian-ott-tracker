"""Versioned reading content and private account state; independent of movie data."""
from datetime import datetime, timezone
from sqlalchemy import Boolean, DateTime, Float, ForeignKey, Integer, JSON, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column
from app.database.base import Base

def now():
    return datetime.now(timezone.utc)

class ReaderNovel(Base):
    __tablename__ = "reader_novels"
    id: Mapped[int] = mapped_column(primary_key=True)
    slug: Mapped[str] = mapped_column(String(120), unique=True, index=True)
    title: Mapped[str] = mapped_column(String(200))
    author: Mapped[str] = mapped_column(String(120))
    description: Mapped[str] = mapped_column(Text, default="")
    genres: Mapped[list] = mapped_column(JSON, default=list)
    status: Mapped[str] = mapped_column(String(20), default="draft", index=True)
    completed: Mapped[bool] = mapped_column(Boolean, default=False)
    featured: Mapped[bool] = mapped_column(Boolean, default=False)
    cover_asset_id: Mapped[int | None] = mapped_column(Integer)
    published_metadata: Mapped[dict | None] = mapped_column(JSON)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now, onupdate=now)

class ReaderChapter(Base):
    __tablename__ = "reader_chapters"
    __table_args__ = (UniqueConstraint("novel_id", "position", name="uq_reader_chapter_position"),)
    id: Mapped[int] = mapped_column(primary_key=True)
    novel_id: Mapped[int] = mapped_column(ForeignKey("reader_novels.id", ondelete="CASCADE"), index=True)
    position: Mapped[int] = mapped_column(Integer)
    draft_version: Mapped[int] = mapped_column(Integer, default=0)
    published_version: Mapped[int | None] = mapped_column(Integer)

class ReaderChapterRevision(Base):
    __tablename__ = "reader_chapter_revisions"
    __table_args__ = (UniqueConstraint("chapter_id", "version", name="uq_reader_revision"),)
    id: Mapped[int] = mapped_column(primary_key=True)
    chapter_id: Mapped[int] = mapped_column(ForeignKey("reader_chapters.id", ondelete="CASCADE"), index=True)
    version: Mapped[int] = mapped_column(Integer)
    title: Mapped[str] = mapped_column(String(200))
    atmosphere: Mapped[dict] = mapped_column(JSON, default=dict)
    content_hash: Mapped[str] = mapped_column(String(64))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now)

class ReaderPassage(Base):
    __tablename__ = "reader_passages"
    __table_args__ = (UniqueConstraint("revision_id", "stable_id", name="uq_reader_passage_id"), UniqueConstraint("revision_id", "position", name="uq_reader_passage_order"))
    id: Mapped[int] = mapped_column(primary_key=True)
    revision_id: Mapped[int] = mapped_column(ForeignKey("reader_chapter_revisions.id", ondelete="CASCADE"), index=True)
    stable_id: Mapped[str] = mapped_column(String(64), index=True)
    position: Mapped[int] = mapped_column(Integer)
    content: Mapped[str] = mapped_column(Text)

class ReaderCinematicEvent(Base):
    __tablename__ = "reader_cinematic_events"
    id: Mapped[int] = mapped_column(primary_key=True)
    revision_id: Mapped[int] = mapped_column(ForeignKey("reader_chapter_revisions.id", ondelete="CASCADE"), index=True)
    passage_id: Mapped[str] = mapped_column(String(64), index=True)
    event_type: Mapped[str] = mapped_column(String(40))
    config: Mapped[dict] = mapped_column(JSON, default=dict)

class ReaderMediaAsset(Base):
    __tablename__ = "reader_media_assets"
    id: Mapped[int] = mapped_column(primary_key=True)
    novel_id: Mapped[int] = mapped_column(ForeignKey("reader_novels.id", ondelete="CASCADE"), index=True)
    filename: Mapped[str] = mapped_column(String(200))
    storage_name: Mapped[str] = mapped_column(String(64), unique=True)
    media_type: Mapped[str] = mapped_column(String(40))
    size: Mapped[int] = mapped_column(Integer)
    duration: Mapped[float | None] = mapped_column(Float)
    usage: Mapped[str] = mapped_column(String(120))
    license: Mapped[str] = mapped_column(String(500))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now)

class ReaderProgress(Base):
    __tablename__ = "reader_progress"
    __table_args__ = (UniqueConstraint("user_id", "novel_id", name="uq_reader_progress_user_novel"),)
    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    novel_id: Mapped[int] = mapped_column(ForeignKey("reader_novels.id", ondelete="CASCADE"), index=True)
    chapter_id: Mapped[int] = mapped_column(ForeignKey("reader_chapters.id", ondelete="CASCADE"))
    passage_id: Mapped[str] = mapped_column(String(64))
    percent: Mapped[float] = mapped_column(Float, default=0)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now, onupdate=now)

class ReaderBookmark(Base):
    __tablename__ = "reader_bookmarks"
    __table_args__ = (UniqueConstraint("user_id", "chapter_id", "passage_id", name="uq_reader_bookmark"),)
    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    novel_id: Mapped[int] = mapped_column(ForeignKey("reader_novels.id", ondelete="CASCADE"), index=True)
    chapter_id: Mapped[int] = mapped_column(ForeignKey("reader_chapters.id", ondelete="CASCADE"))
    passage_id: Mapped[str] = mapped_column(String(64))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now)

class ReaderPreference(Base):
    __tablename__ = "reader_preferences"
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), primary_key=True)
    settings: Mapped[dict] = mapped_column(JSON, default=dict)
