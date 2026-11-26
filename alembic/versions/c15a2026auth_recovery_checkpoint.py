"""Additive recovery checkpoint; no trusted baseline is created by migration."""
from alembic import op
import sqlalchemy as sa

revision = "c15a2026auth"
down_revision = "c14a2026auth"
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        "auth_recovery_checkpoint",
        sa.Column("id", sa.SmallInteger(), primary_key=True),
        sa.Column("version", sa.BigInteger(), nullable=False),
        sa.Column("nonce", sa.Text(), nullable=False),
        sa.Column("state_digest", sa.CHAR(64), nullable=False),
        sa.CheckConstraint("id = 1", name="ck_auth_recovery_singleton"),
        sa.CheckConstraint("version >= 1", name="ck_auth_recovery_version"),
        sa.CheckConstraint("length(nonce) >= 16", name="ck_auth_recovery_nonce"),
        sa.CheckConstraint("state_digest ~ '^[0-9a-f]{64}$'", name="ck_auth_recovery_digest"),
    )


def downgrade():
    raise RuntimeError("Security checkpoint must remain on image rollback; destructive downgrade prohibited")
