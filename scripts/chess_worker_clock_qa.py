"""Actual two API processes and disposable PostgreSQL/Redis only."""
import os,json,time
os.environ.update(DATABASE_URL="postgresql+psycopg://chessqa:disposable-chess-qa-only@127.0.0.1:55447/chessqa_v2",ENVIRONMENT="test")
from pathlib import Path
import httpx
import redis
from sqlalchemy import create_engine,select,func
from sqlalchemy.orm import Session
from app.models.chess import ChessResult,ChessRating
from app.models.multiplayer import MultiplayerMatchPlayer
engine=create_engine(os.environ["DATABASE_URL"])
store=redis.Redis.from_url("redis://127.0.0.1:6397/0",decode_responses=True)
report={"production_writes":False,"checks":[]}
try:
    with httpx.Client(timeout=5) as client:
        origins=["http://127.0.0.1:5198","http://127.0.0.1:5199"]
        health=[client.get(o+"/__qa/health").json() for o in origins]
        assert len({row["pid"] for row in health})==2 and all(row["redis"] for row in health)
        report["worker_pids"]=[row["pid"] for row in health]
        for kind in ["timeout","pending"]:
            response=client.post(origins[0]+"/__qa/chess/"+kind);response.raise_for_status();case=response.json()
            code,token=case["room_code"],case["match_token"]
            if kind=="pending":
                state=client.get(origins[1]+f"/__qa/chess-result/{code}/{token}").json()
                assert state["active"] and state["record"] is None and state["game_state"]=="FINISHED"
            start=time.monotonic()
            while True:
                states=[client.get(o+f"/__qa/chess-result/{code}/{token}").json() for o in origins]
                if all(state["record"] and not state["active"] for state in states):break
                assert time.monotonic()-start<12,"two clock workers must finalize and remove the active index"
                time.sleep(.15)
            assert states[0]==states[1]
            with Session(engine) as db:
                rows=db.scalars(select(ChessResult).where(ChessResult.match_token==token)).all()
                assert len(rows)==1
                assert db.scalar(select(func.count()).select_from(MultiplayerMatchPlayer).where(MultiplayerMatchPlayer.match_id==rows[0].match_id))==2
                assert all(row["after"]==max(0,row["before"]+row["requested_delta"]) for row in rows[0].summary["ratings"])
            report["checks"].append({"case":kind,"no_connected_chess_clients":True,"durable_result_count":1,
                "workers_agree":True,"active_index_removed":True,"audit":states[0]["record"]["ratings"],"pass":True})
        with Session(engine) as db:
            assert db.get(ChessRating,13).rating==db.get(ChessRating,14).rating==1005
            assert db.get(ChessRating,13).games==db.get(ChessRating,14).games==2
        assert not store.smembers("chess:active")
    report.update(pass_all=True,duplicate_award=False)
finally:
    engine.dispose();store.close()
    (Path(__file__).resolve().parents[1]/"tmp/multiplayer-final-20261011/worker-clocks.json").write_text(json.dumps(report,indent=2),encoding="utf-8")
print(json.dumps(report,indent=2))
