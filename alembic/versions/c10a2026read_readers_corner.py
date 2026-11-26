"""Add versioned Reader's Corner content and private state (no data seed)."""
from alembic import op
import sqlalchemy as sa

revision = "c10a2026read"
down_revision = "f1a4c8d20501"
branch_labels = None
depends_on = None

def upgrade():
    op.create_table('reader_novels',
        sa.Column('id', sa.Integer(), nullable=False, primary_key=True),
        sa.Column('slug', sa.String(length=120), nullable=False, primary_key=False, unique=True),
        sa.Column('title', sa.String(length=200), nullable=False, primary_key=False),
        sa.Column('author', sa.String(length=120), nullable=False, primary_key=False),
        sa.Column('description', sa.Text(), nullable=False, primary_key=False),
        sa.Column('genres', sa.JSON(), nullable=False, primary_key=False),
        sa.Column('status', sa.String(length=20), nullable=False, primary_key=False),
        sa.Column('completed', sa.Boolean(), nullable=False, primary_key=False),
        sa.Column('featured', sa.Boolean(), nullable=False, primary_key=False),
        sa.Column('cover_asset_id', sa.Integer(), nullable=True, primary_key=False),
        sa.Column('published_metadata', sa.JSON(), nullable=True, primary_key=False),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False, primary_key=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False, primary_key=False),
    )
    op.create_index('ix_reader_novels_slug', 'reader_novels', ['slug'], unique=True)
    op.create_index('ix_reader_novels_status', 'reader_novels', ['status'], unique=False)
    op.create_table('reader_chapters',
        sa.Column('id', sa.Integer(), nullable=False, primary_key=True),
        sa.Column('novel_id', sa.Integer(), sa.ForeignKey('reader_novels.id', ondelete='CASCADE'), nullable=False, primary_key=False),
        sa.Column('position', sa.Integer(), nullable=False, primary_key=False),
        sa.Column('draft_version', sa.Integer(), nullable=False, primary_key=False),
        sa.Column('published_version', sa.Integer(), nullable=True, primary_key=False),
        sa.UniqueConstraint('novel_id', 'position', name='uq_reader_chapter_position'),
    )
    op.create_index('ix_reader_chapters_novel_id', 'reader_chapters', ['novel_id'], unique=False)
    op.create_table('reader_media_assets',
        sa.Column('id', sa.Integer(), nullable=False, primary_key=True),
        sa.Column('novel_id', sa.Integer(), sa.ForeignKey('reader_novels.id', ondelete='CASCADE'), nullable=False, primary_key=False),
        sa.Column('filename', sa.String(length=200), nullable=False, primary_key=False),
        sa.Column('storage_name', sa.String(length=64), nullable=False, primary_key=False, unique=True),
        sa.Column('media_type', sa.String(length=40), nullable=False, primary_key=False),
        sa.Column('size', sa.Integer(), nullable=False, primary_key=False),
        sa.Column('duration', sa.Float(), nullable=True, primary_key=False),
        sa.Column('usage', sa.String(length=120), nullable=False, primary_key=False),
        sa.Column('license', sa.String(length=500), nullable=False, primary_key=False),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False, primary_key=False),
    )
    op.create_index('ix_reader_media_assets_novel_id', 'reader_media_assets', ['novel_id'], unique=False)
    op.create_table('reader_preferences',
        sa.Column('user_id', sa.Integer(), sa.ForeignKey('users.id', ondelete='CASCADE'), nullable=False, primary_key=True),
        sa.Column('settings', sa.JSON(), nullable=False, primary_key=False),
    )
    op.create_table('reader_bookmarks',
        sa.Column('id', sa.Integer(), nullable=False, primary_key=True),
        sa.Column('user_id', sa.Integer(), sa.ForeignKey('users.id', ondelete='CASCADE'), nullable=False, primary_key=False),
        sa.Column('novel_id', sa.Integer(), sa.ForeignKey('reader_novels.id', ondelete='CASCADE'), nullable=False, primary_key=False),
        sa.Column('chapter_id', sa.Integer(), sa.ForeignKey('reader_chapters.id', ondelete='CASCADE'), nullable=False, primary_key=False),
        sa.Column('passage_id', sa.String(length=64), nullable=False, primary_key=False),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False, primary_key=False),
        sa.UniqueConstraint('user_id', 'chapter_id', 'passage_id', name='uq_reader_bookmark'),
    )
    op.create_index('ix_reader_bookmarks_novel_id', 'reader_bookmarks', ['novel_id'], unique=False)
    op.create_index('ix_reader_bookmarks_user_id', 'reader_bookmarks', ['user_id'], unique=False)
    op.create_table('reader_chapter_revisions',
        sa.Column('id', sa.Integer(), nullable=False, primary_key=True),
        sa.Column('chapter_id', sa.Integer(), sa.ForeignKey('reader_chapters.id', ondelete='CASCADE'), nullable=False, primary_key=False),
        sa.Column('version', sa.Integer(), nullable=False, primary_key=False),
        sa.Column('title', sa.String(length=200), nullable=False, primary_key=False),
        sa.Column('atmosphere', sa.JSON(), nullable=False, primary_key=False),
        sa.Column('content_hash', sa.String(length=64), nullable=False, primary_key=False),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False, primary_key=False),
        sa.UniqueConstraint('chapter_id', 'version', name='uq_reader_revision'),
    )
    op.create_index('ix_reader_chapter_revisions_chapter_id', 'reader_chapter_revisions', ['chapter_id'], unique=False)
    op.create_table('reader_progress',
        sa.Column('id', sa.Integer(), nullable=False, primary_key=True),
        sa.Column('user_id', sa.Integer(), sa.ForeignKey('users.id', ondelete='CASCADE'), nullable=False, primary_key=False),
        sa.Column('novel_id', sa.Integer(), sa.ForeignKey('reader_novels.id', ondelete='CASCADE'), nullable=False, primary_key=False),
        sa.Column('chapter_id', sa.Integer(), sa.ForeignKey('reader_chapters.id', ondelete='CASCADE'), nullable=False, primary_key=False),
        sa.Column('passage_id', sa.String(length=64), nullable=False, primary_key=False),
        sa.Column('percent', sa.Float(), nullable=False, primary_key=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False, primary_key=False),
        sa.UniqueConstraint('user_id', 'novel_id', name='uq_reader_progress_user_novel'),
    )
    op.create_index('ix_reader_progress_novel_id', 'reader_progress', ['novel_id'], unique=False)
    op.create_index('ix_reader_progress_user_id', 'reader_progress', ['user_id'], unique=False)
    op.create_table('reader_cinematic_events',
        sa.Column('id', sa.Integer(), nullable=False, primary_key=True),
        sa.Column('revision_id', sa.Integer(), sa.ForeignKey('reader_chapter_revisions.id', ondelete='CASCADE'), nullable=False, primary_key=False),
        sa.Column('passage_id', sa.String(length=64), nullable=False, primary_key=False),
        sa.Column('event_type', sa.String(length=40), nullable=False, primary_key=False),
        sa.Column('config', sa.JSON(), nullable=False, primary_key=False),
    )
    op.create_index('ix_reader_cinematic_events_passage_id', 'reader_cinematic_events', ['passage_id'], unique=False)
    op.create_index('ix_reader_cinematic_events_revision_id', 'reader_cinematic_events', ['revision_id'], unique=False)
    op.create_table('reader_passages',
        sa.Column('id', sa.Integer(), nullable=False, primary_key=True),
        sa.Column('revision_id', sa.Integer(), sa.ForeignKey('reader_chapter_revisions.id', ondelete='CASCADE'), nullable=False, primary_key=False),
        sa.Column('stable_id', sa.String(length=64), nullable=False, primary_key=False),
        sa.Column('position', sa.Integer(), nullable=False, primary_key=False),
        sa.Column('content', sa.Text(), nullable=False, primary_key=False),
        sa.UniqueConstraint('revision_id', 'position', name='uq_reader_passage_order'),
        sa.UniqueConstraint('revision_id', 'stable_id', name='uq_reader_passage_id'),
    )
    op.create_index('ix_reader_passages_revision_id', 'reader_passages', ['revision_id'], unique=False)
    op.create_index('ix_reader_passages_stable_id', 'reader_passages', ['stable_id'], unique=False)

def downgrade():
    op.drop_table('reader_passages')
    op.drop_table('reader_cinematic_events')
    op.drop_table('reader_progress')
    op.drop_table('reader_chapter_revisions')
    op.drop_table('reader_bookmarks')
    op.drop_table('reader_preferences')
    op.drop_table('reader_media_assets')
    op.drop_table('reader_chapters')
    op.drop_table('reader_novels')
