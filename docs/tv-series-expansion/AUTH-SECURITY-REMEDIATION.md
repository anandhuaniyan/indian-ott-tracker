# Authentication security remediation

24 October 2026, Asia/Singapore. **Remediation BLOCKED overall; narrowly scoped local startup fix implemented and qualified. Production unchanged. All holds remain.**

## Authorization and quarantine boundary

The current owner request authorizes local investigation, narrow permitted fixes, disposable tests and a new review candidate, while explicitly stating that it does not override existing quarantine restrictions. Phase9.5 blocker R03 directs the separate security workstream and says “do not modify held auth here”; R04 holds the c14/c15 migration prerequisites. AUTH-MIGRATION-COUPLING-RESOLUTION.md and auth-final-recovery-qualification.md retain those unresolved requirements. No independent security release clearance, qualified external provider or authorization to remove those holds was supplied.

This task preserves `app/core/recovery_admission.py`, `recovery_state.py`, `recovery_middleware.py`, `durable_sessions.py`, `revocation_fence.py`, `session_policy.py`, `user_auth.py`, `session_auth.py`, auth/admin/multiplayer handlers, app middleware ordering, existing recovery journals and every historical migration. No runtime security check, deadline, rate limit, cookie setting or test expectation was weakened. The local migration-launch change is outside those runtime files and is expressly within the request's permitted migration-launch evaluation. It does not confer authentication acceptance.

## Confirmed root causes

There are three separate blockers, not one feature-flag defect:

1. Global recovery middleware protects auth/admin, session-cookie HTTP and all WebSockets. Protected requests require a verified external current reference plus matching PostgreSQL/security state. Public TV flags cannot remove this global requirement.
2. The security transition acknowledges after local database/checkpoint operations and witness publication without a qualified independently durable security-history receipt. A local witness/fence/reference rollback can recreate historical acceptance. The known all-reference rollback is unsafe; a different volume is not an independent trust domain.
3. The older production API does not enforce the recovery protocol. A launcher prototype cannot prevent a direct Docker/ingress bypass. An image rollback may preserve tables but ignore their security meaning.

The separate startup defect was real: root Dockerfile ran `alembic upgrade head` on ordinary API startup. Current graph has held c14/c15 ahead of installed c13, with s01 after them. A routine restart could attempt unapproved schema changes regardless of TV flags.

The current complete runtime/data/migration dependency graph is `ops/auth-security-remediation-20261024/dependency-graph.mmd`. It distinguishes the new read-only API preflight from the separate migration job, and traces public/private TV, user/admin/WS validation, bounded session authority, local fence, checkpoint/security fingerprint, external witness and still-required external image enforcement. Unlike the prior graph, it does not show migration execution on the new default API startup. Worker commands and overridden entrypoints remain separately controlled, not silently covered by this guard.

## Exact local fix

- **Dockerfile:** replace the shell CMD that automatically migrates with `CMD ["python", "scripts/backend_entrypoint.py"]`.
- **scripts/backend_entrypoint.py:** read the immutable image's single Alembic head without running migration env; require an explicit PostgreSQL URL; query installed revision in a bounded read-only transaction on a primary; refuse missing/old/unknown/multiple revisions, unavailable database and replica; print a safe reason code and exit78. On an exact match, `exec` the existing Uvicorn host/port/proxy contract. No shell, retry loop, schema creation, migration stamp, auth baseline initialization or recovery release occurs.
- **tests/test_backend_startup_guard.py:** eight offline contract tests including refusal, error redaction, exact Uvicorn invocation and the Docker default CMD.

Patch: `ops/auth-security-remediation-20261024/minimal-launch-remediation.patch`. This is a schema launch guard, **not an authentication recovery or older-image authority**. It does not prove table completeness, stop an out-of-band migration after preflight, protect worker commands, prevent a CMD override or stop a privileged operator from launching an older image. Those remain external release-control responsibilities. No auth runtime durability fix is claimed applied.

## Baseline and candidate

Git HEAD `aa13a7c57ac6a12cb4c4b8bb0d9ea2c782cbc6c1`; extensive pre-existing dirty paths recorded in status-before.txt. Of679 protected existing files, only Dockerfile changed;678 remain byte-identical. All49 migration hashes and reviewed prior reports are unchanged. No destructive Git action occurred.

Frozen Phase9 ZIP SHA256 `f9e15eead1ab69ad77b211e877d10667cedeec4ef25890f5ad72b6ec1b43a92b`; Phase9.5 documentation ZIP `6c3ca5b972793873dca86b67b4b939c8bc2bd4feb12f79b049422935dfd3201f`; both preserved.

New isolated launch-review image: **`sha256:a4be0df5b279cde11d848de31184624e6ec0122982d16ce8c7d50e5ed26022a7`**. Base is frozen full backend `sha256:572c373366abe954ba1f4b69a6ac6e09f1639714ac7f52561c7d5f5138ca85de`. The scoped build adds only the launcher and changes CMD/labels; no frontend rebuild, dependency install, remote pull, auth source change or production Compose update. Image configuration checks preserve Env/Entrypoint/User/WorkingDir/Volumes. This is not a full rebuild of the dirty root context or a production-qualified image. Registry retention/signature approval remains unqualified.

## New test evidence

All evidence is under `ops/auth-security-remediation-20261024/`:

- **8/8 offline launch unit tests PASS**, startup-unit.log. Six refusal subcases within one test remain subcases, not inflated test counts.
- **11/11 real PostgreSQL migration/startup/replacement scenario records PASS**, results.json. Fresh replay, c13/c14/c15 refusal, interrupted transactional DDL, explicit head upgrade, preservation of all fixture rows including user/movie/legacy-TV, destructive-security-downgrade refusal, actual API restart and previous-gated/forward replacement, plus eight concurrent read-only schema preflights.
- **4/4 real PostgreSQL/Redis/two-API service scenario records PASS**, service-lifecycle-results.json: both instances retain actual quarantine, abrupt QA process termination/restart, Redis outage, and PostgreSQL outage/new-start refusal followed by recovery. Health/movie200, private watchlist/progress404, login503 and WebSocket HTTP-upgrade403 were observed. The handshake is refused before acceptance; this is not established-socket revocation evidence.
- **31/31 security contracts PASS on the new candidate;31/31 PASS on previous gated rollback image6e1d…**, security-component-results.json. Contracts include local witness restart/staleness/write-footprint checks and explicitly substituted middleware/provider boundaries. They do not qualify a real independent provider.
- **10/10 local signed image-admission checks PASS**, image-admission-results.json. Production enforcement explicitly false.

Initial failures are retained under initial-harness-failures/: missing copied recovery_protocol module (30passes/1failure), immediate restart probe before readiness (seven completed records before harness failure), copied image manifest key mismatch, and a movie probe aimed at nonexistent `/api/v1/movies` instead of actual `/movies/`. Corrections supplied the existing fixture module, restored original manifest contract, waited for bounded startup readiness, and used the actual source-defined route. No application security assertion was weakened. These diagnosed harness failures do not resolve the older unexplained HTTP reset in the security report.

## What remains blocked

Trusted positive login/logout/session creation, expiry/persistence, account recovery, real user/admin authorization, private TV user isolation and established WebSocket revocation/reconnect across recovery remain **BLOCKED at production qualification**. Prior conditional real-service successes remain retained evidence, not independent durability proof. No repeated permissive fixture run was used to clear the gate. Prior raw security selection8PASS/5FAIL/2ERROR remains as recorded.

Next authorization must explicitly address the held runtime/security boundary if changes to transition/checkpoint/client code are desired. The proposed scope is acknowledgement-time independently verifiable durable receipts bound to checkpoint identity/version/digest, database cluster/timeline/LSN and protected current history; protected monotonic references and key/rate-history recovery; and a non-bypassable external image/ingress control. Supply an approved nonproduction provider and independent WAL/history target with retention, failure-domain and capability evidence. No unknown service, credential, signing key or durability guarantee is invented. Approval alone cannot waive the demonstrated unsafe controls.

## Production preservation

Read-only initial/closing observation22:43:28–22:50:21SGT: seven matching container fingerprints, installed c13a2026dream,88tables,PG16.14, unchanged inspected schema/WAL/configuration. Actual production API168e… and frontend78b0… remain unchanged. No personal rows were read/copied by metadata checks. All task-owned containers were removed; no named volume was created. Evidence/source images remain local. No deployment, migration, reset, credential/configuration change, media operation, hold removal or unrelated workstream change occurred.
