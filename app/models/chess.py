"""Chess-only ratings and once-only audited match results."""
from sqlalchemy import Boolean, CheckConstraint, ForeignKey, Integer, JSON, String
from sqlalchemy.orm import Mapped, mapped_column

from app.database.base import Base
from app.models.mixins import TimestampMixin


class ChessRating(TimestampMixin, Base):
    __tablename__ = "chess_ratings"
    __table_args__ = (CheckConstraint("rating >= 0", name="ck_chess_rating_nonnegative"),)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), primary_key=True)
    rating: Mapped[int] = mapped_column(Integer, nullable=False, default=1000)
    games: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    wins: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    losses: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    draws: Mapped[int] = mapped_column(Integer, nullable=False, default=0)


class ChessResult(TimestampMixin, Base):
    __tablename__ = "chess_results"
    match_token: Mapped[str] = mapped_column(String(32), primary_key=True)
    match_id: Mapped[int] = mapped_column(ForeignKey("multiplayer_matches.id", ondelete="CASCADE"), unique=True, nullable=False)
    rated: Mapped[bool] = mapped_column(Boolean, nullable=False)
    summary: Mapped[dict] = mapped_column(JSON, nullable=False)
