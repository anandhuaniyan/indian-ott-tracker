"""Add isolated Chess ratings and idempotent result audit; no seed/reset."""
from alembic import op
import sqlalchemy as sa

revision = "c11a2026chess"
down_revision = "f1a4c8d20501"
branch_labels = None
depends_on = None


def timestamps():
    return [sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
            sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False)]


def upgrade():
    op.create_table("chess_ratings",
        sa.Column("user_id", sa.Integer(), sa.ForeignKey("users.id", ondelete="CASCADE"), primary_key=True),
        sa.Column("rating", sa.Integer(), nullable=False),
        sa.Column("games", sa.Integer(), nullable=False),
        sa.Column("wins", sa.Integer(), nullable=False),
        sa.Column("losses", sa.Integer(), nullable=False),
        sa.Column("draws", sa.Integer(), nullable=False),
        *timestamps(), sa.CheckConstraint("rating >= 0", name="ck_chess_rating_nonnegative"))
    op.create_table("chess_results",
        sa.Column("match_token", sa.String(32), primary_key=True),
        sa.Column("match_id", sa.Integer(), sa.ForeignKey("multiplayer_matches.id", ondelete="CASCADE"), nullable=False, unique=True),
        sa.Column("rated", sa.Boolean(), nullable=False),
        sa.Column("summary", sa.JSON(), nullable=False), *timestamps())


def downgrade():
    op.drop_table("chess_results")
    op.drop_table("chess_ratings")
