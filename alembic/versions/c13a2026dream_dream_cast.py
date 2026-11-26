"""Add Dream Cast without changing canonical movies, people or accounts."""
from alembic import op
import sqlalchemy as sa

revision = "c13a2026dream"
down_revision = "c12a2026merge"
branch_labels = None
depends_on = None


def timestamps():
    return [sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False), sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False)]


def upgrade():
    op.create_table("dream_cast_profiles", sa.Column("user_id", sa.Integer(), sa.ForeignKey("users.id", ondelete="CASCADE"), primary_key=True), sa.Column("nickname", sa.String(40), nullable=False), sa.Column("suspended", sa.Boolean(), server_default=sa.false(), nullable=False), *timestamps())
    op.create_table("dream_cast_suggestions",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("movie_id", sa.Integer(), sa.ForeignKey("movies.id", ondelete="CASCADE"), nullable=False),
        sa.Column("user_id", sa.Integer(), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("role", sa.String(150), nullable=False),
        sa.Column("original_person_id", sa.Integer(), sa.ForeignKey("people.id", ondelete="SET NULL")),
        sa.Column("replacement_person_id", sa.Integer(), sa.ForeignKey("people.id", ondelete="SET NULL")),
        sa.Column("original_name", sa.String(255), nullable=False), sa.Column("replacement_name", sa.String(255), nullable=False),
        sa.Column("explanation", sa.String(500), nullable=False), sa.Column("proposal_key", sa.String(64), nullable=False),
        sa.Column("hidden", sa.Boolean(), server_default=sa.false(), nullable=False), *timestamps(),
        sa.UniqueConstraint("user_id", "movie_id", "proposal_key", name="uq_dream_cast_owner_proposal"))
    op.create_index("ix_dream_cast_movie_visible_created", "dream_cast_suggestions", ["movie_id", "hidden", "created_at", "id"])
    op.create_index("ix_dream_cast_suggestions_user_id", "dream_cast_suggestions", ["user_id"])
    op.create_index("ix_dream_cast_suggestions_proposal_key", "dream_cast_suggestions", ["proposal_key"])
    op.create_table("dream_cast_reactions",
        sa.Column("suggestion_id", sa.Integer(), sa.ForeignKey("dream_cast_suggestions.id", ondelete="CASCADE"), primary_key=True),
        sa.Column("user_id", sa.Integer(), sa.ForeignKey("users.id", ondelete="CASCADE"), primary_key=True), sa.Column("value", sa.Integer(), nullable=False), *timestamps(),
        sa.CheckConstraint("value IN (-1, 1)", name="ck_dream_cast_reaction"))
    op.create_index("ix_dream_cast_reactions_user_id", "dream_cast_reactions", ["user_id"])
    op.create_table("dream_cast_reports", sa.Column("id", sa.Integer(), primary_key=True), sa.Column("suggestion_id", sa.Integer(), sa.ForeignKey("dream_cast_suggestions.id", ondelete="CASCADE"), nullable=False), sa.Column("user_id", sa.Integer(), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False), sa.Column("reason", sa.String(500), nullable=False), sa.Column("resolved", sa.Boolean(), server_default=sa.false(), nullable=False), *timestamps(), sa.UniqueConstraint("suggestion_id", "user_id", name="uq_dream_cast_report"))
    op.create_index("ix_dream_cast_reports_suggestion_id", "dream_cast_reports", ["suggestion_id"])
    op.create_index("ix_dream_cast_reports_resolved", "dream_cast_reports", ["resolved"])
    op.create_table("dream_cast_snapshots", sa.Column("token", sa.String(64), primary_key=True), sa.Column("movie_id", sa.Integer(), sa.ForeignKey("movies.id", ondelete="CASCADE"), nullable=False), sa.Column("sort", sa.String(20), nullable=False), sa.Column("ids", sa.JSON(), nullable=False), sa.Column("expires_at", sa.DateTime(timezone=True), nullable=False))
    op.create_index("ix_dream_cast_snapshots_expires_at", "dream_cast_snapshots", ["expires_at"])


def downgrade():
    # Explicit opt-in rollback: these drops discard only Dream Cast data.
    for table in ("dream_cast_snapshots", "dream_cast_reports", "dream_cast_reactions", "dream_cast_suggestions", "dream_cast_profiles"):
        op.drop_table(table)
