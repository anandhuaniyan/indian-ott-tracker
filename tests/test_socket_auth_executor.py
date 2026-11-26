"""Unrelated default-executor work must not starve socket authorization."""
import asyncio
from concurrent.futures import ThreadPoolExecutor
import threading
from app.core.websocket_auth import SessionWebSocket


def test_default_executor_saturation_does_not_block_fresh_authentication():
    async def scenario():
        loop = asyncio.get_running_loop()
        loop.set_default_executor(ThreadPoolExecutor(max_workers=1))
        release = threading.Event()
        blocked = loop.run_in_executor(None, release.wait)
        guard = SessionWebSocket(None, lambda: True)
        try:
            assert await asyncio.wait_for(guard.authorized(), timeout=0.5)
        finally:
            release.set()
            await blocked
            await guard.stop()
    asyncio.run(scenario())
