"""Conservative admission until every account mutation has a checkpoint writer.

Public resources remain available. Unknown authentication mutation paths are
blocked. Provider durability and external image admission remain deployment gates.
"""
import asyncio
from app.core import recovery_admission

class RecoveryAdmissionMiddleware:
    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        path = scope.get('path', '')
        cookies = dict(scope.get('headers', [])).get(b'cookie', b'')
        protected = (scope['type'] == 'websocket' or
                     path.startswith(('/api/v1/auth', '/api/v1/admin')) or
                     b'ott_user_session=' in cookies or b'ott_admin_session=' in cookies)
        if scope['type'] in ('http', 'websocket') and protected:
            unintegrated = (scope['type'] == 'http' and
                            scope.get('method') not in ('GET', 'HEAD', 'OPTIONS') and
                            path.startswith('/api/v1/auth') and
                            path not in ('/api/v1/auth/login', '/api/v1/auth/logout',
                                         '/api/v1/admin/login', '/api/v1/admin/logout',
                                         '/api/v1/auth/register', '/api/v1/auth/verify-email',
                                         '/api/v1/auth/resend-verification', '/api/v1/auth/forgot-password',
                                         '/api/v1/auth/reset-password'))
            if unintegrated or not await asyncio.to_thread(recovery_admission.allowed):
                if scope['type'] == 'websocket':
                    await send({'type': 'websocket.close', 'code': 1008})
                else:
                    await send({'type': 'http.response.start', 'status': 503,
                                'headers': [(b'content-type', b'application/json'),
                                            (b'cache-control', b'no-store')]})
                    await send({'type': 'http.response.body',
                                'body': b'{"detail":"Authentication recovery quarantine"}'})
                return
        await self.app(scope, receive, send)
