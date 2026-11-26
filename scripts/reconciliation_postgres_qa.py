"""Disposable PostgreSQL QA only; refuses any database except reconciliation_tests."""

import argparse
import json
import uuid
from datetime import datetime, timezone, date
from sqlalchemy import create_engine, text, event
from sqlalchemy.orm import sessionmaker
from sqlalchemy.exc import IntegrityError
from app.database.base import Base
from app.models.movie import Movie
from app.models.movie_metadata import ExternalId
from app.models.discovery import MovieDiscoveryRun, MovieDiscoveryCandidate
from app.services.movie_reconciliation import reconciliation_lock
from app.services.movie_discovery import MovieDiscoveryService


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--port", type=int, required=True)
    args = p.parse_args()
    engine = create_engine(
        f"postgresql+psycopg://postgres:reconciliation-test-only@127.0.0.1:{args.port}/reconciliation_tests"
    )
    assert engine.url.database == "reconciliation_tests"
    schema = "reconciliation_qa_" + uuid.uuid4().hex[:12]
    with engine.begin() as connection:
        connection.execute(text("CREATE SCHEMA " + schema))
    url = engine.url
    engine.dispose()
    engine = create_engine(url, connect_args={"options": "-csearch_path=" + schema})
    Base.metadata.create_all(engine)
    Session = sessionmaker(bind=engine)
    results = {}
    with Session() as a, Session() as b:
        with reconciliation_lock(a) as first:
            assert first
            a.commit()
            with reconciliation_lock(b) as second:
                assert not second
        with reconciliation_lock(b) as after:
            assert after
        results["lock_excludes_second_connection_across_commits"] = True
        m = Movie(tmdb_id=461166, title="Old identity", original_language="ml")
        a.add(m)
        a.flush()
        a.add(ExternalId(movie_id=m.id, provider="imdb", external_id="tt43588013"))
        a.commit()
        duplicate = Movie(tmdb_id=1541720, title="New identity", original_language="ml")
        b.add(duplicate)
        b.flush()
        b.add(
            ExternalId(movie_id=duplicate.id, provider="imdb", external_id="tt43588013")
        )
        try:
            b.flush()
        except IntegrityError:
            b.rollback()
        else:
            raise AssertionError("IMDb uniqueness was not enforced")
        assert b.query(Movie).filter_by(tmdb_id=1541720).count() == 0
        results["imdb_reservation_rolls_back_losing_movie"] = True
        b.add(Movie(tmdb_id=461166, title="Repeated identity", original_language="ml"))
        try:
            b.flush()
        except IntegrityError:
            b.rollback()
        else:
            raise AssertionError("TMDB uniqueness was not enforced")
        results["tmdb_uniqueness"] = True
        # Exercise the actual existing pipeline reservation when its preflight
        # IMDb lookup was stale (simulated by injecting the competitor on flush).
        now = datetime.now(timezone.utc)
        run = MovieDiscoveryRun(
            run_type="MANUAL",
            slot="AD_HOC",
            status="RUNNING",
            started_at=now,
            window_start=date.today(),
            window_end=date.today(),
            languages=["ml"],
        )
        b.add(run)
        b.commit()
        payload = {
            "id": 1541721,
            "title": "Standalone undated movie",
            "original_language": "ml",
            "status": "In Production",
            "external_ids": {"imdb_id": "tt01541721"},
            "credits": {"cast": [], "crew": []},
        }
        result = MovieDiscoveryService(
            b, enqueue_imports=False, cache_artwork=False
        )._process_tmdb_candidate(
            run.id, "ml", payload, verified_payload=payload, catalogue_only=True
        )
        assert result == "IMPORTED"
        assert b.query(Movie).filter_by(tmdb_id=1541721).one().release_date is None
        assert (
            b.query(ExternalId).filter_by(external_id="tt01541721").one().movie_id
            == b.query(Movie).filter_by(tmdb_id=1541721).one().id
        )
        results["actual_pipeline_undated_import_on_postgres"] = True
        competitor_id = []
        raced = [False]

        def competitor_wins(session, *_args):
            if raced[0] or not any(
                isinstance(x, ExternalId) and x.external_id == "tt01541722"
                for x in session.new
            ):
                return
            raced[0] = True
            with Session() as rival:
                rival_movie = Movie(
                    tmdb_id=1541723, title="Concurrent winner", original_language="ml"
                )
                rival.add(rival_movie)
                rival.flush()
                rival.add(
                    ExternalId(
                        movie_id=rival_movie.id,
                        provider="imdb",
                        external_id="tt01541722",
                    )
                )
                rival.commit()
                competitor_id.append(rival_movie.id)

        event.listen(b, "before_flush", competitor_wins)
        competing_payload = {
            **payload,
            "id": 1541722,
            "title": "Concurrent loser",
            "external_ids": {"imdb_id": "tt01541722"},
        }
        result = MovieDiscoveryService(
            b, enqueue_imports=False, cache_artwork=False
        )._process_tmdb_candidate(
            run.id,
            "ml",
            competing_payload,
            verified_payload=competing_payload,
            catalogue_only=True,
        )
        assert result == "FAILED"
        assert b.query(Movie).filter_by(tmdb_id=1541722).count() == 0
        assert b.query(Movie).filter_by(tmdb_id=1541723).one().id == competitor_id[0]
        results["actual_pipeline_concurrent_imdb_race_preserves_winner"] = True
    print(json.dumps(results))
    engine.dispose()


if __name__ == "__main__":
    main()
