# Authentication investigation and local fix

20 October 2026, Asia/Singapore. **Local authentication qualification passed. Production and Journey deployment remain NO-GO.** This is a separate authentication change, not an amendment to the frozen Journey package. No production deployment, restart, migration, database write, media operation, advertising activation or signing-secret change occurred.

The requested final Journey gates and controlled-release reports were read first. New evidence is in `ops/auth-session-fix-20261020/`. All nine production container records and configuration fingerprints remain unchanged. All 26 files bound by the prior Journey final manifest remain unchanged.

## Confirmed causes

**Legacy administrator session loss:** the original session cookie is signed with `ADMIN_SESSION_SECRET` (falling back to `SECRET_KEY`), the `admin-session` salt, an eight-hour timestamp limit and a credential-version digest of the configured password hash. Redis stores the hashed session identifier with an eight-hour TTL. Original validation nevertheless required a process-local record to decide whether to consult Redis. An API replacement erased that record and rejected a valid signed, unexpired, persisted cookie with 401. Cookie security and signing configuration were not the cause.

**User logout replay:** normal user cookies contain signed user ID, random session ID and account session version, using the `user-session` salt and a 30-day timestamp limit. Redis stores the hashed session ID mapped to user ID/version. Validation could read this record after replacement, but revocation deleted it only when the receiving process had the original local record. After replacement, logout returned 200 and deleted the browser cookie without deleting shared authorization. Replaying a copied cookie returned 200. Existing same-process tests missed this because the issuing process still had its cache entry. Legacy admin logout had the same process-local dependency.

**Related unsafe fallback:** both implementations could trust local session state when Redis failed. One worker could therefore retain authentication after another worker revoked it. Reliable cross-worker revocation requires every worker to consult the same authority and fail closed when it cannot do so.

## Local implementation

Only two runtime files changed:

- `app/core/user_auth.py`: remove process-local issuance/validation fallback; require shared persistence before issuing a session; check Redis on every validation; delete the signed session's shared key on every logout, including on another process. Failed shared revocation returns 503, not false success.
- `app/core/session_auth.py`: validate signed legacy cookies against the shared record without requiring local issuance; remove local fallback; make logout idempotently delete the shared key regardless of issuing process; fail login/logout with 503 when shared storage is unavailable. Malformed signed payloads are rejected without an authentication bypass or a type-error response.

Test changes:

- `tests/test_session_persistence.py`: 19 new parametrized cases covering both reported failures, independent sessions, idempotent cross-process logout, storage failures, signed expiration/tampering, malformed payloads, password protection, credential/signing-secret rotation and missing-record reauthentication.
- `tests/conftest.py`: add an in-memory shared session store for offline tests. Authentication tests now model available shared storage explicitly instead of relying on the removed outage fallback. The pre-existing multiplayer-listener isolation edits in this dirty file were preserved and excluded from the task's review patch.

The exact four-file change is captured in `ops/auth-session-fix-20261020/auth-review.patch`. Supporting scripts, staged image/test files, logs and checksums are confined to that directory, plus this report. Existing application endpoints, authentication response contracts, cookie names, Secure/HttpOnly/SameSite settings, signature salts/secrets, session lifetimes, password hashing, account verification, role checks and account session-version checks are retained. No schema or dependency change was introduced. Compatibility reset hooks remain as no-ops for existing tests; there is no production process-local session authority.

No frontend, game rules, SEO, privacy copy, Journey sources/images/overrides, Nginx or Cloudflare configuration changed. Do not release the entire dirty checkout or treat the shared fixture's unrelated pre-existing diff as part of this patch.

## Before-and-after evidence

The original pinned API image was exercised with synthetic users and secrets, real disposable PostgreSQL and Redis, and tmpfs media on a separate **internal** network with no published ports or production mounts. Direct Uvicorn startup bypassed the image's migration-capable default command.

Fresh original-image reproduction (`before-results.json`):

- Original login succeeds and cookies carry the expected security attributes.
- Existing legacy admin cookie after API replacement: **401**.
- User logout on replacement: **200**; replay of the copied cookie: **200**.
- Replay after another original-image replacement: still **200**.
- Both new targeted regressions fail against the original image (`before-regressions.log`: **2 failed**).

Final fixed-image results (`after-results.json`): **108 recorded checks passed** across six phases, concurrent workers and a Redis outage. Phase order: original issuer → fixed candidate → recovered candidate → fresh fixed container → unpatched legacy rollback compatibility probe → fixed recovery container.

- Original signed legacy admin cookie on the fixed replacement: **200**; unrelated concurrent session remains valid.
- User/admin logout: **200**; copied cookies immediately return **401**.
- Both revoked cookies still return **401** after a new fixed container, the tested legacy rollback with healthy Redis, and fixed recovery.
- Two simultaneous fixed API workers accept an independently issued session, then both reject it after logout through the other worker, for both user and legacy admin sessions.
- Regular users remain denied administrator access (**403**); anonymous authentication requests are **401**; role-based administrator sessions remain authorized; wrong passwords are **401**.
- Valid user/admin cookies continue to carry Secure and HttpOnly; legacy administrator cookies retain SameSite=Strict.
- Multiplayer five-lines room state and authorized WebSocket rejoin survive replacement, recovery and rollback. Revoked user cookies are denied a new WebSocket handshake, including after replacement/rollback. Privacy/cookie renderer responses remain 200.
- With only disposable Redis paused: existing user/admin validation returns **401**, correct-password login returns **503**, and logout returns **503**. No success cookie is issued or deleted. Redis recovery restores still-valid sessions and room rejoin. `/health` remains 200 and must not be mistaken for dependency health.

Final selected security suite on the fixed Linux image: **56 passed, 5 existing deprecation warnings, 4.95 seconds** (`linux-unit-tests.log`). This includes account verification/password reset, support authorization, community ratings, admin endpoints and security core/remediation checks as well as the 19 new cases. Signed user/admin expiration and tamper cases, password checks and secret/credential rotation pass. `git diff --check` passed for changed tracked files.

Initial Windows TestClient runs hung creating an asyncio socketpair, including outside the sandbox. Only this task's exact pytest processes were stopped. Those runs are incomplete and are not counted as passes. Linux tests used a network-disabled container, synthetic configuration, an isolated SQLite database and a read-only test bundle. No complete-repository or frontend rerun is claimed for this two-module backend change.

## Image and scope proof

Original API: `sha256:168e63d6de2c9a927c5ce66610ed2202acc9f5e64fa64bf58c9615588d534562`.

Final local authentication-only image: `sha256:f9c672ea665d40839c0514f019a97ba51f162f1ca55e031d8d28102972670e93`.

`isolation-proof.json` verifies original module bytes match the before snapshots, final image module bytes match the working patch, image configuration is identical, all original layers are preserved, and exactly one COPY layer adds the two session modules. No unrelated dirty source was rebuilt. Disposable API/peer/PostgreSQL/Redis containers and their network were removed; temporary test data was discarded. Local images and evidence remain available for review.

## Compatibility, persistence and rollback limits

**No database migration is required or applied.** Existing Redis key names, signed-cookie format, TTLs and the existing account session-version field are reused. Shared Redis is now required for successful session issuance, validation and revocation. Review its access controls, durability, eviction behavior, availability and monitoring before deployment. Losing the allowlist requires reauthentication; restoring an old Redis snapshot can restore formerly revoked records. Do not restore stale session state as application rollback. A future approved disaster-recovery plan must invalidate affected sessions if session-state history is uncertain.

Correctly signed, unexpired legacy admin cookies with matching credentials and an existing Redis record survive the fix. Missing, expired, revoked, invalidly signed, credential-rotated or formerly process-local-only sessions are rejected with 401 and must use the existing login flow. There is no stateless acceptance fallback. User account disablement and session-version changes continue to deny access.

**Historical failed logouts cannot be repaired retrospectively from Redis alone.** A record left by the old bug is indistinguishable from an intentionally active session. Before a production rollout, approve an explicit handling policy—recommended: coordinated invalidation of pre-fix sessions and reauthentication—rather than silently claim old logout requests have been honored. No production session invalidation or secret rotation was performed here.

**An unpatched API is not an approved general rollback target.** In the tested legacy rollback with healthy Redis, fixed-deleted records stayed rejected, but valid legacy admin cookies again returned 401 as expected. Its old cache/fallback and future logout defects remain. The fixed recovery phase uses the same auth-fixed original application baseline, not a different application version. For a later combined Journey release, retain this auth-fixed baseline (or another independently qualified auth-fixed image) as recovery; keep the authentication repair in both directions. No combined Journey/auth release was created or authorized here. Never execute the inherited Alembic startup or restore DB/media/session snapshots as a shortcut.

A logout cannot cancel a request already authorized before revocation. The existing game transport authenticates a WebSocket at handshake; this patch denies revoked-cookie reconnects but does not terminate an already established socket. Immediate revocation of existing live socket activity remains a separate transport-hardening consideration, not a guarantee made by these cookie tests.

## Updated assessment and approval boundary

**GO for review of the separate local authentication patch and its isolated evidence. NO-GO for production deployment or Journey release.** The two reported cookie/session defects are fixed in the local image and regression-tested. Production is still running the original code; its vulnerabilities are not remotely remediated by this work.

Before production consideration: review the four-file patch, approve the pre-fix session invalidation/reauthentication policy and Redis requirements, prepare an auth-fixed rollback path, decide the live-socket revocation scope, refresh health/drift qualification and coordinate a release window. GA4 receipt/settings, human notice review and the remaining Journey gates are unchanged. Any combined release requires a newly reviewed exact scope and evidence; do not modify the frozen 21-file/two-object package implicitly.

Stop here. **Separate explicit approval is required before any production change**, including deployment, session invalidation, secret rotation, migration or infrastructure operation.
