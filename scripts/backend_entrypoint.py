"""Start the API only on the expected schema. Never run migrations at startup.

Schema compatibility does not grant authentication recovery admission. The
existing middleware and independently held security requirements still apply.
"""
import json
import os
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


class StartupBlocked(RuntimeError):
    """A safe reason code, deliberately containing no database details."""


def expected_heads(root=ROOT):
    from alembic.config import Config
    from alembic.script import ScriptDirectory

    config = Config(str(root / "alembic.ini"))
    config.set_main_option("script_location", str(root / "alembic"))
    heads = tuple(sorted(ScriptDirectory.from_config(config).get_heads()))
    if len(heads) != 1:
        raise StartupBlocked("migration_graph_not_single_head")
    return heads


def installed_heads(url):
    from sqlalchemy import create_engine
    from sqlalchemy.engine import make_url
    from sqlalchemy.pool import NullPool

    if not url or make_url(url).get_backend_name() != "postgresql":
        raise StartupBlocked("postgresql_configuration_required")
    engine = create_engine(url, poolclass=NullPool, connect_args={
        "connect_timeout": 2,
        "options": "-c statement_timeout=2000 -c lock_timeout=1000",
    })
    try:
        with engine.connect() as connection:
            connection.exec_driver_sql("BEGIN READ ONLY")
            if connection.exec_driver_sql("SHOW transaction_read_only").scalar_one() != "on":
                raise StartupBlocked("readonly_preflight_required")
            if connection.exec_driver_sql("SELECT pg_is_in_recovery()").scalar_one():
                raise StartupBlocked("primary_database_required")
            heads = tuple(sorted(connection.exec_driver_sql(
                "SELECT version_num FROM public.alembic_version"
            ).scalars()))
            connection.rollback()
            return heads
    finally:
        engine.dispose()


def verify_schema(url, root=ROOT):
    expected = expected_heads(root)
    if installed_heads(url) != expected:
        raise StartupBlocked("schema_revision_mismatch")
    return expected


def main():
    try:
        verify_schema(os.environ.get("DATABASE_URL"))
    except StartupBlocked as error:
        reason = str(error)
    except Exception:
        # Driver/import exceptions can contain credentials, URLs or SQL values.
        reason = "schema_preflight_unavailable"
    else:
        os.execv(sys.executable, [
            sys.executable, "-m", "uvicorn", "app.main:app", "--host", "0.0.0.0",
            "--port", "8000", "--proxy-headers", "--forwarded-allow-ips=*",
        ])
        return 0
    print(json.dumps({"status": "startup_blocked", "reason": reason}), file=sys.stderr)
    return 78


if __name__ == "__main__":
    raise SystemExit(main())
