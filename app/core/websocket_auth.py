"""Guard both directions of an authenticated socket, including idle clients."""
import asyncio
import contextvars
from concurrent.futures import ThreadPoolExecutor
from contextlib import suppress

from starlette.websockets import WebSocketDisconnect

RECHECK_SECONDS = 1.0
VALIDATION_TIMEOUT_SECONDS = 2.0
# Avoid sharing Python's small default executor with unrelated socket work.
# Stay below the authority's 32-call admission bound, reserving eight for HTTP.
_validation_workers = ThreadPoolExecutor(max_workers=24, thread_name_prefix='socket-auth')


class SessionWebSocket:
    def __init__(self, socket, validate):
        self.socket, self.validate = socket, validate
        self.closed = asyncio.Event()
        self.send_lock = asyncio.Lock()
        self.validation_lock = asyncio.Lock()
        self.watcher = None

    async def authorized(self):
        if self.closed.is_set():
            return False
        async with self.validation_lock:
            if self.closed.is_set():
                return False
            try:
                valid = await asyncio.wait_for(
                    asyncio.get_running_loop().run_in_executor(
                        _validation_workers, contextvars.copy_context().run, self.validate
                    ), VALIDATION_TIMEOUT_SECONDS
                )
            except Exception:
                valid = False
        if not valid:
            await self.close(code=1008)
        return bool(valid)

    async def accept(self):
        if not await self.authorized():
            raise WebSocketDisconnect(1008)
        await self.socket.accept()
        self.watcher = asyncio.create_task(self._watch())

    async def _watch(self):
        while not self.closed.is_set():
            await asyncio.sleep(RECHECK_SECONDS)
            if not await self.authorized():
                return

    async def receive_text(self):
        if self.closed.is_set():
            raise WebSocketDisconnect(1008)

        async def receive_if_open():
            # Task execution can begin after close(), even if it was scheduled
            # while open. Check here too, with no await before raw receive.
            if self.closed.is_set():
                raise WebSocketDisconnect(1008)
            return await self.socket.receive_text()

        receive = asyncio.create_task(receive_if_open())
        closed = asyncio.create_task(self.closed.wait())
        try:
            await asyncio.wait((receive, closed), return_when=asyncio.FIRST_COMPLETED)
            if self.closed.is_set() or not await self.authorized():
                raise WebSocketDisconnect(1008)
            return receive.result()
        finally:
            for task in (receive, closed):
                if not task.done():
                    task.cancel()
            for task in (receive, closed):
                with suppress(asyncio.CancelledError, WebSocketDisconnect):
                    await task

    async def send_json(self, value):
        if not await self.authorized():
            raise WebSocketDisconnect(1008)
        async with self.send_lock:
            if self.closed.is_set():
                raise WebSocketDisconnect(1008)
            await self.socket.send_json(value)

    async def close(self, code=1000, reason=None):
        async with self.send_lock:
            if self.closed.is_set():
                return
            self.closed.set()
            with suppress(WebSocketDisconnect, OSError):
                await self.socket.close(code=code, reason=reason)

    async def stop(self):
        self.closed.set()
        if self.watcher:
            self.watcher.cancel()
            with suppress(asyncio.CancelledError):
                await self.watcher
