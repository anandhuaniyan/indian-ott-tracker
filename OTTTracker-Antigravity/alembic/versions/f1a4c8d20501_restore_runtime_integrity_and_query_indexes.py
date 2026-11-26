"""Restore runtime uniqueness and query indexes lost by e95.

Revision ID: f1a4c8d20501
Revises: 4301165dabd9
No data changes, archive restoration, or tmdb_id nullability changes.
"""
from alembic import op

revision = "f1a4c8d20501"
down_revision = "4301165dabd9"
branch_labels = None
depends_on = None

# Definitions recovered from historical migrations; current query review is
# documented in docs/final-production-repair-20261004.md.
INDEXES = (
    ("ix_alternative_titles_title_trgm", "alternative_titles", "USING gin (lower(title) gin_trgm_ops)"),
    ("ix_movie_comments_movie_status_created", "movie_comments", "(movie_id, status, created_at)"),
    ("ix_movie_credits_movie_role", "movie_credits", "(movie_id, credit_type, job)"),
    ("ix_movie_ratings_source_status_due", "movie_ratings", "(source, status, next_check_at)"),
    ("ix_movie_requests_status_created_at", "movie_requests", "(status, created_at)"),
    ("ix_movies_created_at", "movies", "(created_at)"),
    ("ix_movies_original_language_release", "movies", "(original_language, release_date)"),
    ("ix_movies_original_title_trgm", "movies", "USING gin (lower(original_title) gin_trgm_ops)"),
    ("ix_movies_popularity", "movies", "(popularity)"),
    ("ix_movies_title_trgm", "movies", "USING gin (lower(title) gin_trgm_ops)"),
    ("ix_movies_vote_average", "movies", "(vote_average)"),
    ("ix_ott_availability_provider_date", "ott_availability", "(provider, ott_release_date)"),
    ("ix_ott_availability_status_date", "ott_availability", "(status, ott_release_date)"),
    ("ix_people_name_trgm", "people", "USING gin (lower(name) gin_trgm_ops)"),
)


def upgrade():
    # Concurrent builds avoid blocking normal catalogue writes. A failed build
    # may leave an invalid index: stop for review rather than silently retrying.
    with op.get_context().autocommit_block():
        op.execute("SET lock_timeout = '5s'")
        op.execute("SET statement_timeout = '15min'")
        op.execute("CREATE UNIQUE INDEX CONCURRENTLY uq_movie_credit_tmdb_credit ON movie_credits (movie_id, tmdb_credit_id)")
        op.execute("CREATE UNIQUE INDEX CONCURRENTLY uq_movie_requests_active_email_external_id ON movie_requests (lower(email), external_movie_id) WHERE external_movie_id IS NOT NULL AND status IN ('PENDING','REVIEWING','FOUND')")
        for name, table, definition in INDEXES:
            op.execute(f"CREATE INDEX CONCURRENTLY {name} ON {table} {definition}")
    op.execute("ALTER TABLE movie_credits ADD CONSTRAINT uq_movie_credit_tmdb_credit UNIQUE USING INDEX uq_movie_credit_tmdb_credit")
    op.execute("RESET lock_timeout")
    op.execute("RESET statement_timeout")


def downgrade():
    # Reverses only this revision; it never reaches historical NOT NULL DDL.
    op.drop_constraint("uq_movie_credit_tmdb_credit", "movie_credits", type_="unique")
    with op.get_context().autocommit_block():
        op.execute("DROP INDEX CONCURRENTLY uq_movie_requests_active_email_external_id")
        for name, _, _ in reversed(INDEXES):
            op.execute(f"DROP INDEX CONCURRENTLY {name}")
