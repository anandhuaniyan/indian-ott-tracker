"""Loopback preview/test storage only. Never used by the production application."""
import asyncio
import time

class MemoryRoomStore:
    def __init__(self):
        self.values = {}
        self.locks = {}
        self.counters = {}
        self.sets = {}

    async def get(self, key):
        return self.values.get(key)

    async def setex(self, key, seconds, value):
        self.values[key] = value

    async def sadd(self, key, value):
        self.sets.setdefault(key, set()).add(value)

    async def srem(self, key, value):
        self.sets.setdefault(key, set()).discard(value)

    async def smembers(self, key):
        return set(self.sets.get(key, set()))

    def pipeline(self, transaction=True):
        store = self
        class Pipeline:
            def __init__(self): self.commands = []
            async def __aenter__(self): return self
            async def __aexit__(self, *args): self.commands.clear()
            def setex(self, *args): self.commands.append(("setex", args)); return self
            def sadd(self, *args): self.commands.append(("sadd", args)); return self
            def srem(self, *args): self.commands.append(("srem", args)); return self
            async def execute(self):
                for method, args in self.commands:
                    await getattr(store, method)(*args)
        return Pipeline()

    def lock(self, key, **kwargs):
        return self.locks.setdefault(key, asyncio.Lock())

    async def eval(self, script, number_of_keys, key, seconds):
        count, expires = self.counters.get(key, (0, 0))
        if time.monotonic() >= expires:
            count, expires = 0, time.monotonic() + int(seconds)
        self.counters[key] = (count + 1, expires)
        return count + 1
