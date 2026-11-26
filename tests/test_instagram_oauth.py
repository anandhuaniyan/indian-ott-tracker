import logging
import time
from types import SimpleNamespace
from unittest.mock import Mock
import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from app.config.settings import settings
from app.services.instagram.oauth import verify_account, OAuthFailure, REQUIRED_SCOPES
from app.services.instagram import oauth_state
from app.api.v1 import instagram
from app.database.connection import get_db
from app.core.oauth_logging import OAuthLogFilter

PAGE="1367686773098391"
IG="17841422260781741"

class Meta:
    def __init__(self):
        self.pages={"data":[]}
        self.debug={"is_valid":True,"app_id":"test-app","expires_at":int(time.time())+3600,"scopes":list(REQUIRED_SCOPES)}
        self.page={"id":PAGE,"instagram_business_account":{"id":IG}}
        self.permissions={"data":[{"permission":p,"status":"granted"} for p in REQUIRED_SCOPES]}
        self.calls=[]
    def get_user_accounts(self): return self.pages
    def _request(self, method, path, **kwargs):
        self.calls.append(path)
        return {"/debug_token":{"data":self.debug},"/me/permissions":self.permissions,
                "/"+PAGE:self.page,"/"+IG:{"id":IG},
                "/"+IG+"/content_publishing_limit":{"data":[{"quota_usage":0}]}}[path]

@pytest.fixture
def meta(monkeypatch):
    monkeypatch.setattr(settings,"META_APP_ID","test-app")
    monkeypatch.setattr(settings,"META_FACEBOOK_PAGE_ID",PAGE)
    monkeypatch.setattr(settings,"META_EXPECTED_INSTAGRAM_ACCOUNT_ID",IG)
    return Meta()

def test_empty_enumeration_direct_lookup_and_preflight(meta):
    account=verify_account(meta,"private-token")
    assert (account.page_id,account.instagram_id)==(PAGE,IG)
    assert "/"+PAGE in meta.calls
    assert "/"+IG+"/content_publishing_limit" in meta.calls

def test_empty_enumeration_without_configuration(meta,monkeypatch):
    monkeypatch.setattr(settings,"META_FACEBOOK_PAGE_ID","")
    with pytest.raises(OAuthFailure,match="configuration"): verify_account(meta,"token")

def test_enumerated_page_still_verified_directly(meta,monkeypatch):
    meta.pages={"data":[meta.page]}
    assert verify_account(meta,"token").instagram_id==IG
    assert "/"+PAGE in meta.calls

@pytest.mark.parametrize("mutation,stage",[
 (lambda m: m.page.update(id="other"),"account_mismatch"),
 (lambda m: m.page.update(instagram_business_account={"id":"123"}),"account_mismatch"),
 (lambda m: m.debug.update(expires_at=int(time.time())-1),"token_expired"),
 (lambda m: m.debug.update(is_valid=False),"token_expired"),
 (lambda m: m.debug.update(data_access_expires_at=int(time.time())-1),"token_expired"),
 (lambda m: m.debug.update(app_id="other-app"),"token_app_mismatch"),
 (lambda m: m.permissions.update(data=[]),"insufficient_permissions"),
 (lambda m: m.debug.update(scopes=[]),"insufficient_permissions"),
 (lambda m: m.debug.update(granular_scopes=[{"scope":"instagram_basic","target_ids":["999"]}]),"insufficient_permissions"),
])
def test_rejects_invalid_account_or_access(meta,mutation,stage):
    mutation(meta)
    with pytest.raises(OAuthFailure,match=stage): verify_account(meta,"token")

def test_direct_lookup_failure_is_not_a_success(meta):
    original=meta._request
    def fail(method,path,**kwargs):
        if path=="/"+PAGE: raise RuntimeError("private-token")
        return original(method,path,**kwargs)
    meta._request=fail
    with pytest.raises(RuntimeError): verify_account(meta,"token")

class Redis:
    def __init__(self): self.rows={}; self.now=0
    def setex(self,key,ttl,value): self.rows[key]=(self.now+ttl,value)
    def get(self,key):
        expiry,value=self.rows.get(key,(0,None))
        return value if expiry>self.now else None
    def getdel(self,key):
        expiry,value=self.rows.pop(key,(0,None))
        return value if expiry>self.now else None

@pytest.fixture
def state_store(monkeypatch):
    store=Redis(); monkeypatch.setattr(oauth_state,"_client",lambda:store); return store

def _initiate(monkeypatch, state_store):
    from app.core import session_auth
    token=session_auth._signer().dumps({"admin":True,"sid":"test-sid","cv":session_auth._credential_version()})
    key=session_auth._session_key("test-sid")
    state_store.setex(key,28800,"1")
    request=SimpleNamespace(cookies={"ott_admin_session":token})
    return oauth_state.create_state(request,"test-sid")


def test_random_single_use_state(state_store,monkeypatch):
    first,proof=_initiate(monkeypatch,state_store)
    second,_=_initiate(monkeypatch,state_store)
    assert first!=second
    assert oauth_state.validate_state(first,proof,Mock())
    assert not oauth_state.validate_state(first,proof,Mock())
    assert first not in str(state_store.rows)
    assert proof not in str(state_store.rows)


def test_expired_state(state_store,monkeypatch):
    state,proof=_initiate(monkeypatch,state_store); state_store.now=601
    assert not oauth_state.validate_state(state,proof,Mock())


def test_wrong_browser_burns_state(state_store,monkeypatch):
    state,proof=_initiate(monkeypatch,state_store)
    assert not oauth_state.validate_state(state,"other-browser-proof-value",Mock())
    assert not oauth_state.validate_state(state,proof,Mock())


def test_callback_does_not_require_strict_cookie(state_store,monkeypatch):
    state,proof=_initiate(monkeypatch,state_store)
    assert oauth_state.validate_state(state,proof,Mock())

@pytest.fixture
def callback(monkeypatch):
    db=Mock()
    app=FastAPI(); app.include_router(instagram.router)
    app.dependency_overrides[get_db]=lambda:db
    monkeypatch.setattr(settings,"META_FACEBOOK_PAGE_ID",PAGE)
    monkeypatch.setattr(settings,"META_EXPECTED_INSTAGRAM_ACCOUNT_ID",IG)
    monkeypatch.setattr(instagram,"validate_state",lambda *args:True)
    return TestClient(app),db

def test_callback_invalid_state_never_exchanges(callback,monkeypatch):
    client,db=callback; exchange=Mock()
    monkeypatch.setattr(instagram,"validate_state",lambda *args:False)
    monkeypatch.setattr(instagram.httpx,"post",exchange)
    result=client.get("/api/v1/instagram/callback?code=private-code&state=invalid",follow_redirects=False)
    assert result.status_code == 400
    assert "state_validation" in result.text
    exchange.assert_not_called(); db.commit.assert_not_called()

def test_callback_storage_after_verification_only(callback,monkeypatch,caplog):
    client,db=callback
    response=Mock(); response.json.return_value={"access_token":"private-token"}
    monkeypatch.setattr(instagram.httpx,"post",lambda *args,**kwargs:response)
    monkeypatch.setattr(instagram.InstagramClient,"exchange_long_lived_token",lambda *args:{"access_token":"private-token"})
    monkeypatch.setattr(instagram,"verify_account",lambda *args:SimpleNamespace(page_id=PAGE,instagram_id=IG,expires_at=int(time.time())+3600))
    result=client.get("/api/v1/instagram/callback?code=private-code&state=valid",follow_redirects=False)
    assert result.status_code == 200
    assert "Account verified and connected successfully" in result.text
    assert IG in result.text
    db.commit.assert_called_once()
    assert "private-token" not in caplog.text

@pytest.mark.parametrize("failure",[OAuthFailure("insufficient_permissions"),RuntimeError("private-token private-code")])
def test_callback_failure_is_sanitized_and_never_saved(callback,monkeypatch,caplog,failure):
    client,db=callback
    response=Mock(); response.json.return_value={"access_token":"private-token"}
    monkeypatch.setattr(instagram.httpx,"post",lambda *args,**kwargs:response)
    monkeypatch.setattr(instagram.InstagramClient,"exchange_long_lived_token",lambda *args:{"access_token":"private-token"})
    def reject(*args): raise failure
    monkeypatch.setattr(instagram,"verify_account",reject)
    result=client.get("/api/v1/instagram/callback?code=private-code&state=valid",follow_redirects=False)
    assert result.status_code == 400
    assert "Instagram Authorization Failed" in result.text
    db.add.assert_not_called(); db.commit.assert_not_called(); db.rollback.assert_called_once()
    assert "private-token" not in caplog.text and "private-code" not in caplog.text

def test_access_log_redaction():
    record=logging.LogRecord("uvicorn.access",20,"",0,'%s - "%s %s HTTP/%s" %d',("ip","GET","/api/v1/instagram/callback?code=secret&state=secret","1.1",303),None)
    OAuthLogFilter().filter(record)
    assert "secret" not in record.getMessage()


def test_pagination_finds_account(meta,monkeypatch):
    meta.pages={"data":[],"paging":{"next":"untrusted-url-with-token","cursors":{"after":"cursor"}}}
    original=meta._request
    def request(method,path,**kwargs):
        if path=="/me/accounts":
            assert kwargs["params"]["after"]=="cursor"
            return {"data":[meta.page]}
        return original(method,path,**kwargs)
    meta._request=request
    assert verify_account(meta,"token").instagram_id==IG


def test_permission_probe_failure_rejects_connection(meta):
    original=meta._request
    def request(method,path,**kwargs):
        if path.endswith("/content_publishing_limit"): return {"data":[]}
        return original(method,path,**kwargs)
    meta._request=request
    with pytest.raises(OAuthFailure,match="capability_check"): verify_account(meta,"token")


def test_state_store_failure_fails_closed(monkeypatch):
    monkeypatch.setattr(oauth_state,"_client",lambda: (_ for _ in ()).throw(ConnectionError()))
    assert not oauth_state.validate_state("x"*32,"binding",Mock())
    with pytest.raises(ConnectionError): oauth_state.create_state(SimpleNamespace(cookies={}),"binding")


def test_http_client_diagnostics_do_not_expose_credentials():
    record=logging.LogRecord("httpx",20,"",0,"GET https://graph.facebook.com/debug_token?input_token=private-token",(),None)
    OAuthLogFilter().filter(record)
    assert "private-token" not in record.getMessage()


def test_callback_requires_live_initiating_session(callback,monkeypatch,state_store):
    client,db=callback
    state,proof=_initiate(monkeypatch,state_store)
    from app.core import session_auth
    state_store.rows.pop(session_auth._session_key("test-sid"))
    monkeypatch.setattr(instagram,"validate_state",oauth_state.validate_state)
    exchange=Mock(); monkeypatch.setattr(instagram.httpx,"post",exchange)
    client.cookies.set(oauth_state.BINDING_COOKIE,proof)
    result=client.get("/api/v1/instagram/callback",params={"code":"private-code","state":state},follow_redirects=False)
    assert result.status_code == 400 and "state_validation" in result.text
    exchange.assert_not_called()


def test_client_uses_bearer_header_and_redacts_meta_errors(monkeypatch,caplog):
    from app.services.instagram.client import InstagramClient, InstagramAPIError
    from app.services.instagram import client as module
    response=Mock(status_code=400,text="private-token private-code")
    request=Mock(return_value=response); monkeypatch.setattr(module.httpx,"request",request)
    with pytest.raises(InstagramAPIError) as failure:
        InstagramClient("private-token").get_user_accounts()
    kwargs=request.call_args.kwargs
    assert "access_token" not in kwargs["params"]
    assert kwargs["headers"]["Authorization"]=="Bearer private-token"
    assert "private-token" not in str(failure.value) and "private-token" not in caplog.text


def test_expired_connection_status(callback):
    client,db=callback
    from datetime import datetime,timezone,timedelta
    db.query.return_value.filter_by.return_value.first.return_value=SimpleNamespace(
        expires_at=datetime.now(timezone.utc)-timedelta(seconds=1),instagram_account_id=IG,facebook_page_id=PAGE)
    status_route = next(r for r in instagram.router.routes if r.path == "/api/v1/instagram/auth/status")
    client.app.dependency_overrides[status_route.dependant.dependencies[-1].call] = lambda: "admin-session"
    result = client.get("/api/v1/instagram/auth/status")
    assert result.status_code==200
    assert result.json()["connected"] is False
    assert result.json()["publishing_readiness"]=="not_verified"


@pytest.mark.parametrize("setting,value",[
 ("META_FACEBOOK_PAGE_ID", ""), ("META_EXPECTED_INSTAGRAM_ACCOUNT_ID", ""),
 ("META_FACEBOOK_PAGE_ID", "not-a-number"), ("META_EXPECTED_INSTAGRAM_ACCOUNT_ID", "not-a-number"),
 ("META_FACEBOOK_PAGE_ID", "999"), ("META_EXPECTED_INSTAGRAM_ACCOUNT_ID", "999"),
 ("META_FACEBOOK_PAGE_ID", " 1367686773098391"),
])
def test_pins_fail_closed_before_any_meta_request(meta,monkeypatch,setting,value):
    monkeypatch.setattr(settings,setting,value)
    with pytest.raises(OAuthFailure,match="configuration"): verify_account(meta,"synthetic-token")
    assert not meta.calls


@pytest.mark.parametrize("setting",["META_FACEBOOK_PAGE_ID","META_EXPECTED_INSTAGRAM_ACCOUNT_ID"])
def test_bad_pins_never_exchange_or_persist(callback,monkeypatch,setting):
    client,db=callback
    monkeypatch.setattr(settings,setting,"")
    exchange=Mock(); monkeypatch.setattr(instagram.httpx,"post",exchange)
    result=client.get("/api/v1/instagram/callback?code=synthetic&state=synthetic",follow_redirects=False)
    assert result.status_code == 400 and "configuration" in result.text
    exchange.assert_not_called(); db.add.assert_not_called(); db.commit.assert_not_called()


@pytest.mark.parametrize("mutation",["missing","tampered","expired-session","revoked","credential-changed","tampered-record"])
def test_attempt_rejects_missing_tampered_or_revoked_proof(state_store,monkeypatch,mutation):
    state,proof=_initiate(monkeypatch,state_store)
    from app.core import session_auth
    if mutation=="missing": proof=None
    if mutation=="tampered": proof="tampered-browser-proof-value"
    if mutation=="expired-session":
        record=oauth_state._signer().loads(state_store.get(oauth_state._key(state)))
        record["session"]["expires"]=0
        state_store.setex(oauth_state._key(state),600,oauth_state._signer().dumps(record))
    if mutation=="revoked":state_store.rows.pop(session_auth._session_key("test-sid"))
    if mutation=="credential-changed":monkeypatch.setattr(settings,"ADMIN_PASSWORD_HASH","changed-synthetic-hash")
    if mutation=="tampered-record":state_store.setex(oauth_state._key(state),600,"tampered-signed-record")
    assert not oauth_state.validate_state(state,proof,Mock())
    assert state_store.get(oauth_state._key(state)) is None


@pytest.mark.parametrize("path",[
 "/api/v1/instagram/callback?code=SYNTHETIC&state=SYNTHETIC",
 "/api/v1/instagram/callback/?code=SYNTHETIC&state=SYNTHETIC",
 "/api//v1/instagram//callback/?code=SYNTHETIC&state=SYNTHETIC",
 "/api/v1/instagram%2Fcallback?code=SYNTHETIC",
 "/api/v1/instagram/%63allback?state=SYNTHETIC",
 "/api/v1/instagram/x/../callback?code=SYNTHETIC",
 "/api/v1/instagram/callback/SYNTHETIC?bad=SYNTHETIC",
 "/malformed?access_token=SYNTHETIC&client_secret=SYNTHETIC",
])
def test_access_redaction_variants(path):
    record=logging.LogRecord("uvicorn.access",20,"",0,'%s - "%s %s HTTP/%s" %d',("ip","GET",path,"1.1",307),None)
    OAuthLogFilter().filter(record)
    assert "SYNTHETIC" not in record.getMessage()


@pytest.mark.parametrize("message",[
 "Authorization: Bearer SYNTHETIC", "Cookie: session=SYNTHETIC", "Set-Cookie: session=SYNTHETIC",
 "client_secret='SYNTHETIC'", "{'access_token': 'SYNTHETIC'}", "state=SYNTHETIC",
 "https://graph.facebook.com/debug_token?input_token=SYNTHETIC",
 "GET /api/v1/instagram/callback/?code=SYNTHETIC",
])
def test_all_logging_handlers_and_future_child_loggers_are_safe(message):
    import io
    from app.core.oauth_logging import install_oauth_log_filters
    install_oauth_log_filters()
    stream=io.StringIO(); handler=logging.StreamHandler(stream)
    logger=logging.getLogger("future.proxy.httpcore.trace")
    logger.addHandler(handler); old=logger.level; logger.setLevel(logging.DEBUG)
    try: logger.warning(message)
    finally: logger.removeHandler(handler); logger.setLevel(old)
    assert "SYNTHETIC" not in stream.getvalue()


def test_exception_logging_is_safe_even_when_message_is_generic():
    import sys
    try: raise ValueError("Cookie: SYNTHETIC")
    except ValueError:
        record=logging.LogRecord("uvicorn.error",40,"",0,"Request failed",(),sys.exc_info())
    OAuthLogFilter().filter(record)
    assert record.exc_info is None
    assert "SYNTHETIC" not in record.getMessage()


def test_user_admin_attempt_rechecks_role_version_and_revocation(state_store,monkeypatch):
    from app.core import user_auth
    token=user_auth._signer().dumps({"uid":7,"sid":"user-test-sid","ver":2})
    state_store.setex(user_auth._session_key("user-test-sid"),10000,"7:2")
    state,proof=oauth_state.create_state(SimpleNamespace(cookies={"ott_user_session":token}),"user:7")
    db=Mock(); db.get.return_value=SimpleNamespace(is_active=True,role="ADMIN",auth_session_version=2)
    assert oauth_state.validate_state(state,proof,db)
    state,proof=oauth_state.create_state(SimpleNamespace(cookies={"ott_user_session":token}),"user:7")
    db.get.return_value.role="USER"
    assert not oauth_state.validate_state(state,proof,db)


def test_cookie_has_secure_redirect_attributes(callback,monkeypatch):
    client,_=callback
    from app.core.session_auth import require_admin_session
    client.app.dependency_overrides[require_admin_session]=lambda:"identity"
    monkeypatch.setattr(settings,"META_APP_ID","synthetic-app")
    monkeypatch.setattr(settings,"META_APP_SECRET","synthetic-secret")
    monkeypatch.setattr(instagram,"create_state",lambda *args:("synthetic-state-value","synthetic-browser-proof"))
    response=client.get("/api/v1/instagram/auth/url")
    cookie=response.headers["set-cookie"]
    assert "Secure" in cookie and "HttpOnly" in cookie and "SameSite=lax" in cookie and "Max-Age=600" in cookie
    assert "synthetic-browser-proof" not in response.json()["url"]
    assert response.headers["cache-control"]=="no-store"


def test_signed_attempt_expiration_is_enforced_independently_of_redis(state_store,monkeypatch):
    from itsdangerous.timed import TimestampSigner
    state,proof=_initiate(monkeypatch,state_store)
    now=TimestampSigner.get_timestamp(TimestampSigner("synthetic"))
    monkeypatch.setattr(TimestampSigner,"get_timestamp",lambda self:now+601)
    assert not oauth_state.validate_state(state,proof,Mock())


def test_missing_required_identity_does_not_save_token(meta,callback,monkeypatch):
    client,db=callback
    meta.page={"id":PAGE,"instagram_business_account":{"id":"999"}}
    response=Mock(); response.json.return_value={"access_token":"synthetic-token"}
    monkeypatch.setattr(instagram.httpx,"post",lambda *args,**kwargs:response)
    monkeypatch.setattr(instagram.InstagramClient,"exchange_long_lived_token",lambda *args:{"access_token":"synthetic-long-token"})
    monkeypatch.setattr(instagram,"verify_account",lambda *_:verify_account(meta,"synthetic-long-token"))
    result=client.get("/api/v1/instagram/callback/?code=synthetic&state=synthetic",follow_redirects=False)
    assert result.status_code == 400 and "account_mismatch" in result.text
    db.add.assert_not_called();db.commit.assert_not_called()


def test_connect_page_requires_admin_and_renders_button(callback):
    client, db = callback
    # 1. Unauthenticated request must fail with 401
    unauth = client.get("/api/v1/instagram/connect")
    assert unauth.status_code == 401

    # 2. Authenticated request returns 200 HTML with button and security validation
    from app.core.session_auth import require_admin_session
    client.app.dependency_overrides[require_admin_session] = lambda: "admin-session"
    auth_resp = client.get("/api/v1/instagram/connect")
    assert auth_resp.status_code == 200
    assert "text/html" in auth_resp.headers["content-type"]
    assert "Connect Instagram" in auth_resp.text
    assert "/api/v1/instagram/connect/js" in auth_resp.text
    assert "/api/v1/instagram/connect/css" in auth_resp.text
    assert auth_resp.headers["cache-control"] == "no-store"
    assert auth_resp.headers["referrer-policy"] == "no-referrer"

    # 3. External assets are served with proper MIME types and security (both with and without extension)
    for js_path in ["/api/v1/instagram/connect.js", "/api/v1/instagram/connect/js"]:
        js_resp = client.get(js_path)
        assert js_resp.status_code == 200
        assert "application/javascript" in js_resp.headers["content-type"]
        assert "/api/v1/instagram/auth/url" in js_resp.text
        assert "www.facebook.com" in js_resp.text

    for css_path in ["/api/v1/instagram/connect.css", "/api/v1/instagram/connect/css"]:
        css_resp = client.get(css_path)
        assert css_resp.status_code == 200
        assert "text/css" in css_resp.headers["content-type"]


