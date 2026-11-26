"""Only a disposable SQLite database is migrated; production is never touched."""
import importlib.util
from pathlib import Path
from alembic.migration import MigrationContext
from alembic.operations import Operations
from sqlalchemy import create_engine, inspect
from app.database.base import Base
from sqlalchemy.orm import Session
from app.models.community_rating import User
from app.models.chess import ChessRating
from alembic.config import Config
from alembic.script import ScriptDirectory


def test_chess_target_excludes_unrelated_pending_reader_branch():
    root=Path(__file__).resolve().parents[1]
    graph=ScriptDirectory.from_config(Config(str(root/"alembic.ini")))
    assert [revision.revision for revision in graph.iterate_revisions("c11a2026chess","f1a4c8d20501")]==["c11a2026chess"]
    assert graph.get_heads()==["c12a2026merge"]
    # A generic head upgrade remains forbidden for the narrow Chess release.
    assert "c10a2026read" in [revision.revision for revision in graph.iterate_revisions("heads","f1a4c8d20501")]


def test_chess_upgrade_downgrade_preserves_existing_schema():
    path=Path(__file__).resolve().parents[1]/"alembic/versions/c11a2026chess_chess_ratings.py"
    spec=importlib.util.spec_from_file_location("local_chess_migration",path)
    migration=importlib.util.module_from_spec(spec);spec.loader.exec_module(migration)
    assert migration.down_revision=="f1a4c8d20501"
    engine=create_engine("sqlite://")
    try:
        Base.metadata.create_all(engine,tables=[table for name,table in Base.metadata.tables.items() if name not in {"chess_ratings","chess_results"}])
        before=set(inspect(engine).get_table_names())
        with engine.begin() as connection:
            with Operations.context(MigrationContext.configure(connection)):
                migration.upgrade()
                assert set(inspect(connection).get_table_names())==before|{"chess_ratings","chess_results"}
                # Exercise migrated DDL, not metadata.create_all: server defaults
                # must match TimestampMixin's INSERT/RETURNING contract.
                with Session(connection) as db:
                    db.add(User(id=1,email="migration@qa.invalid",password_hash="unused",display_name="Migration QA"))
                    db.flush()
                    row=ChessRating(user_id=1,rating=1000,games=0,wins=0,losses=0,draws=0)
                    db.add(row);db.flush()
                    assert row.created_at is not None and row.updated_at is not None
                migration.downgrade()
                assert set(inspect(connection).get_table_names())==before
                migration.upgrade()
                assert set(inspect(connection).get_table_names())==before|{"chess_ratings","chess_results"}
    finally:
        engine.dispose()
