"""Disposable PostgreSQL only: targeted migration and real concurrent awards."""
import os
os.environ.update(DATABASE_URL="postgresql+psycopg://chessqa:disposable-chess-qa-only@127.0.0.1:55447/chessqa_v2",
    REDIS_URL="redis://127.0.0.1:6397/0",ENVIRONMENT="test")
import json
import time
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from threading import Barrier, Event
from sqlalchemy import create_engine, select, func, inspect
from sqlalchemy.orm import sessionmaker
from alembic import command
from alembic.config import Config
from alembic.script import ScriptDirectory
from app.database.base import Base
import app.models
from app.models.community_rating import User
from app.models.chess import ChessRating, ChessResult
from app.models.multiplayer import MultiplayerMatch, MultiplayerMatchPlayer
from app.core.games.chess_game import ChessGame
from app.services.chess_results import finalize_chess

root=Path(__file__).resolve().parents[1]
out=root/"tmp/multiplayer-final-20261011";out.mkdir(parents=True,exist_ok=True)
engine=create_engine(os.environ["DATABASE_URL"],pool_size=12,max_overflow=0)
factory=sessionmaker(bind=engine)
report={"production_writes":False,"database":"disposable chessqa_v2 at loopback 55447","checks":[]}
try:
    assert not inspect(engine).has_table("users"),"QA requires a fresh disposable database; never reset an existing DB"
    Base.metadata.create_all(engine,tables=[t for name,t in Base.metadata.tables.items()
        if not name.startswith("reader_") and name not in {"chess_ratings","chess_results"}])
    before=set(inspect(engine).get_table_names())
    config=Config(str(root/"alembic.ini"));graph=ScriptDirectory.from_config(config)
    path=[r.revision for r in graph.iterate_revisions("c11a2026chess","f1a4c8d20501")]
    assert path==["c11a2026chess"],path
    command.stamp(config,"f1a4c8d20501")
    command.upgrade(config,"c11a2026chess")
    assert set(inspect(engine).get_table_names())-before=={"alembic_version","chess_ratings","chess_results"}
    assert not any(n.startswith("reader_") for n in inspect(engine).get_table_names())
    command.downgrade(config,"f1a4c8d20501");command.upgrade(config,"c11a2026chess")
    report["migration"]={"production_current":"f1a4c8d20501","target":"c11a2026chess",
        "path":path,"local_head":graph.get_heads(),"unrelated_tables_created":False,"pass":True}
    with factory() as db:
        for uid in range(1,21):db.add(User(id=uid,email=f"chess-{uid}@staging.invalid",password_hash="not-a-login",display_name=f"QA {uid}"))
        db.commit()
    def game_for(one,two,draw=False,bot=False):
        game=ChessGame("QA2345",str(one));game.add_player(str(one),f"QA {one}")
        game.add_player(str(two),f"QA {two}",is_bot=bot);game.start_game()
        if draw:game.process_action(str(one),"OFFER_DRAW",{});game.process_action(str(two),"ACCEPT_DRAW",{})
        else:game.process_action(str(two),"RESIGN",{})
        return game
    match=game_for(1,2);barrier=Barrier(8)
    def finish(_):barrier.wait(timeout=10);return finalize_chess(ChessGame.from_dict(match.to_dict()),factory)
    with ThreadPoolExecutor(max_workers=8) as pool:results=list(pool.map(finish,range(8)))
    assert all(result==results[0] for result in results)
    with factory() as db:
        assert db.get(ChessRating,1).rating==1010 and db.get(ChessRating,2).rating==995
        assert db.get(ChessRating,1).games==db.get(ChessRating,2).games==1
        assert db.scalar(select(func.count()).select_from(ChessResult))==1
        assert db.scalar(select(func.count()).select_from(MultiplayerMatch))==1
        assert db.scalar(select(func.count()).select_from(MultiplayerMatchPlayer))==2
    report["checks"].append({"case":"8 simultaneous same-match finalizations","durable_results":1,"rating_awards":1,"ratings":[1010,995],"pass":True})
    draw=finalize_chess(game_for(3,4,draw=True),factory)
    assert all(row["before"]==row["after"]==1000 and row["delta"]==0 for row in draw["ratings"])
    ai=finalize_chess(game_for(5,6,bot=True),factory);assert not ai["rated"] and not ai["ratings"]
    with factory() as db:assert db.get(ChessRating,5) is None
    report["checks"].append({"case":"draw stats and AI match history without ratings","pass":True})
    locked=game_for(7,8)
    with factory() as db:
        db.add_all([ChessRating(user_id=uid,rating=1000,games=0,wins=0,losses=0,draws=0) for uid in (7,8)]);db.commit()
    entered=Event()
    with factory() as holder,ThreadPoolExecutor(max_workers=1) as pool:
        holder.scalar(select(ChessRating).where(ChessRating.user_id==7).with_for_update())
        def blocked():entered.set();return finalize_chess(locked,factory)
        pending=pool.submit(blocked);assert entered.wait(2);time.sleep(.3)
        assert not pending.done(),"SELECT FOR UPDATE must block competing rating writes"
        holder.rollback();pending.result(timeout=10)
    report["checks"].append({"case":"real PostgreSQL row lock blocks until transaction releases","pass":True})
    parallel=[game_for(9,10),game_for(9,11)];gate=Barrier(2)
    def distinct(value):gate.wait(timeout=5);return finalize_chess(value,factory)
    with ThreadPoolExecutor(max_workers=2) as pool:list(pool.map(distinct,parallel))
    with factory() as db:
        assert db.get(ChessRating,9).rating==1020 and db.get(ChessRating,9).games==2
        assert db.get(ChessRating,10).rating==db.get(ChessRating,11).rating==995
    report["checks"].append({"case":"different concurrent matches sharing one rating row have no lost updates","pass":True})
    report.update(pass_all=True,duplicate_award=False)
finally:
    engine.dispose()
    (out/"postgres.json").write_text(json.dumps(report,indent=2),encoding="utf-8")
print(json.dumps(report,indent=2))
