"""Multiplayer matches, participants, and outcomes."""

from sqlalchemy import Boolean, DateTime, ForeignKey, Integer, String, Index
from sqlalchemy.orm import Mapped, mapped_column, relationship
from typing import Optional

from app.database.base import Base
from app.models.mixins import TimestampMixin

class MultiplayerMatch(TimestampMixin, Base):
    """A durable record of a completed or abandoned multiplayer match."""
    __tablename__ = "multiplayer_matches"
    
    id: Mapped[int] = mapped_column(primary_key=True)
    game_key: Mapped[str] = mapped_column(String(40), nullable=False, index=True)
    room_code: Mapped[Optional[str]] = mapped_column(String(20))
    status: Mapped[str] = mapped_column(String(20), nullable=False, default="completed", index=True)
    completed_at: Mapped[Optional[DateTime]] = mapped_column(DateTime(timezone=True))
    
    players: Mapped[list["MultiplayerMatchPlayer"]] = relationship(
        back_populates="match", cascade="all, delete-orphan"
    )

class MultiplayerMatchPlayer(TimestampMixin, Base):
    """A participant in a multiplayer match."""
    __tablename__ = "multiplayer_match_players"
    
    id: Mapped[int] = mapped_column(primary_key=True)
    match_id: Mapped[int] = mapped_column(ForeignKey("multiplayer_matches.id", ondelete="CASCADE"), nullable=False, index=True)
    user_id: Mapped[Optional[int]] = mapped_column(ForeignKey("users.id", ondelete="SET NULL"), index=True)
    player_name: Mapped[str] = mapped_column(String(100), nullable=False)
    is_bot: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    is_winner: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    score: Mapped[Optional[int]] = mapped_column(Integer)
    
    match: Mapped["MultiplayerMatch"] = relationship(back_populates="players")
