from sqlalchemy import func, select
from sqlalchemy.orm import sessionmaker
from app.core.games.chess_game import ChessGame
from app.models.chess import ChessRating, ChessResult
from app.models.community_rating import User
from app.models.multiplayer import MultiplayerMatch
from app.services.chess_results import finalize_chess


def finished(database, *, draw=False, bot=False):
    for uid in (1,2):
        database.add(User(id=uid,email=f"chess-{uid}@test.invalid",password_hash="unused",display_name=f"Player {uid}"))
    database.commit()
    game=ChessGame("ABC234","1")
    game.add_player("1","One");game.add_player("2","Two",is_bot=bot)
    game.start_game()
    if draw:
        game.process_action("1","OFFER_DRAW",{})
        game.process_action("2","ACCEPT_DRAW",{})
    else:
        game.process_action("2","RESIGN",{})
    return game,sessionmaker(bind=database.get_bind())


def test_rating_atomic_once_only_and_audited(database):
    game,factory=finished(database)
    first=finalize_chess(game,factory)
    second=finalize_chess(game,factory)
    assert first==second
    database.expire_all()
    assert database.get(ChessRating,1).rating==1010
    assert database.get(ChessRating,2).rating==995
    assert database.get(ChessRating,1).wins==1
    assert database.get(ChessRating,2).losses==1
    assert database.scalar(select(func.count()).select_from(ChessResult))==1
    assert database.scalar(select(func.count()).select_from(MultiplayerMatch))==1
    assert first["ratings"][0]["before"]==1000


def test_draw_rating_is_unchanged_but_stats_recorded(database):
    game,factory=finished(database,draw=True)
    result=finalize_chess(game,factory)
    assert all(row["delta"]==0 for row in result["ratings"])
    assert database.get(ChessRating,1).rating==1000
    assert database.get(ChessRating,1).draws==1


def test_computer_match_never_creates_ratings(database):
    game,factory=finished(database,bot=True)
    assert not finalize_chess(game,factory)["rated"]
    assert database.scalar(select(func.count()).select_from(ChessRating))==0
    assert database.scalar(select(func.count()).select_from(ChessResult))==1


def test_rating_clamped_at_zero_and_effective_delta_audited(database):
    game,factory=finished(database)
    database.add(ChessRating(user_id=2,rating=2,games=0,wins=0,losses=0,draws=0));database.commit()
    result=finalize_chess(game,factory)
    row=next(row for row in result["ratings"] if row["user_id"]==2)
    assert row=={"user_id":2,"before":2,"delta":-2,"after":0,"requested_delta":-5}


def test_failed_transaction_leaves_no_partial_match_or_rating(database):
    game,factory=finished(database)
    game.players[1]["id"]="not-an-integer"
    try:finalize_chess(game,factory)
    except ValueError:pass
    else:raise AssertionError("invalid identity must not finalize")
    assert database.scalar(select(func.count()).select_from(ChessResult))==0
    assert database.scalar(select(func.count()).select_from(ChessRating))==0
    assert database.scalar(select(func.count()).select_from(MultiplayerMatch))==0


def test_concurrent_finish_awards_only_once(tmp_path):
    from concurrent.futures import ThreadPoolExecutor
    from threading import Barrier
    from sqlalchemy import create_engine
    from app.database.base import Base
    engine=create_engine("sqlite:///"+str(tmp_path/"chess-race.sqlite"),connect_args={"timeout":20})
    Base.metadata.create_all(engine)
    factory=sessionmaker(bind=engine)
    try:
        with factory() as db:
            game,_=finished(db)
        barrier=Barrier(4)
        def record(_):
            barrier.wait()
            return finalize_chess(ChessGame.from_dict(game.to_dict()),factory)
        with ThreadPoolExecutor(max_workers=4) as pool:
            records=list(pool.map(record,range(4)))
        assert all(result==records[0] for result in records)
        with factory() as db:
            assert db.get(ChessRating,1).rating==1010
            assert db.get(ChessRating,2).rating==995
            assert db.get(ChessRating,1).games==1
            assert db.scalar(select(func.count()).select_from(ChessResult))==1
            assert db.scalar(select(func.count()).select_from(MultiplayerMatch))==1
    finally:
        engine.dispose()
