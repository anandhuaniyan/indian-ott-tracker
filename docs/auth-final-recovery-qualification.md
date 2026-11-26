# Final authentication recovery qualification

23 October 2026, Asia/Singapore. **Production NO-GO. No production execution is authorized. All release holds remain in force.**

The local protocol and recovery drills passed within their stated retained-reference assumption. Mandatory independent durability and old-image enforcement requirements did not pass. The historical HTTP reset remains unexplained. A harness matching the expected outcome of an unsafe negative control is not a passing security requirement.

## Requirement decisions

PASS means the specific scoped behavior was demonstrated. UNQUALIFIED means required infrastructure, access, provenance or causality evidence is missing. Neither a local behavioral PASS nor a simulated independent store qualifies real durability. FAIL records demonstrated unsafe behavior or a required guarantee absent from the implemented acknowledgement path.

- **C1 — UNQUALIFIED: Independent checkpoint outside database, backup and application recovery boundaries.** Same-host emulator and volatile controller reference only; no independently protected provider qualified.

- **C2 — UNQUALIFIED: Integrity, freshness and rollback detection in a real independent provider.** Local CAS/identity/tamper/stale-reference tests pass; they do not prove infrastructure independence.

- **C3 — PASS: Total PostgreSQL rollback while trusted reference survives.** Restored older state remained quarantined; stale release denied in results-qualified.json. This is conditional application behavior, not a durability claim.

- **C4 — PASS: Checkpoint loss and unavailability fail closed.** Local reference outage/restart denied HTTP and WebSocket admission; current reference required for reattachment.

- **C5 — PASS: Simultaneous database and local-fence rollback with retained external reference.** Fingerprint/version/nonce mismatch denied admission and stale release.

- **C6 — FAIL: Rollback of every trusted reference preserves security.** Negative control accepted the historical cookie after database, fence, reference, configuration and controller reference were rolled back.

- **W1 — PASS: Isolated physical backup consistency and complete WAL replay.** Actual base backup manifest verification and replay to trusted LSN; results-qualified.json physicalBackup/wal.

- **W2 — PASS: Missing/incomplete WAL fails closed.** PostgreSQL stopped before target; no forced promotion; authentication/recovery release denied.

- **W3 — UNQUALIFIED: Off-host WAL retention and continuously verified production PITR.** No verified off-host destination or retention credentials supplied. Current read-only inspection observed archive_mode=off and no connected WAL senders.

- **W4 — FAIL: Acknowledged security history independently durable before success.** Current acknowledgement path does not require an independently durable WAL/event receipt; fixture archiving occurs after acknowledgement.

- **W5 — UNQUALIFIED: Continuous production recovery-point age at most fifteen minutes.** Synthetic recovery age meets the target in one drill; production continuity/age not verified.

- **I1 — PASS: Gated forward and rollback candidates start closed without trusted configuration.** Both pinned images returned recoveryAllowedWithoutConfiguration=false; startup/quarantine and rollback tested.

- **I2 — FAIL: Older ungated image cannot bypass quarantine under current deployment controls.** Real historical parent accepted a historical cookie with HTTP 200 while the external reference remained QUARANTINED.

- **I3 — PASS: External signed-policy launcher contract rejects retired images.** Local prototype rejected ungated parent, mutable tag, tampered/stale/expired policy and unavailable/closed admission before starting a container.

- **I4 — UNQUALIFIED: Non-bypassable deployment/ingress control and protected policy floor qualified.** Prototype not wired into production; test signing/freshness references are volatile. Direct Docker launch bypasses it; no independent policy durability claim.

- **H1 — UNQUALIFIED: Historical unexplained connection reset reproduced and root cause established.** Serial password/keepalive probes did not reproduce the historical reset. Deliberately injected loopback RST only calibrates diagnostics.

- **H2 — UNQUALIFIED: Confirmed reset-related application defect fixed.** No application defect confirmed; no runtime changes made. Absence of a new reset is not a resolution.

- **V1 — PASS: Checkpoint/admission and existing authentication regressions.** 31 checkpoint/admission and 239 component tests per image; component suite explicitly substitutes the external provider.

- **V2 — PASS: Real user/admin login, logout, replay and password/token lifecycle.** Existing HTTP handlers exercised by full real-service fixture, including single-use reset and superseded-password rejection.

- **V3 — PASS: WebSocket revocation, reconnect and security-fixed rollback.** Revoked socket closed with 1008 and reconnect denied; both gated images enforced current reference. Conditional on retained trusted history.

- **V4 — PASS: Deployed Chess asset and mobile/desktop compatibility.** Unchanged deployed bundle hash, actual move, rollback/reconnect and replay rejection using QA-only dynamic traffic.

- **V5 — PASS: Production drift, holds and data preservation.** Closing inventory/source comparisons and read-only checks recorded; no production modifications or hold removal.

- **V6 — PASS: Task-owned disposable QA cleanup.** No task-owned containers, volumes or networks; pinned images retained for review.

## Checkpoint and recovery evidence

`results-qualified.json` records 138 phase receipts using the previously pinned application images, actual disposable PostgreSQL/Redis, local fence and reference emulator. It exercises logout, password/reset changes, disablement/deletion, session-version/admin revocation, old database/fence/Redis restores, reference loss/rollback, interrupted mutation, undeclared writes, stale configuration, quarantine and explicit reconciliation/release. Account changes without public HTTP endpoints use a synthetic controller. Public registration, verification, forgotten-password/reset and user/admin login/logout use the existing HTTP handlers. No public disable/delete API was invented.

The full rollback negative control remains unsafe: `outsideContractNegativeControl.oldCookieAccepted=true`, `rollbackDetectable=false`. Rolling back every trusted input cannot be detected without a surviving independently protected reference. Separate Docker volumes and the local controller's memory do not provide that reference. No claim of zero-loss authentication recovery or storage independence is made.

Actual physical backup manifest verification and WAL replay succeeded. Backup duration was 2.534 seconds; recovery-point age at the successful synthetic drill was 20.483 seconds. Replay reached the recorded trusted commit LSN. The missing archive test stopped PostgreSQL before its target and did not force promotion. These prove local recovery mechanics; they do not prove off-host retention or continuous production RPO. WAL archival in the fixture occurred after acknowledgement, so it is not synchronous independent preservation of acknowledged security changes.

Read-only production WAL inspection returned transaction_read_only=on, archive_mode=off, fsync=on, synchronous_commit=on, synchronous_standby_configured=False, connected WAL senders=0, synchronous WAL senders=0 and active physical replication slots=0. These are point-in-time observations, not proof that no historical backup exists. No checkpoint client setting was present in the inspected production API environment; only presence booleans were collected.

Required external inputs remain: a named independent checkpoint service, protected monotonic current reference, service identity/TLS trust, read/write capabilities, separate recovery-control credentials, retention/deletion guarantees and audit evidence; an independently retained encrypted physical-backup/WAL destination with continuity and freshness receipts; and synchronous preservation of acknowledged security history. A separate recovery identity needs read/verify access, while the application must not be able to delete history, reset the policy floor or release quarantine. No provider endpoints or secret values were supplied or invented; no production infrastructure was provisioned.

PostgreSQL requires a continuous WAL sequence from the physical base backup for PITR; logical dumps are not a WAL-replay base. [PostgreSQL continuous archiving](https://www.postgresql.org/docs/16/continuous-archiving.html). Asynchronous shipping has a loss window, so local synchronous_commit=on alone does not prove an independently durable recovery point. [PostgreSQL standby documentation](https://www.postgresql.org/docs/16/warm-standby.html#SYNCHRONOUS-REPLICATION).

## Older-image dependency test

The real negative control first acknowledged logout with the gated candidate, restored the old synthetic database and fence, confirmed quarantine with the current candidate, then started the ungated historical parent inside the owner-labelled QA environment. Its authenticated `/api/v1/auth/me` response was **HTTP 200 while the reference was QUARANTINED** (`results-older-image.json`). This demonstrates why application-only enforcement is insufficient. No production container or release control was altered.

`image-admission.cjs` is a disposable external launcher contract using an Ed25519-signed policy, immutable digest allowlist, retained reference/minimum revision, expiration and recovery-admission state. Ten checks passed (`image-admission-results.json`), including refusal before Docker execution and both approved images starting closed without checkpoint configuration. Signing keys/reference state existed only in test process memory and were not persisted or reported.

The dependency must be enforced by the actual deployment/ingress authority, with Docker/cluster permissions and direct API paths preventing alternate launches or access. Its policy floor/current reference must survive recovery independently. The prototype is not installed in production and does not stop a privileged actor using another launch path. It therefore does not qualify I2/I4 or fix all-reference rollback.

## HTTP reset investigation

The new isolated diagnostic used 48 completed requests and 0 recorded transport errors: serial denied/accepted password pairs followed by keepalive intervals around the installed five-second default (4.8, 4.95, 5.0 and 5.05 seconds). HTTP trace records event names, timings and connection-close flags without cookies, passwords or headers. Cgroup CPU/memory/OOM observations and post-probe container state are retained in `results-reset.json`. No authentication deadline, rate limit, hash cost or application resource setting was changed.

The first diagnostic incorrectly expected successful logins after exhausting the existing IP failure budget. `results-rate-limit-expectation.json` preserves the failed expectation: HTTP 429 occurred, not a transport reset; the API was running with no OOM kill or restart. Expected 429 behavior was corrected, and the entire diagnostic ran in a fresh separate QA environment so exhausted counters did not contaminate recovery tests. Rate limits were not disabled, counters were not cleared to make the test pass, and failed transport requests were not retried.

The current diagnostic did not reproduce the historical connection reset. Sampled resource and event evidence cannot retrospectively classify a failure for which original server/resource evidence was not retained. Authentication, resource contention and test infrastructure remain unconfirmed alternatives. No reset-related application defect was established or patched.

A deliberate loopback TCP RST produced the same HTTPX ReadError class using no authentication/database path (`reset-calibration.json`). This calibrates the diagnostic, not the historical root cause. The installed Uvicorn default keepalive is five seconds; that observation does not prove timeout causation. Historical reset resolution remains **UNQUALIFIED**, even after a successful serial run.

## Regression, lifecycle and Chess results

- Forward: 31 passed in 4.99s; 239 passed, 24 warnings in 14.00s.
- Security-fixed rollback: 31 passed in 4.99s; 239 passed, 24 warnings in 13.99s.
- Component regressions retain an explicit test-only provider substitute. Real-service recovery tests supply separate conditional integration evidence. The 24 existing framework deprecation warnings per component run remain.
- Real HTTP user/admin sessions, revocation/replay, current versus superseded passwords and single-use reset tokens passed. WebSocket revocation closed with policy code 1008 and reconnect was refused; both gated candidates preserved security state across replacement/rollback.
- Unchanged deployed Chess bundle matched its pinned asset hash. Mobile 390×844, desktop 1280×900, a real move, rollback/reconnect board preservation and logout replay rejection passed. All game API/WebSocket traffic went to QA; production requests were static GETs only.
- The additive checkpoint migration's four constraints and transaction rollback were exercised in the synthetic database. Its destructive downgrade remains prohibited. No fresh production-backup migration rehearsal is claimed.
- No 256/64 or other capacity qualification was performed. Full-state fingerprinting/global mutation serialization, out-of-band writers, key-retirement history and restored Redis rate-history remain separate unresolved readiness issues from the integration report.

Pinned forward image: `sha256:ceec04ba01c29e6d851e9460f0be8c049aba878a90159eff10fd988d2abc0222`.

Pinned security-fixed rollback image: `sha256:6e1dff5666c3006e983ac41e2c56357772d41f488d8ef157b2222b624c08b31e`.

No images were rebuilt or deployed. Runtime source matched the eight previously pinned file hashes; no application, game/frontend, media, Journey, OTT-correction or Instagram source was changed in this task. New files are this report and `ops/auth-final-recovery-20261023/` QA/controller/evidence artifacts. `changed-file-inventory.json` contains their exact hashes.

## Production preservation and cleanup

Closing production inventory and source checks are in `production-scope.json`, `closing-inventory.json` and `closing-health.json`. All 220 tracked production Python files and 26 Journey files matched their qualified baselines. Existing production container fingerprints matched, with no retained additions/removals. Three API/Redis/PostgreSQL health samples used read-only access. Configuration-presence/WAL inspection returned only non-secret metadata and booleans.

Task-owned QA containers, volumes and networks were removed; label-based checks also cover randomly named test containers (`final-verification.json`). Existing candidate images and evidence are retained. No production deployment, migration, data write, container restart, reset, signing-key/configuration change or game interruption occurred. Chess/Games, OTT corrections, Journey and Instagram holds remain in force; coordination ownership/window is not newly certified.

## Remaining actions and final decision

**NO-GO.** Supply an approved genuinely independent QA recovery authority and off-host WAL target with protected current reference/history, then verify total-loss and restore scenarios against those real failure domains. Add acknowledgement-time durable-history receipts and qualify the actual deployment/ingress policy with a protected policy floor. Preserve detailed per-request server/resource diagnostics until the historical reset is reproduced and explained, or leave that gate unqualified. Complete out-of-band writer/key/rate-history, production-backup migration and operational coordination gates before any separate production decision.

All mandatory security requirements must PASS before GO. No production authorization is requested or inferred. Stop after this report; performance qualification remains blocked by recovery security.
