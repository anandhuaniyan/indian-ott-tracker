"""Fail-closed revision check; never performs a migration or schema write."""
import os
from sqlalchemy import create_engine, text
from app.config.settings import settings

engine = create_engine(settings.DATABASE_URL, pool_pre_ping=True)
try:
    with engine.connect() as connection:
        connection.execute(text("SET TRANSACTION READ ONLY"))
        revisions = connection.execute(text("SELECT version_num FROM alembic_version")).scalars().all()
        if revisions != ["c12a2026merge"]:
            raise RuntimeError("Release requires existing c12a2026merge schema; no automatic migrations")
finally:
    engine.dispose()
os.execvp("uvicorn", ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000", "--proxy-headers", "--forwarded-allow-ips=*"])
