"""Generate a frozen additive migration from only reader tables; never connect to a DB."""
from pathlib import Path
import sqlalchemy as sa
from app.models.reader import ReaderNovel
from app.database.base import Base

lines = ['"""Add versioned Reader\'s Corner content and private state (no data seed)."""', 'from alembic import op', 'import sqlalchemy as sa', '', 'revision = "c10a2026read"', 'down_revision = "f1a4c8d20501"', 'branch_labels = None', 'depends_on = None', '', 'def upgrade():']
tables = [t for t in Base.metadata.sorted_tables if t.name.startswith('reader_')]
for table in tables:
    lines.append(f'    op.create_table({table.name!r},')
    for col in table.columns:
        args = [repr(col.name), 'sa.' + repr(col.type)]
        args += [f'sa.ForeignKey({fk.target_fullname!r}, ondelete={fk.ondelete!r})' for fk in col.foreign_keys]
        args += [f'nullable={col.nullable}', f'primary_key={col.primary_key}']
        if col.unique: args.append('unique=True')
        lines.append('        sa.Column(' + ', '.join(args) + '),')
    for constraint in table.constraints:
        if isinstance(constraint, sa.UniqueConstraint) and len(constraint.columns) > 1:
            lines.append('        sa.UniqueConstraint(' + ', '.join(repr(c.name) for c in constraint.columns) + f', name={constraint.name!r}),')
    lines.append('    )')
    for index in sorted(table.indexes, key=lambda x:x.name):
        lines.append(f'    op.create_index({index.name!r}, {table.name!r}, {[c.name for c in index.columns]!r}, unique={index.unique})')
lines += ['', 'def downgrade():']
for table in reversed(tables): lines.append(f'    op.drop_table({table.name!r})')
Path('alembic/versions/c10a2026read_readers_corner.py').write_text('\n'.join(lines) + '\n', encoding='utf-8')
print(f'Generated additive migration for {len(tables)} reader tables; no database connection')
