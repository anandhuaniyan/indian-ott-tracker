"""Fail-closed recovery protocol. Provider independence requires external qualification."""
import json,os,uuid
from contextvars import ContextVar
mutation_changes=ContextVar("auth_recovery_mutation",default=None)
from concurrent.futures import ThreadPoolExecutor
from threading import BoundedSemaphore
from urllib.request import Request,build_opener,HTTPRedirectHandler

class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self,*args,**kwargs):
        raise RuntimeError("Recovery authority redirects are prohibited")

def urlopen(request,timeout):
    return build_opener(NoRedirect).open(request,timeout=timeout)
from fastapi import HTTPException
from app.core import recovery_state as state

pool=ThreadPoolExecutor(max_workers=4,thread_name_prefix='auth-recovery');slots=BoundedSemaphore(8)
def witness(action='head',value=None,control=False):
    from urllib.parse import urlsplit
    from app.config.settings import settings
    address=os.environ['AUTH_RECOVERY_URL']
    parsed=urlsplit(address)
    if parsed.username or parsed.password or parsed.query or parsed.fragment:
        raise RuntimeError('Invalid recovery authority URL')
    if parsed.scheme!='https' and settings.ENVIRONMENT!='test':
        raise RuntimeError('Recovery authority requires TLS')
    if control:raise RuntimeError('Recovery control is not available to the application')
    role='READ' if action=='head' else 'WRITE'
    request=Request(os.environ['AUTH_RECOVERY_URL']+'/'+action,
        data=json.dumps(value).encode() if value is not None else None,
        headers={'Content-Type':'application/json','X-QA-Capability':os.environ['AUTH_RECOVERY_'+role]})
    with urlopen(request,timeout=.3) as response:head=json.load(response)
    if head.get('protocol')!='auth-dr-poc/v1':raise RuntimeError('Recovery protocol mismatch')
    if head.get('identity')!=os.environ['AUTH_RECOVERY_ID']:raise RuntimeError('Recovery authority identity mismatch')
    return head
def _allowed():
    head=witness()
    if head['mode']!='READY':return False
    try:verified=state.matches(head)
    except Exception:verified=False
    if not verified:
        try:witness('trip',{'serial':head['serial']})
        except Exception:pass
        return False
    return witness()==head
def allowed():
    if not slots.acquire(False):return False
    try:future=pool.submit(_allowed)
    except Exception:slots.release();return False
    future.add_done_callback(lambda _:slots.release())
    try:return bool(future.result(timeout=.75))
    except Exception:future.cancel();return False
def _require_transition_response(value, previous, mode, checkpoint):
    valid = (isinstance(value, dict) and
             value.get('protocol') == previous.get('protocol') and
             value.get('identity') == previous.get('identity') and
             type(value.get('serial')) is int and
             value['serial'] == previous['serial'] + 1 and
             value.get('mode') == mode and
             value.get('checkpoint') == checkpoint)
    if mode == 'PENDING':
        ticket = value.get('ticket') if isinstance(value, dict) else None
        valid = valid and isinstance(ticket, str) and len(ticket) == 32 and all(
            char in '0123456789abcdef' for char in ticket)
    else:
        valid = valid and 'ticket' not in value
    if not valid:
        raise HTTPException(503, 'Authentication recovery quarantine')

def transition(operation,allowed_changes,interrupt=None):
    if not allowed():raise HTTPException(503,'Authentication recovery quarantine')
    before,_,_=state.snapshot();head=witness()
    if state.sha(before)!=head['checkpoint']['state_digest']:raise HTTPException(503,'Authentication recovery quarantine')
    pending=witness('prepare',{'serial':head['serial']})
    _require_transition_response(pending, head, 'PENDING', head['checkpoint'])
    if interrupt=='prepared':raise RuntimeError('QA interruption')
    answer=operation()
    if interrupt=='database-committed':raise RuntimeError('QA interruption')
    after,_,_=state.snapshot()
    permitted=allowed_changes(before,after) if callable(allowed_changes) else allowed_changes
    state.validate_delta(before,after,permitted)
    cp=state.checkpoint(head['checkpoint']['version']+1,uuid.uuid4().hex,expected_digest=state.sha(after))
    if interrupt=='checkpoint-committed':raise RuntimeError('QA interruption')
    published=witness('publish',{'serial':pending['serial'],'ticket':pending['ticket'],'checkpoint':cp})
    _require_transition_response(published, pending, 'READY', cp)
    return answer