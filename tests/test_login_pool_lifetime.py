"""Login must release request connections without trusting stale account state."""
from datetime import datetime,timezone
import pytest
from fastapi.testclient import TestClient
from app.api.v1 import auth
from app.core.user_auth import hash_password,verify_user_password
from app.database.connection import get_db
from app.main import app
from app.models.community_rating import User

@pytest.fixture
def login_fixture(database):
    user=User(email='pool-lifetime@example.invalid',password_hash=hash_password('Strong-Pool-Password-37!'),email_verified_at=datetime.now(timezone.utc),is_active=True)
    database.add(user);database.commit();database.refresh(user)
    identity=user.id
    def override():yield database
    app.dependency_overrides[get_db]=override
    try:yield TestClient(app),database,user,identity
    finally:app.dependency_overrides.clear()

def login(client):return client.post('/api/v1/auth/login',json={'email':'pool-lifetime@example.invalid','password':'Strong-Pool-Password-37!'})

def test_hash_and_issuance_do_not_hold_request_transaction(login_fixture,monkeypatch):
    client,db,user,identity=login_fixture;verify=auth.verify_user_password;issue=auth.create_user_session;seen=[]
    def checked_verify(*args):
        assert not db.in_transaction();seen.append('verify');return verify(*args)
    def checked_issue(*args):
        assert not db.in_transaction();seen.append('issue');return issue(*args)
    monkeypatch.setattr(auth,'verify_user_password',checked_verify);monkeypatch.setattr(auth,'create_user_session',checked_issue)
    response=login(client);assert response.status_code==200;assert seen==['verify','issue']
    assert 'HttpOnly' in response.headers['set-cookie'];db.refresh(user);assert user.id==identity

@pytest.mark.parametrize('change',['disable','version','password','delete'])
def test_account_changes_during_verification_cannot_issue_session(login_fixture,monkeypatch,change):
    client,db,user,identity=login_fixture;verify=auth.verify_user_password
    def raced_verify(*args):
        assert not db.in_transaction();current=db.get(User,identity)
        if change=='disable':current.is_active=False
        elif change=='version':current.auth_session_version+=1
        elif change=='password':current.password_hash=hash_password('New-Password-Only-37!')
        else:db.delete(current)
        db.commit();return verify(*args)
    monkeypatch.setattr(auth,'verify_user_password',raced_verify)
    response=login(client);assert response.status_code==401;assert 'set-cookie' not in response.headers

def test_rehash_cannot_overwrite_concurrent_password_reset(login_fixture,monkeypatch):
    client,db,user,identity=login_fixture;rehash=auth.hash_password
    from types import SimpleNamespace
    monkeypatch.setattr(auth,'_password_hasher',SimpleNamespace(check_needs_rehash=lambda _:True))
    def raced_hash(password):
        assert not db.in_transaction();current=db.get(User,identity);current.password_hash=hash_password('New-Password-Only-37!');current.auth_session_version+=1;db.commit();return rehash(password)
    monkeypatch.setattr(auth,'hash_password',raced_hash)
    response=login(client);assert response.status_code==401;db.refresh(user);assert verify_user_password(user.password_hash,'New-Password-Only-37!')
