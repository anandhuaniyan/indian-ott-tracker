"""Durable session authority; additive, no Redis import or account mutation."""
from alembic import op
import sqlalchemy as sa

revision = "c14a2026auth"
down_revision = "c13a2026dream"
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        "auth_sessions",
        sa.Column("session_hash", sa.String(64), primary_key=True),
        sa.Column("kind", sa.String(8), nullable=False),
        sa.Column("generation", sa.String(96), nullable=False),
        sa.Column("identity", sa.String(96), nullable=False),
        sa.Column("issued_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column("expires_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("revoked_at", sa.DateTime(timezone=True)),
    )
    op.create_index("ix_auth_sessions_expires_at", "auth_sessions", ["expires_at"])


def downgrade():
    raise RuntimeError("Security migration is forward-only; retain the revocation ledger on rollback")
