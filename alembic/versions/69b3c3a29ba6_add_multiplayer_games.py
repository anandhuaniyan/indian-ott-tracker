"""add_multiplayer_games

Revision ID: 69b3c3a29ba6
Revises: d2e3f4a5b6c7
Create Date: 2026-10-03 18:43:31.566108

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision: str = '69b3c3a29ba6'
down_revision: Union[str, Sequence[str], None] = 'd2e3f4a5b6c7'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table('multiplayer_matches',
    sa.Column('id', sa.Integer(), nullable=False),
    sa.Column('game_key', sa.String(length=40), nullable=False),
    sa.Column('room_code', sa.String(length=20), nullable=True),
    sa.Column('status', sa.String(length=20), nullable=False),
    sa.Column('completed_at', sa.DateTime(timezone=True), nullable=True),
    sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
    sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
    sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_multiplayer_matches_game_key'), 'multiplayer_matches', ['game_key'], unique=False)
    op.create_index(op.f('ix_multiplayer_matches_status'), 'multiplayer_matches', ['status'], unique=False)
    
    op.create_table('multiplayer_match_players',
    sa.Column('id', sa.Integer(), nullable=False),
    sa.Column('match_id', sa.Integer(), nullable=False),
    sa.Column('user_id', sa.Integer(), nullable=True),
    sa.Column('player_name', sa.String(length=100), nullable=False),
    sa.Column('is_bot', sa.Boolean(), nullable=False),
    sa.Column('is_winner', sa.Boolean(), nullable=False),
    sa.Column('score', sa.Integer(), nullable=True),
    sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
    sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
    sa.ForeignKeyConstraint(['match_id'], ['multiplayer_matches.id'], ondelete='CASCADE'),
    sa.ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='SET NULL'),
    sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_multiplayer_match_players_match_id'), 'multiplayer_match_players', ['match_id'], unique=False)
    op.create_index(op.f('ix_multiplayer_match_players_user_id'), 'multiplayer_match_players', ['user_id'], unique=False)


def downgrade() -> None:
    op.drop_index(op.f('ix_multiplayer_match_players_user_id'), table_name='multiplayer_match_players')
    op.drop_index(op.f('ix_multiplayer_match_players_match_id'), table_name='multiplayer_match_players')
    op.drop_table('multiplayer_match_players')
    
    op.drop_index(op.f('ix_multiplayer_matches_status'), table_name='multiplayer_matches')
    op.drop_index(op.f('ix_multiplayer_matches_game_key'), table_name='multiplayer_matches')
    op.drop_table('multiplayer_matches')
