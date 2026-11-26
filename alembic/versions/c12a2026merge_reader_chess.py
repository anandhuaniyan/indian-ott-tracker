"""Merge independent local Reader and Chess branches; no schema or data changes.

Chess-only releases target c11a2026chess explicitly, not this merge/head.
"""
revision = "c12a2026merge"
down_revision = ("c10a2026read", "c11a2026chess")
branch_labels = None
depends_on = None


def upgrade():
    pass


def downgrade():
    pass
