"""Recovery admission security fingerprint; correctness prototype, not capacity qualified."""
import hashlib,json
from datetime import datetime
from sqlalchemy import create_engine,text
from app.config.settings import settings
from app.core import revocation_fence,session_policy

engine=create_engine(settings.DATABASE_URL,pool_size=2,max_overflow=0,pool_timeout=.5,
    isolation_level='REPEATABLE READ',connect_args={'connect_timeout':1,'options':'-c statement_timeout=500 -c lock_timeout=500 -c synchronous_commit=on'})
def sha(value):return hashlib.sha256(json.dumps(value,sort_keys=True,separators=(',',':'),default=lambda x:x.isoformat() if isinstance(x,datetime) else str(x)).encode()).hexdigest()
def snapshot():
    with engine.connect() as c, c.begin():
        c.execute(text('SET TRANSACTION READ ONLY'))
        if not c.execute(text("SELECT NOT pg_is_in_recovery() AND current_setting('fsync')='on'")).scalar_one():raise RuntimeError("Unverified primary")
        state={}
        for name,key,columns in [
            ('users','id','id,email,password_hash,is_active,role,email_verified_at,auth_session_version'),
            ('user_auth_tokens','id','id,user_id,purpose,token_hash,expires_at,used_at'),
            ('auth_sessions','session_hash','session_hash,kind,generation,identity,issued_at,expires_at,revoked_at')]:
            rows=c.execute(text('SELECT '+columns+' FROM '+name+' ORDER BY '+key)).mappings().all()
            state[name]={str(row[key]):dict(row) for row in rows}
        cp=c.execute(text('SELECT version,nonce,state_digest FROM auth_recovery_checkpoint WHERE id=1')).mappings().first()
        cluster=c.execute(text('SELECT system_identifier::text FROM pg_control_system()')).scalar_one()
    with revocation_fence.connection() as fence:
        state['fence']={row[0]:True for row in fence.execute('SELECT session_hash FROM revoked ORDER BY session_hash')}
    state['config']={'generation':session_policy.SESSION_GENERATION,
        'userKey':sha(settings.SECRET_KEY),'adminKey':sha(settings.ADMIN_SESSION_SECRET or settings.SECRET_KEY),
        'adminCredential':sha(settings.ADMIN_PASSWORD_HASH),'fenceIdentity':revocation_fence._configuration()[1],
        'policy':{key:sha(getattr(settings,key,'')) for key in
                  ('ADMIN_NOTIFICATION_EMAIL','FRONTEND_ORIGINS','SITE_URL','ENVIRONMENT')}}
    return state,dict(cp) if cp else None,cluster
def checkpoint(version,nonce,expected_digest=None):
    state,_,cluster=snapshot();fingerprint=sha(state)
    if expected_digest is not None and fingerprint!=expected_digest:
        raise RuntimeError('Security state changed after validation')
    with engine.begin() as c:
        c.execute(text('INSERT INTO auth_recovery_checkpoint VALUES (1,:v,:n,:d) ON CONFLICT(id) DO UPDATE SET version=:v,nonce=:n,state_digest=:d'),{'v':version,'n':nonce,'d':fingerprint})
    with engine.connect() as c:lsn=c.execute(text('SELECT pg_current_wal_flush_lsn()::text')).scalar_one()
    return {'version':version,'nonce':nonce,'state_digest':fingerprint,'cluster':cluster,'lsn':lsn}
def matches(head):
    state,cp,cluster=snapshot();trusted=head['checkpoint']
    return bool(cp and cluster==trusted['cluster'] and cp=={k:trusted[k] for k in ['version','nonce','state_digest']} and sha(state)==trusted['state_digest'])
def validate_delta(before,after,allowed):
    # Allowed is an exact write footprint, not permission to re-baseline a restore.
    for table in set(before)|set(after):
        for key in set(before.get(table,{}))|set(after.get(table,{})):
            old,new=before.get(table,{}).get(key),after.get(table,{}).get(key)
            if old==new:continue
            if key not in allowed.get(table,{}):raise RuntimeError('Undeclared security change')
            fields=allowed[table][key]
            if fields=='row':continue
            if old is None or new is None:raise RuntimeError('Unexpected row replacement')
            changed={field for field in set(old)|set(new) if old.get(field)!=new.get(field)} if isinstance(old,dict) else {'value'}
            if not changed<=set(fields):raise RuntimeError('Undeclared field change')
