"""Fantasy casting is deliberately separate from canonical credits."""
from datetime import datetime
from sqlalchemy import Boolean, CheckConstraint, DateTime, ForeignKey, Index, Integer, JSON, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column
from app.database.base import Base
from app.models.mixins import TimestampMixin


class DreamCastProfile(TimestampMixin, Base):
    __tablename__ = "dream_cast_profiles"
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), primary_key=True)
    nickname: Mapped[str] = mapped_column(String(40), nullable=False)
    suspended: Mapped[bool] = mapped_column(Boolean, default=False, server_default="false", nullable=False)


class DreamCastSuggestion(TimestampMixin, Base):
    __tablename__ = "dream_cast_suggestions"
    __table_args__ = (
        UniqueConstraint("user_id", "movie_id", "proposal_key", name="uq_dream_cast_owner_proposal"),
        Index("ix_dream_cast_movie_visible_created", "movie_id", "hidden", "created_at", "id"),
    )
    id: Mapped[int] = mapped_column(primary_key=True)
    movie_id: Mapped[int] = mapped_column(ForeignKey("movies.id", ondelete="CASCADE"), nullable=False)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    role: Mapped[str] = mapped_column(String(150), nullable=False)
    original_person_id: Mapped[int | None] = mapped_column(ForeignKey("people.id", ondelete="SET NULL"))
    replacement_person_id: Mapped[int | None] = mapped_column(ForeignKey("people.id", ondelete="SET NULL"))
    original_name: Mapped[str] = mapped_column(String(255), nullable=False)
    replacement_name: Mapped[str] = mapped_column(String(255), nullable=False)
    explanation: Mapped[str] = mapped_column(String(500), default="", nullable=False)
    proposal_key: Mapped[str] = mapped_column(String(64), nullable=False, index=True)
    hidden: Mapped[bool] = mapped_column(Boolean, default=False, server_default="false", nullable=False)


class DreamCastReaction(TimestampMixin, Base):
    __tablename__ = "dream_cast_reactions"
    __table_args__ = (CheckConstraint("value IN (-1, 1)", name="ck_dream_cast_reaction"),)
    suggestion_id: Mapped[int] = mapped_column(ForeignKey("dream_cast_suggestions.id", ondelete="CASCADE"), primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), primary_key=True, index=True)
    value: Mapped[int] = mapped_column(Integer, nullable=False)


class DreamCastReport(TimestampMixin, Base):
    __tablename__ = "dream_cast_reports"
    id: Mapped[int] = mapped_column(primary_key=True)
    suggestion_id: Mapped[int] = mapped_column(ForeignKey("dream_cast_suggestions.id", ondelete="CASCADE"), nullable=False, index=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    reason: Mapped[str] = mapped_column(String(500), nullable=False)
    resolved: Mapped[bool] = mapped_column(Boolean, default=False, server_default="false", nullable=False, index=True)
    __table_args__ = (UniqueConstraint("suggestion_id", "user_id", name="uq_dream_cast_report"),)


class DreamCastSnapshot(Base):
    __tablename__ = "dream_cast_snapshots"
    token: Mapped[str] = mapped_column(String(64), primary_key=True)
    movie_id: Mapped[int] = mapped_column(ForeignKey("movies.id", ondelete="CASCADE"), nullable=False)
    sort: Mapped[str] = mapped_column(String(20), nullable=False)
    ids: Mapped[list] = mapped_column(JSON, nullable=False)
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, index=True)
