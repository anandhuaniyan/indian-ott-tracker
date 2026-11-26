"""Instagram publishing models."""

from datetime import date, datetime

from sqlalchemy import (
    Boolean,
    Date,
    DateTime,
    ForeignKey,
    Integer,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base
from app.models.mixins import TimestampMixin


class InstagramPost(TimestampMixin, Base):
    """A generated or published Instagram post for a movie."""

    __tablename__ = "instagram_posts"
    __table_args__ = (
        UniqueConstraint(
            "movie_id",
            "platform",
            "ott_release_date",
            name="uq_instagram_post_idempotency",
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    movie_id: Mapped[int] = mapped_column(
        ForeignKey("movies.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    platform: Mapped[str | None] = mapped_column(String(100), index=True)
    ott_release_date: Mapped[date | None] = mapped_column(Date)
    
    media_hash: Mapped[str | None] = mapped_column(String(64))
    instagram_media_id: Mapped[str | None] = mapped_column(String(100), index=True)
    instagram_container_id: Mapped[str | None] = mapped_column(String(100))
    permalink: Mapped[str | None] = mapped_column(String(500))
    
    status: Mapped[str] = mapped_column(
        String(32),
        default="PENDING",
        nullable=False,
        index=True,
    )
    
    error: Mapped[str | None] = mapped_column(Text)
    published_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))

    # Movie relationship
    movie = relationship("Movie")


class InstagramOAuthToken(TimestampMixin, Base):
    """Stored Instagram/Meta OAuth tokens (never committed to Git)."""

    __tablename__ = "instagram_oauth_tokens"

    id: Mapped[int] = mapped_column(primary_key=True)
    access_token: Mapped[str] = mapped_column(Text, nullable=False)
    instagram_account_id: Mapped[str | None] = mapped_column(String(100))
    facebook_page_id: Mapped[str | None] = mapped_column(String(100))
    expires_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
