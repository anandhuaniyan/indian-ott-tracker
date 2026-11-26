"""Full-suite runner with test-only environmental/network safeguards.

No notification credentials inherited, no production DB/Redis connections.
Tests can still monkeypatch fake delivery clients to exercise notification rules.
"""
import ipaddress
import os
import socket
import tempfile
from pathlib import Path

os.environ.update(DATABASE_URL="sqlite://", REDIS_URL="redis://127.0.0.1:1/0",
    ENVIRONMENT="test", SMTP_HOST="", SMTP_FROM="", SMTP_USERNAME="", SMTP_PASSWORD="",
    DISCORD_WEBHOOK_URL="", DISCORD_BOT_ENDPOINT="", AI_RESEARCH_DISCORD_ENABLED="false",
    AI_RESEARCH_DISCORD_WEBHOOK_URL="", SECRET_KEY="multiplayer-isolated-test-only")

original_connect = socket.socket.connect
original_connect_ex = socket.socket.connect_ex
original_getaddrinfo = socket.getaddrinfo


def allowed(address):
    if not isinstance(address, tuple):
        return True  # Local platform IPC, not an internet endpoint.
    host, port = address[:2]
    try:
        loopback = host == "localhost" or ipaddress.ip_address(host).is_loopback
    except ValueError:
        loopback = False
    return loopback and port not in {5432, 5433, 6379, 6380, 25, 465, 587}


def connect(sock, address):
    if not allowed(address):
        raise OSError("QA guard blocked external/production connection")
    return original_connect(sock, address)


def connect_ex(sock, address):
    if not allowed(address):
        raise OSError("QA guard blocked external/production connection")
    return original_connect_ex(sock, address)


def getaddrinfo(host, port, *args, **kwargs):
    if host is not None and not allowed((host, port or 0)):
        raise OSError("QA guard blocked external/production DNS lookup")
    return original_getaddrinfo(host, port, *args, **kwargs)


if __name__ == "__main__":
    import pytest
    class IsolatedOAuthFixture:
        @pytest.fixture(autouse=True)
        def qa_oauth_store(self, request, monkeypatch):
            # Seven existing OAuth tests omit their Redis fixture. Supply the
            # missing test dependency, without skipping tests or changing app
            # behavior. Other Redis outage/security tests retain their fakes.
            needed = request.node.path.name == "test_pinterest_exchange.py" or \
                request.node.name == "test_pinterest_oauth_state_is_single_use_and_callback_url_is_clean"
            if not needed:
                return
            import threading
            import time
            from app.services.pinterest import oauth_state
            values, lock = {}, threading.Lock()
            class Store:
                def setex(self, key, seconds, value):
                    with lock:
                        values[key] = (value, time.monotonic() + seconds)
                def getdel(self, key):
                    with lock:
                        value = values.pop(key, None)
                    return value[0] if value and value[1] > time.monotonic() else None
            store = Store()
            monkeypatch.setattr(oauth_state, "_client", lambda: store)
    socket.socket.connect = connect
    socket.socket.connect_ex = connect_ex
    socket.getaddrinfo = getaddrinfo
    parent = Path(__file__).resolve().parents[1] / "tmp/multiplayer-20261011"
    parent.mkdir(parents=True, exist_ok=True)
    target = tempfile.mkdtemp(prefix="backend-test-", dir=parent)
    raise SystemExit(pytest.main(["tests", "-q", "--basetemp=" + target], plugins=[IsolatedOAuthFixture()]))
