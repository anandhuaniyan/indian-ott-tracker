"""Cross-worker QA against a disposable Redis instance, never production settings.

Start a volume-free Redis container on 127.0.0.1:6399 before running this script.
"""
import asyncio
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
os.environ.update(DATABASE_URL="sqlite://", REDIS_URL="redis://127.0.0.1:6399/0",
                  ENVIRONMENT="test", SECRET_KEY="disposable-room-transport-smoke-only")
from app.core.multiplayer import ConnectionManager


class Socket:
    def __init__(self):
        self.messages = []
    async def accept(self):
        pass
    async def send_json(self, message):
        self.messages.append(message)


async def wait_for(predicate):
    async with asyncio.timeout(5):
        while not predicate():
            await asyncio.sleep(0.02)


async def main():
    one, two = ConnectionManager(), ConnectionManager()
    tasks = []
    room = "QA2345"
    try:
        for manager in (one, two):
            await manager.connect_redis()
            assert await manager.redis.ping()
            manager._log_durable_match = lambda game: None
            tasks.append(asyncio.create_task(manager.listen_to_redis()))
        a, b = Socket(), Socket()
        await one.connect(a, room, "a", "1")
        await two.connect(b, room, "b", "2")
        await one.process_client_event(room, "1", "CREATE_ROOM", {"game_key": "color-clash"}, "One")
        await wait_for(lambda: a.messages)
        await two.process_client_event(room, "2", "JOIN_ROOM", {"game_key": "color-clash"}, "Two")
        await wait_for(lambda: b.messages)
        await wait_for(lambda: len(a.messages[-1]["players"]) == 2)
        await one.process_client_event(room, "1", "START_GAME", {})
        await wait_for(lambda: a.messages[-1].get("state") == "PLAYING" and b.messages[-1].get("state") == "PLAYING")
        game = await one.load_game(room)
        assert a.messages[-1]["hand"] == game.hands["1"]
        assert b.messages[-1]["hand"] == game.hands["2"]
        assert "hands" not in a.messages[-1] and "internal_state" not in b.messages[-1]
        before = game.action_sequence
        await two.process_client_event(room, "2", "DRAW", {})
        assert b.messages[-1]["type"] == "ERROR"
        assert (await one.load_game(room)).action_sequence == before
        await asyncio.gather(
            one.process_client_event(room, "1", "DRAW", {}),
            two.process_client_event(room, "1", "DRAW", {}),
        )
        game = await two.load_game(room)
        assert game.action_sequence == before + 1
        await two.process_client_event(room, "1", "LEAVE_ROOM", {})
        assert (await one.load_game(room)).host_id == "2"
        print("PASS: two Redis-backed workers, pubsub delivery, private hands, locked duplicate moves, host succession")
    finally:
        for task in tasks:
            task.cancel()
        await asyncio.gather(*tasks, return_exceptions=True)
        for manager in (one, two):
            await manager.close()


if __name__ == "__main__":
    asyncio.run(main())
