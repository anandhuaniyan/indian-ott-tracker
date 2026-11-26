"""Checkpoint the existing account handlers before acknowledging security writes.

A single CAS mutation owns the global checkpoint. Partial/uncertain writes leave
PENDING; recovery control is intentionally unavailable to the API process.
"""
from functools import wraps
import hashlib
from fastapi import HTTPException
from app.core import recovery_admission as protocol


def checkpointed(operation):
    def decorate(handler):
        @wraps(handler)
        def invoke(*args, **kwargs):
            payload = kwargs.get('payload')
            changes = {}
            error = []
            def execute():
                token = protocol.mutation_changes.set(changes)
                try:
                    return handler(*args, **kwargs)
                except HTTPException as exc:
                    # Expected validation/rate-limit denials may publish only an
                    # unchanged security snapshot. Never acknowledge partial writes.
                    db = kwargs.get('db')
                    if db is not None:
                        db.rollback()
                    error.append(exc)
                    return None
                finally:
                    protocol.mutation_changes.reset(token)
            def permitted(before, after):
                if error:
                    if before != after:
                        raise RuntimeError('Security mutation failed after a write')
                    return {}
                email = getattr(payload, 'email', None)
                raw = getattr(payload, 'token', None)
                ids = set()
                if email:
                    email = email.strip().casefold()
                    ids |= {key for key, row in after['users'].items() if row['email'].casefold() == email}
                if raw:
                    digest = hashlib.sha256(raw.encode()).hexdigest()
                    ids |= {str(row['user_id']) for row in before['user_auth_tokens'].values() if row['token_hash'] == digest}
                columns = {'login': ['password_hash'], 'verify_email': ['email_verified_at'],
                           'reset_password': ['password_hash', 'auth_session_version']}.get(operation, [])
                allowed = {table: dict(rows) for table, rows in changes.items()}
                for uid in ids:
                    if uid not in before['users']:
                        if operation not in ('register', 'login'):
                            raise RuntimeError('Unexpected account creation')
                        allowed.setdefault('users', {})[uid] = 'row'
                    else:
                        allowed.setdefault('users', {})[uid] = columns
                if operation in ('register', 'verify_email', 'resend_verification', 'forgot_password', 'reset_password'):
                    for key, row in after['user_auth_tokens'].items():
                        if str(row['user_id']) in ids:
                            allowed.setdefault('user_auth_tokens', {})[key] = ('row' if key not in before['user_auth_tokens'] else ['used_at'])
                return allowed
            answer = protocol.transition(execute, permitted)
            if error:
                raise error[0]
            return answer
        return invoke
    return decorate
