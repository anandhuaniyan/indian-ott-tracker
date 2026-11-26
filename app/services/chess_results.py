"""One transaction commits Chess match, stats and rating audit together."""
from datetime import datetime, timezone
from sqlalchemy import select, text
from sqlalchemy.exc import IntegrityError
from app.models.chess import ChessRating, ChessResult
from app.models.multiplayer import MultiplayerMatch, MultiplayerMatchPlayer


def finalize_chess(game, session_factory):
    if game.state != "FINISHED":
        raise ValueError("Only authoritative finished matches may be recorded")
    # Unique result token plus ordered row locks makes duplicate finishes safe.
    # Retry handles simultaneous first-ever games trying to insert a rating row.
    for attempt in range(3):
        with session_factory() as db:
            try:
                if db.get_bind().dialect.name == "sqlite":
                    # SQLite has no SELECT FOR UPDATE. This is needed by local
                    # fixtures; production PostgreSQL uses ordered row locks.
                    db.execute(text("BEGIN IMMEDIATE"))
                existing = db.get(ChessResult, game.match_token)
                if existing:
                    return existing.summary
                humans = sorted(int(p["id"]) for p in game.players if not p["is_bot"])
                ratings = {}
                if game.rated:
                    if len(humans) != 2:
                        raise ValueError("Rated Chess requires two human seats")
                    for uid in humans:
                        row = db.scalar(select(ChessRating).where(ChessRating.user_id == uid).with_for_update())
                        if row is None:
                            row = ChessRating(user_id=uid, rating=1000, games=0, wins=0, losses=0, draws=0)
                            db.add(row)
                            db.flush()
                        ratings[uid] = row
                match = MultiplayerMatch(game_key="chess", room_code=game.room_code,
                    status="completed", completed_at=datetime.now(timezone.utc))
                db.add(match)
                db.flush()
                audit = []
                for player in game.players:
                    uid = None if player["is_bot"] else int(player["id"])
                    winner = player["id"] == game.winner_id
                    db.add(MultiplayerMatchPlayer(match_id=match.id, user_id=uid,
                        player_name=player["name"], is_bot=player["is_bot"], is_winner=winner))
                    if game.rated:
                        row = ratings[uid]
                        before = row.rating
                        delta = 0 if game.winner_id is None else 10 if winner else -5
                        row.rating = max(0, before + delta)
                        row.games += 1
                        row.draws += int(game.winner_id is None)
                        row.wins += int(winner)
                        row.losses += int(game.winner_id is not None and not winner)
                        audit.append({"user_id": uid, "before": before, "delta": row.rating-before,
                                      "after": row.rating, "requested_delta": delta})
                summary = {"match_token": game.match_token, "match_id": match.id,
                    "rated": game.rated, "winner_id": game.winner_id, "reason": game.result_reason,
                    "colors": game.colors, "options": dict(game.options), "moves": game.moves,
                    "ratings": audit}
                db.add(ChessResult(match_token=game.match_token, match_id=match.id,
                                   rated=game.rated, summary=summary))
                db.commit()
                return summary
            except IntegrityError:
                db.rollback()
                if attempt == 2:
                    raise
