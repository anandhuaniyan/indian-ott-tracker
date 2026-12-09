"""Additive series_requests table for Request a Series feature.

Chained cleanly off s01a2026series without altering existing tables.
"""

from alembic import op
import sqlalchemy as sa


revision = "s02a2026series"
down_revision = "s01a2026series"
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        "series_requests",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("request_id", sa.String(length=32), nullable=False),
        sa.Column("title", sa.String(length=500), nullable=False),
        sa.Column("normalized_title", sa.String(length=500), nullable=False),
        sa.Column("original_language", sa.String(length=20), nullable=False),
        sa.Column("is_anime", sa.Boolean(), server_default=sa.text("false"), nullable=False),
        sa.Column("season_number", sa.Integer(), nullable=True),
        sa.Column("platform", sa.String(length=100), nullable=True),
        sa.Column("external_url", sa.String(length=1000), nullable=True),
        sa.Column("tmdb_id", sa.Integer(), nullable=True),
        sa.Column("imdb_id", sa.String(length=32), nullable=True),
        sa.Column("notes", sa.Text(), nullable=True),
        sa.Column("requester_email", sa.String(length=320), nullable=True),
        sa.Column("user_id", sa.Integer(), nullable=True),
        sa.Column("request_count", sa.Integer(), server_default=sa.text("1"), nullable=False),
        sa.Column("status", sa.String(length=20), server_default="pending", nullable=False),
        sa.Column("admin_notes", sa.Text(), nullable=True),
        sa.Column("resolved_series_id", sa.Integer(), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.ForeignKeyConstraint(["resolved_series_id"], ["tv_shows.id"], ondelete="SET NULL"),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="SET NULL"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("request_id"),
    )
    op.create_index("ix_series_requests_request_id", "series_requests", ["request_id"], unique=True)
    op.create_index("ix_series_requests_title", "series_requests", ["title"], unique=False)
    op.create_index("ix_series_requests_normalized_title", "series_requests", ["normalized_title"], unique=False)
    op.create_index("ix_series_requests_original_language", "series_requests", ["original_language"], unique=False)
    op.create_index("ix_series_requests_tmdb_id", "series_requests", ["tmdb_id"], unique=False)
    op.create_index("ix_series_requests_imdb_id", "series_requests", ["imdb_id"], unique=False)
    op.create_index("ix_series_requests_requester_email", "series_requests", ["requester_email"], unique=False)
    op.create_index("ix_series_requests_user_id", "series_requests", ["user_id"], unique=False)
    op.create_index("ix_series_requests_status", "series_requests", ["status"], unique=False)
    op.create_index("ix_series_requests_resolved_series_id", "series_requests", ["resolved_series_id"], unique=False)
    op.create_index(
        "ix_series_requests_norm_title_season",
        "series_requests",
        ["normalized_title", "season_number"],
        unique=False,
    )
    op.create_index(
        "ix_series_requests_status_created_at",
        "series_requests",
        ["status", "created_at"],
        unique=False,
    )


def downgrade():
    op.drop_index("ix_series_requests_status_created_at", table_name="series_requests")
    op.drop_index("ix_series_requests_norm_title_season", table_name="series_requests")
    op.drop_index("ix_series_requests_resolved_series_id", table_name="series_requests")
    op.drop_index("ix_series_requests_status", table_name="series_requests")
    op.drop_index("ix_series_requests_user_id", table_name="series_requests")
    op.drop_index("ix_series_requests_requester_email", table_name="series_requests")
    op.drop_index("ix_series_requests_imdb_id", table_name="series_requests")
    op.drop_index("ix_series_requests_tmdb_id", table_name="series_requests")
    op.drop_index("ix_series_requests_original_language", table_name="series_requests")
    op.drop_index("ix_series_requests_normalized_title", table_name="series_requests")
    op.drop_index("ix_series_requests_title", table_name="series_requests")
    op.drop_index("ix_series_requests_request_id", table_name="series_requests")
    op.drop_table("series_requests")
