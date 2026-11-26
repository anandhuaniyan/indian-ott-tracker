# OTTTracker authentication and live-connection security review

21 October 2026, Asia/Singapore. **Security qualification: GO for review of the bounded local patch and tested reset/recovery design. Production deployment: NO-GO pending explicit approval and operational qualification. Journey: NO-GO, unchanged.**

The prior authentication report/review patch and Journey final-gates report were read. Work remained local and isolated. No production Redis commands, database queries/writes, container lifecycle changes, credential changes, media operations or deployment occurred. Read-only image/container metadata comparisons were used; session data and production request logs were not read. All nine original production container records/configuration fingerprints and all 26 files bound by the Journey final manifest remain unchanged.

## Historical exposure and affected population

Local history proves the conditional user revocation defect exists in `aa13a7c`, dated **30 September 2026 16:34:33 SGT**. The legacy-admin local-state validation/revocation defect exists in `b674bee`, dated **11 September 2026 22:52:05 SGT**. These are source-history dates, not verified first production-deployment dates.

The pinned vulnerable production API container started **16 October 2026 07:36:16 SGT**. Its identity, image, start time, restart count and configuration remain unchanged through this review. This establishes a known vulnerable deployment interval from that start through the current observation. Earlier deployment history is incomplete; do not present either Git date as a proven incident start.

Potentially affected sessions include persisted cookies presented to a process that did not issue them, locally cached sessions during Redis failure, and authenticated WebSockets left open after logout/expiry. HTTP replay still requires possession of a valid signed cookie; this review found a replay opportunity, not evidence that an attacker obtained cookies. Current normal-user cookies have a maximum signed age of **30 days**, legacy-admin cookies **8 hours**; account disablement/version changes, credential changes and actual shared-key deletion can shorten that exposure. Do not extend the full TTL from the time of logout: it runs from original issuance.

**Old WebSockets had no authentication-age bound after acceptance.** A connection established before cookie expiry could continue afterward. Therefore waiting 30 days or eight hours alone is not sufficient; old connections/workers must also be retired.

**Affected session/account counts and specific identities are unknown.** The failed logout left a Redis record indistinguishable from an intentionally active session. No reliable per-session historical logout audit was available in the supplied evidence, and no production session data was inspected. Aggregate active-session counts would not identify the affected subset. Do not claim a zero count, confirmed compromise or a complete exposure history. `exposure-evidence.json` records the facts and unknowns without identifiers or tokens.

## Invalidation decision

Prefer targeted invalidation only if a trustworthy existing audit can correlate a logout to a specific session or account without inference from IP address, timing alone or missing logs. A specific session can then be removed from the shared authority; an affected account's existing session-version mechanism can revoke its sessions. These would be separately approved production writes, not actions performed here. Do not collect or export bearer cookies to establish such an audit.

**Recommended policy with current evidence: a one-time, bounded reset of all pre-cutover normal-user and legacy-admin login sessions.** Use the proposed non-secret `AUTH_SESSION_GENERATION=otttracker-auth-reset-20261021-v1` consistently in every API worker and recovery configuration. The label is a policy version, not a signing secret. Existing missing-generation cookies are classified as `legacy`; a fresh generation rejects them even if their Redis record remains or is restored. New successful logins carry the approved generation and use the existing shared session records, signature protection, lifetimes and cookie security.

This resets login sessions only: no account deletion, password/signing-secret rotation, Redis flush, OTT data/media operation, migration, email-token deletion or room-state reset is proposed. Legitimate users must sign in again; tests confirm their room seats/state remain available for rejoin under the same account. Historical failed logouts cannot be reconstructed retrospectively, so the reset must not be described as individually identifying affected sessions.

Production startup now **requires an explicit generation**; missing/empty/invalid configuration fails closed. Explicit `legacy` exists for compatibility testing but is not the proposed production reset. Never reuse a previous generation or lower it during rollback. Any disaster recovery that restores uncertain session history must advance to another newly approved generation. A reset does not make arbitrary restores of current-generation revoked records safe.

Cutover must quiesce authentication/game admission, retire **all** old workers and their sockets, configure the same approved generation in forward and recovery workers, then reopen admission after checks. A rolling mixture of old and reset-aware workers is not a qualified atomic reset: old code can ignore the generation. Preserve existing operational holds and notify/coordinate active games. No production cutover commands were executed or authorized by this report.

## WebSocket inventory and enforcement

Source and pinned-image AST inventory found exactly one WebSocket endpoint: **`/api/v1/multiplayer/ws/{room_code}`**, declared by `app/api/v1/games_multiplayer.py`. It carries game messages and voice signalling. No separate administrator WebSocket endpoint was found.

The new `SessionWebSocket` guard validates the signed session, current generation, shared Redis record, current account active flag and account session version. It checks again before accepting, after every inbound message and before each outbound JSON message. The same guarded socket is stored in the multiplayer manager, so state broadcasts, error responses and voice signalling cannot bypass the outbound check. Existing origin/path checks, message validation, rate limits, player identity rules and game behavior remain in place.

Idle connections are checked every **one second**. Each validation has a **two-second timeout** and uses a fresh short-lived database session in a worker thread; the event loop and database connection are not held for the connection lifetime. Revocation, expiration, missing/unavailable Redis, failed account checks or validation timeouts close the socket with policy code **1008**, stop subsequent application data/actions and clean up the connection. A revoked reconnect is rejected before acceptance. HTTP login/logout still fail with 503 if shared persistence/revocation cannot complete.

This is bounded asynchronous enforcement, not instantaneous cancellation. Work authorized just before revocation can already be in flight; polling/scheduling/validation latency applies to an idle connection. The isolated Redis-outage socket closed in **1.199 seconds**. This measurement is not a production SLA. Rechecking every message plus idle polling adds Redis/DB load; representative concurrent-game load and connection-pool capacity remain an operational qualification item before rollout.

WebRTC audio is not another backend WebSocket. The existing browser hook closes peer connections when multiplayer disconnects, and voice signalling/configuration are authenticated. Revoking a WebSocket cannot cryptographically recall already transmitted media or independently revoke previously issued TURN credentials/direct peer traffic from a modified client. No stronger media-transport claim is made and no TURN/Cloudflare configuration was changed.

## Exact patch scope

Five runtime files, cumulatively relative to the verified original API:

- `app/core/user_auth.py`: shared-authority HTTP fix plus generation issuance/validation.
- `app/core/session_auth.py`: shared legacy-admin validation/revocation plus generation issuance/validation.
- `app/core/session_policy.py`: explicit, validated generation policy.
- `app/core/websocket_auth.py`: bidirectional/idle connection guard and lifecycle cleanup.
- `app/api/v1/games_multiplayer.py`: fresh account checks and integration of the guarded socket; no game-rule change.

Tests cumulatively include `tests/test_session_persistence.py`, `tests/test_live_session_security.py`, the isolated session-store addition to `tests/conftest.py`, and a three-line fake-validator adaptation in `tests/test_multiplayer_upgrade.py`. Existing unrelated dirty-file changes are excluded. No dependency, schema, frontend, privacy, advertisement, CSP, Nginx, Cloudflare or Journey source change is included.

`incremental-review.patch` contains this continuation's seven-file delta. `security-review.patch` contains the complete nine-file authentication/security change, including the previously approved local HTTP fix. Both reverse-application checks and tracked-file whitespace checks passed. Runtime before-images were compared to the pinned API; pre-existing unrelated source is not silently rebuilt.

## Before/after and regression evidence

All services used synthetic credentials/users, a separate internal Docker network, disposable PostgreSQL/Redis and tmpfs media, with no published ports or production mounts. API startup explicitly invoked Uvicorn, never the image's migration-capable default command. QA containers and networks were removed after each run.

**Before:** `baseline-live-results.json` reproduces the prior two-module HTTP-fix image's remaining live-socket defect. After successful logout, HTTP `/auth/me` returns 401 but the existing socket still answers PING. After signed session expiry, HTTP is 401 while the socket still answers PING. These are expected vulnerable-baseline observations, not security passes. The prior report separately records the two original HTTP failures and their failing regressions.

**After:** `after-results.json`: **177 checks passed**, covering five lifecycle phases, two simultaneous workers, HTTP/storage failure, eight live-socket scenarios, three reset/recovery phases and three observed socket replacements. In particular:

- Normal/legacy-admin and role-based-admin login/authentication remain valid where intended; wrong-password and ordinary-user administrator access remain denied. Cross-worker logout is enforced on both workers.
- Logout closes idle sockets; revoked inbound START_GAME cannot alter the room; revoked recipients receive neither state nor voice broadcasts. Revoked reconnects are denied.
- Signed expiry, Redis-key expiry, account disablement and account version changes close accepted sockets and deny reconnects. A real QA Redis pause closes the accepted socket; HTTP login/logout return 503 and do not claim cookie success. Recovery restores only still-valid sessions.
- A generation reset rejects old user/admin cookies on both workers, including an intentionally restored old revoked fixture record. New logins work, fresh-session logout stays revoked across replacement/rollback, and fresh authenticated users rejoin the preserved room.
- A client on the peer observed its old socket close during actual API replacement. Old-generation reconnect was denied at reset; current-generation reconnect/rejoin worked after subsequent replacement and the distinct recovery-image rollback.

**Regression suite:** `security-tests.log`: **197 passed, 24 deprecation warnings, 11.23 seconds**. The 13 selected test modules cover HTTP authentication, reset/password/authorization protection, live sockets, multiplayer rules, games, room sharing/voice and chess rules/search/results. Tests ran on the built Linux image with network disabled, synthetic configuration, SQLite/in-memory stores and read-only staged tests. No complete-repository, browser/physical-device or production-capacity certification is claimed. `policy-tests.json` adds **8 passing offline plan checks**: approval, generation drift/legacy, old image, stale Redis restore, migration startup and mixed-worker cutover restrictions.

Two early integration harness attempts failed to copy a probe into the read-only container or import it from `/tmp`; those were harness issues. The probe was moved through QA tmpfs with an explicit test import path, and complete lifecycle tests were rerun. Do not treat the initial attempts as passing evidence.

Evidence can be regenerated by the local `baseline-live.cjs`, `after.cjs`, `policy-tests.cjs` and `verify-isolation.cjs` scripts after reviewing their scope. `test-suite/` preserves the exact offline unit inputs. These scripts do not authorize production operations.

## Authentication-fixed rollback decision

Forward image: `sha256:5468cde2c029e6760a01c2e3656a62ba0ff41ef6f8d61b429d822d1c50794a7c`.

Distinct recovery image: `sha256:994df3b74e0fe9d779d58d387edbe430da3abda222e05d2eb6ea0152c4c42dd2`.

The forward image extends the pinned original API; recovery extends the previous HTTP-auth-fixed baseline and overlays all five current security modules. `isolation-proof.json` proves byte-identical security modules and WebSocket inventories in both, unchanged image runtime configuration and preserved base layers. Neither includes the Journey package. The original API and the earlier two-module image are **ineligible recovery targets**: neither enforces the complete reset/live-socket policy.

The qualified rollback changes application image only, retains the exact approved generation, uses direct no-migration Uvicorn startup and preserves Redis, DB and media. Thus application rollback cannot recreate deleted session records or accept old-generation cookies. Under these tested conditions, revoked cookies remain denied. Restoring session snapshots, reverting the generation, using an unqualified image or running old workers violates the design and is explicitly rejected by the proposed plan checks.

`rollback-plan.json` records exact image/command pins, API-only scope and the proposed generation; **explicitProductionApproval is false**. It is a review plan, not an executable production authorization. Before any approved release, independently qualify effective configuration, dependency health, representative load, drain/close behavior, operator recovery access and drift. No database migration is required or applied.

## Decision and approval boundary

The local cookie, reset and authenticated-WebSocket changes pass the scoped security tests. The remaining historical uncertainty is handled by the proposed bounded pre-cutover reset rather than fabricated affected-account claims. **GO for security review of this exact patch/design; NO-GO for production until the reset/cutover/recovery policy is explicitly approved and operational checks pass.**

Journey eligibility, GA4 receipt/settings, human privacy review and its other gates remain unchanged. Do not combine or deploy that package implicitly.

Request approval for the proposed pre-cutover login-session reset and API-only forward/recovery plan, including the interruption/reauthentication impact. A separate explicit production-change approval remains required before deployment, session invalidation, credential/configuration changes or infrastructure actions. Stop here.
