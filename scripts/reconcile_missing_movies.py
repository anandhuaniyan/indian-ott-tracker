"""Run a bounded read-only sample unless --import is explicitly supplied."""

import argparse
import json
from sqlalchemy import text
from app.database.connection import SessionLocal
from app.services.movie_reconciliation import MovieReconciliationService
from app.config.settings import settings


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--import", dest="write", action="store_true")
    args = parser.parse_args()
    if args.write and not settings.MOVIE_RECONCILIATION_ENABLED:
        parser.error(
            "Enable MOVIE_RECONCILIATION_ENABLED only after deployment approval"
        )
    with SessionLocal() as db:
        if not args.write and db.get_bind().dialect.name == "postgresql":
            db.execute(text("SET TRANSACTION READ ONLY"))
        print(
            json.dumps(
                MovieReconciliationService(db).run(dry_run=not args.write),
                default=str,
                indent=2,
            )
        )


if __name__ == "__main__":
    main()
