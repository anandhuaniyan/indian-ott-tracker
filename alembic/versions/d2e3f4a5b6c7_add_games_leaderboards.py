"""add games leaderboards

Revision ID: d2e3f4a5b6c7
Revises: c2d3e4f5a6b7
"""
from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa

revision: str = "d2e3f4a5b6c7"
down_revision: Union[str, Sequence[str], None] = "c2d3e4f5a6b7"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table("game_scores",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("user_id", sa.Integer(), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("game_key", sa.String(40), nullable=False),
        sa.Column("best_score", sa.Integer(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.CheckConstraint("best_score >= 0", name="ck_game_score_non_negative"),
        sa.UniqueConstraint("user_id", "game_key", name="uq_game_score_user_game"),
    )
    op.create_index("ix_game_scores_user_id", "game_scores", ["user_id"])
    op.create_index("ix_game_scores_game_key", "game_scores", ["game_key"])
    op.create_index("ix_game_scores_game_best", "game_scores", ["game_key", sa.text("best_score DESC")])
    op.create_table("game_sessions",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("token_hash", sa.String(64), nullable=False, unique=True),
        sa.Column("user_id", sa.Integer(), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=True),
        sa.Column("game_key", sa.String(40), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("expires_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("submitted_at", sa.DateTime(timezone=True), nullable=True),
    )
    op.create_index("ix_game_sessions_token_hash", "game_sessions", ["token_hash"], unique=True)
    op.create_index("ix_game_sessions_user_id", "game_sessions", ["user_id"])
    op.create_index("ix_game_sessions_game_key", "game_sessions", ["game_key"])
    op.create_index("ix_game_sessions_expires_at", "game_sessions", ["expires_at"])


def downgrade() -> None:
    op.drop_table("game_sessions")
    op.drop_table("game_scores")
