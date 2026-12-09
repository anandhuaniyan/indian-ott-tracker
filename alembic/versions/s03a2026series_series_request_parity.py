"""Additive parity columns on series_requests matching movie_requests.

Chained cleanly off s02a2026series without altering existing tables destructively.
"""

from alembic import op
import sqlalchemy as sa


revision = "s03a2026series"
down_revision = "s02a2026series"
branch_labels = None
depends_on = None


_NEW_COLUMNS = [
    ("whatsapp_phone", sa.String(length=50), True, None),
    ("verified_title", sa.String(length=500), True, None),
    ("original_title", sa.String(length=500), True, None),
    ("verified_first_air_date", sa.Date(), True, None),
    ("verified_original_language", sa.String(length=20), True, None),
    ("verified_language_name", sa.String(length=100), True, None),
    ("poster_path", sa.String(length=1000), True, None),
    ("backdrop_path", sa.String(length=1000), True, None),
    ("verified_overview", sa.Text(), True, None),
    ("verified_genres", sa.JSON(), True, None),
    ("verified_status", sa.String(length=100), True, None),
    ("number_of_seasons", sa.Integer(), True, None),
    ("verified_at", sa.DateTime(timezone=True), True, None),
    ("series_existed_at_submission", sa.Boolean(), False, sa.text("false")),
    ("public_rejection_reason", sa.Text(), True, None),
    ("internal_rejection_reason", sa.Text(), True, None),
    ("confirmation_email_status", sa.String(length=20), False, "PENDING"),
    ("confirmation_email_sent_at", sa.DateTime(timezone=True), True, None),
    ("confirmation_email_last_error", sa.Text(), True, None),
    ("confirmation_email_last_attempt_at", sa.DateTime(timezone=True), True, None),
    ("confirmation_email_attempt_count", sa.Integer(), False, sa.text("0")),
    ("completion_email_status", sa.String(length=20), False, "PENDING"),
    ("completion_email_sent_at", sa.DateTime(timezone=True), True, None),
    ("completion_email_last_error", sa.Text(), True, None),
    ("completion_email_last_attempt_at", sa.DateTime(timezone=True), True, None),
    ("completion_email_attempt_count", sa.Integer(), False, sa.text("0")),
    ("rejection_email_status", sa.String(length=20), False, "PENDING"),
    ("rejection_email_sent_at", sa.DateTime(timezone=True), True, None),
    ("rejection_email_last_error", sa.Text(), True, None),
    ("rejection_email_last_attempt_at", sa.DateTime(timezone=True), True, None),
    ("rejection_email_attempt_count", sa.Integer(), False, sa.text("0")),
    ("admin_notification_email_status", sa.String(length=20), False, "PENDING"),
    ("admin_notification_email_sent_at", sa.DateTime(timezone=True), True, None),
    ("admin_notification_email_last_error", sa.Text(), True, None),
    ("admin_notification_email_last_attempt_at", sa.DateTime(timezone=True), True, None),
    ("admin_notification_email_attempt_count", sa.Integer(), False, sa.text("0")),
]


def upgrade():
    for name, col_type, nullable, server_default in _NEW_COLUMNS:
        kwargs = {"nullable": nullable}
        if server_default is not None:
            kwargs["server_default"] = server_default
        op.add_column("series_requests", sa.Column(name, col_type, **kwargs))


def downgrade():
    for name, *_rest in reversed(_NEW_COLUMNS):
        op.drop_column("series_requests", name)
