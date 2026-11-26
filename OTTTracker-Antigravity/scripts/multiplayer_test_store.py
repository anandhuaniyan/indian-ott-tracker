"""Loopback preview/test storage only. Never used by the production application."""
import asyncio
import time

class MemoryRoomStore:
    def __init__(self):
        self.values = {}
        self.locks = {}
        self.counters = {}

    async def get(self, key):
        return self.values.get(key)

    async def setex(self, key, seconds, value):
        self.values[key] = value

    def lock(self, key, **kwargs):
        return self.locks.setdefault(key, asyncio.Lock())

    async def eval(self, script, number_of_keys, key, seconds):
        count, expires = self.counters.get(key, (0, 0))
        if time.monotonic() >= expires:
            count, expires = 0, time.monotonic() + int(seconds)
        self.counters[key] = (count + 1, expires)
        return count + 1
