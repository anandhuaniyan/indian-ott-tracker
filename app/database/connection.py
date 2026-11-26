from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.config.settings import settings


engine = create_engine(
    settings.DATABASE_URL,
    pool_pre_ping=True
)


SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)


def get_db():

    db = SessionLocal()

    try:
        yield db

    finally:
        db.close()
if engine.dialect.name == "sqlite":
    from datetime import datetime, timezone
    from sqlalchemy import event

    @event.listens_for(engine, "connect")
    def _register_sqlite_compat(dbapi_connection, _):
        dbapi_connection.create_function("now", 0, lambda: datetime.now(timezone.utc).isoformat())
