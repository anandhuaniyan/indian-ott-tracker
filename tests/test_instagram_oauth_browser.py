"""Real Edge cookie semantics with all HTTPS requests intercepted offline."""
from pathlib import Path
import mimetypes
import os
from types import SimpleNamespace
from urllib.parse import parse_qs, urlsplit, urlencode
from unittest.mock import Mock

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from playwright.sync_api import sync_playwright

from app.api.v1 import instagram
from app.config.settings import settings
from app.core import session_auth
from app.database.connection import get_db
from app.services.instagram import oauth_state

ORIGIN = "https://ott-oauth.example.test"
BUILD = Path(os.environ.get("OTT_INSTAGRAM_BROWSER_BUILD", str(Path(__file__).resolve().parents[1] / "output/instagram-blockers-frontend-build")))


class Store:
    def __init__(self): self.rows = {}; self.now = 0
    def setex(self,key,ttl,value): self.rows[key]=(self.now+ttl,value)
    def get(self,key):
        expiry,value=self.rows.get(key,(0,None))
        return value if expiry > self.now else None
    def exists(self,key): return self.get(key) is not None
    def getdel(self,key):
        value=self.get(key); self.rows.pop(key,None); return value


@pytest.fixture(scope="module")
def browser():
    with sync_playwright() as playwright:
        browser=playwright.chromium.launch(channel="msedge",headless=True)
        yield browser
        browser.close()


@pytest.fixture
def flow(monkeypatch,browser):
    store=Store()
    monkeypatch.setattr(oauth_state,"_client",lambda:store)
    monkeypatch.setattr(session_auth,"_redis_client",lambda:store)
    monkeypatch.setattr(settings,"META_APP_ID","synthetic-app")
    monkeypatch.setattr(settings,"META_APP_SECRET","synthetic-secret")
    monkeypatch.setattr(settings,"META_REDIRECT_URI",ORIGIN+"/api/v1/instagram/callback")
    monkeypatch.setattr(settings,"META_FACEBOOK_PAGE_ID","1367686773098391")
    monkeypatch.setattr(settings,"META_EXPECTED_INSTAGRAM_ACCOUNT_ID","17841422260781741")
    monkeypatch.setattr(settings,"SITE_URL",ORIGIN)
    token=session_auth.create_session()
    app=FastAPI(); app.include_router(instagram.router)
    db=Mock(); stored={"token":None}
    db.query.return_value.filter_by.return_value.first.side_effect=lambda:stored["token"]
    db.add.side_effect=lambda item:stored.update(token=item)
    app.dependency_overrides[get_db]=lambda:db
    exchange=Mock(); response=Mock(); response.json.return_value={"access_token":"synthetic-token"}
    exchange.return_value=response
    monkeypatch.setattr(instagram.httpx,"post",exchange)
    monkeypatch.setattr(instagram.InstagramClient,"exchange_long_lived_token",lambda *args:{"access_token":"synthetic-long-token"})
    monkeypatch.setattr(instagram,"verify_account",lambda *args:SimpleNamespace(
        page_id="1367686773098391",instagram_id="17841422260781741",expires_at=1900000000))
    context=browser.new_context(service_workers="block")
    context.add_cookies([{"name":session_auth.COOKIE,"value":token,"domain":"ott-oauth.example.test",
                         "path":"/","secure":True,"httpOnly":True,"sameSite":"Strict"}])
    observations={"callback":[],"outbound_network":0,"blocked_hosts":[]}
    client=TestClient(app,base_url=ORIGIN)

    def route_request(route):
        request=route.request; url=urlsplit(request.url)
        if url.hostname=="www.facebook.com":
            state=parse_qs(url.query)["state"][0]
            observations["state"]=state
            callback=ORIGIN+"/api/v1/instagram/callback?"+urlencode({"state":state,"code":"synthetic-code"})
            observations["callback_url"]=callback
            route.fulfill(status=200,content_type="text/html",body=f'<a href="{callback}" id="finish">Finish authorization</a>')
            return
        if url.hostname!="ott-oauth.example.test":
            observations["outbound_network"]+=1; observations["blocked_hosts"].append(url.hostname);route.abort();return
        if url.path=="/begin":
            route.fulfill(status=200,content_type="text/html",body="""<button id="connect" onclick="fetch('/api/v1/instagram/auth/url',{credentials:'include'}).then(r=>r.json()).then(d=>location.assign(d.url))">Connect</button>""")
            return
        if url.path.startswith("/api/v1/instagram/"):
            cookies=request.headers.get("cookie","")
            if url.path.rstrip("/").endswith("/callback"):
                observations["callback"].append({"strict_cookie":session_auth.COOKIE+"=" in cookies,
                    "oauth_cookie":oauth_state.BINDING_COOKIE+"=" in cookies})
            client.cookies.clear()  # TestClient must not invent cookies absent from the browser.
            response=client.get(url.path+("?"+url.query if url.query else ""),headers={"cookie":cookies},follow_redirects=False)
            route.fulfill(status=response.status_code,headers=dict(response.headers),body=response.content)
            return
        if url.path.startswith("/api/"):
            route.fulfill(status=401,content_type="application/json",body='{"detail":"Unauthenticated"}')
            return
        asset=BUILD/url.path.lstrip("/") if url.path.startswith("/assets/") else BUILD/"index.html"
        assert asset.is_file(), "Build the offline browser fixture before testing"
        route.fulfill(status=200,content_type=mimetypes.guess_type(asset.name)[0] or "application/octet-stream",body=asset.read_bytes())

    context.route("**/*",route_request)
    page=context.new_page(); errors=[]
    page.on("pageerror",lambda exc:errors.append(type(exc).__name__))
    yield SimpleNamespace(page=page,context=context,store=store,db=db,exchange=exchange,
                          observations=observations,errors=errors)
    context.close();client.close()


def begin(flow):
    flow.page.goto(ORIGIN+"/api/v1/instagram/connect")
    flow.page.locator("#connectBtn").click()
    flow.page.wait_for_url("https://www.facebook.com/**")
    flow.page.locator("#finish").wait_for()


def test_cross_site_callback_uses_oauth_proof_without_strict_admin_cookie(flow):
    begin(flow)
    cookie=next(c for c in flow.context.cookies() if c["name"]==oauth_state.BINDING_COOKIE)
    assert cookie["sameSite"]=="Lax" and cookie["secure"] and cookie["httpOnly"]
    assert cookie["value"] not in flow.page.url
    flow.page.locator("#finish").click()
    flow.page.get_by_text("Instagram Account Connected",exact=True).wait_for()
    flow.page.get_by_text("17841422260781741").wait_for()
    assert flow.observations["callback"]==[{"strict_cookie":False,"oauth_cookie":True}]
    flow.db.commit.assert_called_once()
    assert not any(c["name"]==oauth_state.BINDING_COOKIE for c in flow.context.cookies())
    admin_cookie=next(c for c in flow.context.cookies() if c["name"]==session_auth.COOKIE)
    assert admin_cookie["sameSite"]=="Strict"
    # Intercept the replay: Edge has already exercised the real cross-site callback.
    # Replay fails with 400 because single-use state is consumed.
    status=flow.page.evaluate("url=>fetch(url,{credentials:'include'}).then(r=>r.status)",flow.observations["callback_url"]+"&review_replay=1")
    assert status==400
    assert flow.db.commit.call_count==1  # replay did not exchange or save again
    assert not flow.errors, flow.observations["blocked_hosts"]


@pytest.mark.parametrize("case",["missing-proof","mismatched-proof","expired","revoked","tampered-state","denied"])
def test_cross_site_redirect_rejects_invalid_attempts(flow,case):
    begin(flow)
    if case=="missing-proof":flow.context.clear_cookies(name=oauth_state.BINDING_COOKIE)
    if case=="mismatched-proof":
        flow.context.add_cookies([{"name":oauth_state.BINDING_COOKIE,"value":"different-browser-proof-value",
                                  "domain":"ott-oauth.example.test","path":"/","secure":True,"httpOnly":True,"sameSite":"Lax"}])
    if case=="expired":flow.store.now=601
    if case=="revoked":
        for key in list(flow.store.rows):
            if key.startswith("admin_session:"):flow.store.rows.pop(key)
    if case=="tampered-state":
        target=ORIGIN+"/api/v1/instagram/callback?code=synthetic-code&state="+"x"*43
        flow.page.locator("#finish").evaluate("(a,target)=>a.href=target",target)
    if case=="denied":
        target=ORIGIN+"/api/v1/instagram/callback?"+urlencode({"state":flow.observations["state"],"error":"access_denied"})
        flow.page.locator("#finish").evaluate("(a,target)=>a.href=target",target)
    flow.page.locator("#finish").click()
    flow.page.get_by_text("Instagram Authorization Failed",exact=True).wait_for()
    flow.exchange.assert_not_called();flow.db.commit.assert_not_called()
    assert not flow.errors, flow.observations["blocked_hosts"]


def test_connect_page_blocks_unauthenticated_browser(flow):
    flow.context.clear_cookies()
    response = flow.page.goto(ORIGIN + "/api/v1/instagram/connect")
    assert response.status == 401


def test_connect_page_rejects_untrusted_meta_domain_in_browser(flow):
    flow.page.goto(ORIGIN + "/api/v1/instagram/connect")
    flow.page.locator("#connectBtn").wait_for()
    # Intercept /api/v1/instagram/auth/url response in browser to return phishing URL
    flow.context.route("**/api/v1/instagram/auth/url", lambda route: route.fulfill(
        status=200, content_type="application/json", body='{"url":"https://evil.com/oauth"}'
    ))
    flow.page.locator("#connectBtn").click()
    flow.page.get_by_text("Untrusted authorization domain rejected: evil.com").wait_for()
    assert not flow.errors
