"""Real local Uvicorn/FastAPI logging with no external services or credentials."""
import logging
import socket
import threading
import time
from unittest.mock import Mock

import httpx
import pytest
import uvicorn
from fastapi import FastAPI

from app.api.v1 import instagram
from app.database.connection import get_db
from app.core.oauth_logging import install_oauth_log_filters


def test_real_uvicorn_handles_variants_and_malformed_requests_without_secrets(monkeypatch,caplog):
    caplog.set_level(logging.INFO)
    install_oauth_log_filters()
    app=FastAPI();app.include_router(instagram.router)
    app.dependency_overrides[get_db]=lambda:Mock()
    monkeypatch.setattr(instagram,"validate_state",lambda *args:False)
    sock=socket.socket();sock.bind(("127.0.0.1",0));sock.listen(128)
    port=sock.getsockname()[1]
    server=uvicorn.Server(uvicorn.Config(app,log_config=None,access_log=True,lifespan="off",http="h11"))
    thread=threading.Thread(target=server.run,kwargs={"sockets":[sock]},daemon=True);thread.start()
    try:
        deadline=time.monotonic()+5
        while not server.started and time.monotonic()<deadline:time.sleep(.01)
        assert server.started
        with httpx.Client(base_url=f"http://127.0.0.1:{port}",follow_redirects=False,timeout=5) as client:
            for path in ["/api/v1/instagram/callback","/api/v1/instagram/callback/",
                         "/api/v1/instagram/%63allback","/api/v1/instagram/callback/unexpected",
                         "/api//v1/instagram/callback"]:
                response=client.get(path,params={"code":"SYNTHETIC_CODE","state":"SYNTHETIC_STATE","access_token":"SYNTHETIC_TOKEN"},
                                    headers={"cookie":"synthetic=SYNTHETIC_COOKIE","authorization":"Bearer SYNTHETIC_TOKEN"})
                assert response.status_code in {303,404}
        connection=socket.create_connection(("127.0.0.1",port),timeout=5)
        connection.sendall(b"GET /api/v1/instagram/callback?code=SYNTHETIC_CODE HTTP/1.1\r\nHost: localhost\r\nBad Header: SYNTHETIC_COOKIE\r\n\r\n")
        connection.recv(1024);connection.close()
    finally:
        server.should_exit=True;thread.join(timeout=5);sock.close()
    assert not thread.is_alive()
    assert "OAuth callback response status=" in caplog.text
    assert "SYNTHETIC_" not in caplog.text
