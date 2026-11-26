"""Add Instagram publishing models

Revision ID: d06ccd035314
Revises: 69b3c3a29ba6
Create Date: 2026-10-04 13:00:00.000000

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = 'd06ccd035314'
down_revision = '69b3c3a29ba6'
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table('instagram_oauth_tokens',
    sa.Column('id', sa.Integer(), nullable=False),
    sa.Column('access_token', sa.Text(), nullable=False),
    sa.Column('instagram_account_id', sa.String(length=100), nullable=True),
    sa.Column('facebook_page_id', sa.String(length=100), nullable=True),
    sa.Column('expires_at', sa.DateTime(timezone=True), nullable=True),
    sa.Column('is_active', sa.Boolean(), nullable=False),
    sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
    sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
    sa.PrimaryKeyConstraint('id')
    )
    
    op.create_table('instagram_posts',
    sa.Column('id', sa.Integer(), nullable=False),
    sa.Column('movie_id', sa.Integer(), nullable=False),
    sa.Column('platform', sa.String(length=100), nullable=True),
    sa.Column('ott_release_date', sa.Date(), nullable=True),
    sa.Column('media_hash', sa.String(length=64), nullable=True),
    sa.Column('instagram_media_id', sa.String(length=100), nullable=True),
    sa.Column('instagram_container_id', sa.String(length=100), nullable=True),
    sa.Column('permalink', sa.String(length=500), nullable=True),
    sa.Column('status', sa.String(length=32), nullable=False),
    sa.Column('error', sa.Text(), nullable=True),
    sa.Column('published_at', sa.DateTime(timezone=True), nullable=True),
    sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
    sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
    sa.ForeignKeyConstraint(['movie_id'], ['movies.id'], ondelete='CASCADE'),
    sa.PrimaryKeyConstraint('id'),
    sa.UniqueConstraint('movie_id', 'platform', 'ott_release_date', name='uq_instagram_post_idempotency')
    )
    
    op.create_index(op.f('ix_instagram_posts_movie_id'), 'instagram_posts', ['movie_id'], unique=False)
    op.create_index(op.f('ix_instagram_posts_platform'), 'instagram_posts', ['platform'], unique=False)
    op.create_index(op.f('ix_instagram_posts_status'), 'instagram_posts', ['status'], unique=False)
    op.create_index(op.f('ix_instagram_posts_instagram_media_id'), 'instagram_posts', ['instagram_media_id'], unique=False)


def downgrade() -> None:
    op.drop_index(op.f('ix_instagram_posts_instagram_media_id'), table_name='instagram_posts')
    op.drop_index(op.f('ix_instagram_posts_status'), table_name='instagram_posts')
    op.drop_index(op.f('ix_instagram_posts_platform'), table_name='instagram_posts')
    op.drop_index(op.f('ix_instagram_posts_movie_id'), table_name='instagram_posts')
    op.drop_table('instagram_posts')
    op.drop_table('instagram_oauth_tokens')
