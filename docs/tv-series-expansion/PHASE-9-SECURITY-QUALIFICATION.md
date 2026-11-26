# Phase 9 — security qualification

24 October 2026, Asia/Singapore. **Production NO-GO. Read-only production inspection and isolated QA only; no production execution authorization. All existing holds preserved.**

Evidence directory: `ops/tv-series-phase9-20261024/`. PASS is scoped evidence, not permission. BLOCKED requires a missing dependency/approval; NOT TESTED is not a pass.

## Decision

**AUTHENTICATION BLOCKED.** Quarantined authentication/recovery/WebSocket source is unchanged. No rate limit, timeout, session validator, origin check or recovery admission was bypassed to get a PASS. Existing auth-final-recovery-qualification.md remains binding: independent checkpoint durability, acknowledgement-time preservation, old-image enforcement and unexplained historical reset gates are unresolved. No external authority or credentials were supplied/provisioned.

## Tests and their actual boundaries

- **PASS scoped:** 78 PostgreSQL series regressions include ownership/cross-user isolation, private no-store, same-origin/CSRF checks, optimistic revision conflict, independent watchlist/progress retention, expired/revoked/inactive-session denial and missing-authority quarantine. Happy-path fixtures substitute the external recovery-admission boundary; they are not real trusted-authority login acceptance. Existing fixture signing/session checks remain, and separate denial cases retain actual admission behavior.
- **PASS scoped:** 8 WebSocket lifecycle/bounded executor component cases. These qualify synthetic ASGI lifecycle/queue handling, not an independently trusted security authority or live game match.
- **BLOCKED, raw tests retained:** 5 session-query cases fail and 2 multiplayer-auth fixtures error before positive assertions because session issuance raises HTTP 503 under recovery quarantine. Raw selection: 15 tests, 8 passed/5 failed/2 errors, zero skips (`security-component-results.xml`, security-component-tests.log). No rerun with permissive admission was performed. Do not describe these as passing admin, session-persistence or reconnect qualification.
- **PASS actual no-authority startup:** the built QA backend performs ASGI startup/shutdown and returns health 200, TV-OFF 404 and private-OFF 404. Real admission returns user/admin login 503 and WebSocket close 1008; no credentials/session are issued. Positive login/logout/persistence/expiration/admin/WS reconnect through a real trusted provider remain BLOCKED. `backend-startup-results.json` contains only statuses, no token/cookie/secret.

## Public/private separation and global coupling

The backend has separate SERIES_ENABLED and SERIES_ACCOUNT_ENABLED gates; the frontend likewise has VITE_ENABLE_TV and VITE_ENABLE_TV_ACCOUNT. Account admission runs independently and returns private/no-store 404 when disabled. Built-image smoke explicitly enables public TV in its isolated process while account remains OFF: private watchlist still returns 404. Public requests omit credentials; fixture public catalogue APIs operate without a trusted auth authority.

**This does not make the full new backend independently releasable.** Recovery middleware globally protects auth/admin, all WebSockets and requests bearing existing session cookies. Production currently lacks inspected recovery-authority configuration. Replacing its older API with the held full local candidate would deny those existing workflows, even if TV-account flags stay OFF. Production comparison finds changed user_auth/session_auth/auth/games_multiplayer/alembic-env paths plus new security modules, separate from TV. No attempt was made to remove or weaken that gate.

No TV admin-management/publication endpoints are claimed implemented; existing admin APIs are retained and require separate positive qualification. UI role hiding tests are not server authorization evidence. Real multiplayer membership/turn/reconnect qualification is BLOCKED in the positive session fixtures; do not interrupt a production game to work around it.

## Rollback and external requirements

The current production API is an older ungated image; it is not a security-fixed rollback target after a durable-auth cutover. Retaining database tables alone does not stop an older image ignoring them. Prior security-fixed prototype images are conditional retained-reference QA evidence, not approved zero-loss production rollback artifacts. Do not promote the current review image or old API as qualified rollback.

Resolve the independent durable authority, protected current reference, acknowledgement durability, WAL/recovery continuity, old-image enforcement and held source/release controls in the separately authorized authentication workstream. Then rerun actual successful user/admin lifecycle, session expiry, cross-worker/API replacement and HTTP/WS revocation/reconnect against both exact forward/rollback images. Keep private TV flags OFF and do not relax quarantine while those gates are open. No 256/64 capacity test was run.
