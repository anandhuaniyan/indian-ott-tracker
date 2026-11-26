"""Series social publishing model."""

from datetime import datetime

from sqlalchemy import (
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


class SeriesSocialPost(TimestampMixin, Base):
    """A generated, previewed, or published social post (Pinterest/Instagram) for a TV series."""

    __tablename__ = "series_social_posts"
    __table_args__ = (
        UniqueConstraint(
            "tv_show_id",
            "platform",
            name="uq_series_social_post_idempotency",
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    tv_show_id: Mapped[int] = mapped_column(
        ForeignKey("tv_shows.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    platform: Mapped[str] = mapped_column(String(50), nullable=False, index=True)  # "pinterest" | "instagram"
    post_type: Mapped[str] = mapped_column(String(50), default="SERIES_RELEASE", nullable=False)
    status: Mapped[str] = mapped_column(
        String(32), default="PENDING", nullable=False, index=True
    )  # "PENDING", "PREVIEW", "READY_FOR_REVIEW", "PUBLISHED", "FAILED"
    title: Mapped[str | None] = mapped_column(String(500))
    caption: Mapped[str | None] = mapped_column(Text)
    destination_url: Mapped[str | None] = mapped_column(String(500))
    image_url: Mapped[str | None] = mapped_column(String(500))
    ott_provider: Mapped[str | None] = mapped_column(String(100), index=True)
    external_post_id: Mapped[str | None] = mapped_column(String(100), index=True)
    external_post_url: Mapped[str | None] = mapped_column(String(500))
    published_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    error: Mapped[str | None] = mapped_column(Text)

    tv_show = relationship("TVShow")
