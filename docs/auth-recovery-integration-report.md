# Authentication recovery integration — 22 October 2026



**Production NO-GO. Development and disposable QA only. No production execution is authorized. Existing release holds remain in force.**



The application now contains a fail-closed recovery gate and checkpointed session/account mutations, rather than relying on the previous monkeypatch bootstrap. The isolated protocol, lifecycle, recovery and Chess compatibility checks passed under a retained trusted-reference assumption. Independent durability, zero-loss off-host recovery and exclusion of older ungated images are **not qualified**. This is not an execution-ready release.



## Reconciled checkpoint — 23 October 2026, Asia/Singapore

**Production NO-GO.** This report incorporates the later qualification results in [auth-final-recovery-qualification.md](C:/Users/anadh/Development/indian-ott-tracker/docs/auth-final-recovery-qualification.md). The implementation below remains the existing local candidate; no second implementation, runtime edit, image rebuild, production action or repeated qualification was introduced by this reconciliation.

Latest confirmed failures supersede any earlier description of these gates as merely unqualified:

- **FAIL — simultaneous rollback of every trusted reference:** the historical cookie was accepted. The same-host witness/controller is not independently durable. No claim of safe all-reference rollback is made.
- **FAIL — acknowledged security history independently durable before success:** the application does not require an independently durable WAL/event receipt before acknowledgement. Same-host archival after acknowledgement does not meet the zero-loss requirement.
- **FAIL — older-image quarantine enforcement:** a real ungated historical parent returned HTTP 200 for a historical cookie while the reference was QUARANTINED. The locally tested signed-policy launcher refused that parent, but no non-bypassable deployment/ingress control or independently protected policy floor is qualified.

Independent checkpoint integrity/freshness/durability, off-host continuous WAL/PITR/RPO and the historical connection-reset cause remain **UNQUALIFIED**. The later 48-request serial diagnostic observed no reset; it did not resolve the historical failure. No application fix for an unconfirmed reset cause is claimed. Account disablement/deletion/role-history recovery tests used controller-enrolled fixtures where corresponding public account-management writers do not exist; privileged SQL and future management writers still require enrollment/enforcement.

Existing verification evidence was reused because runtime hashes and image pins are unchanged: 31 checkpoint/admission tests and 239 component regressions per image, real HTTP lifecycle/recovery and WebSocket checks, additive migration/transaction rollback checks, and deployed Chess mobile/desktop/move/reconnect compatibility. Component tests explicitly substitute the external provider; separate real-service tests prove only conditional recovery behavior. The most recent read-only inspection reported no tracked production drift (220 Python files, 26 Journey files and container fingerprints), and task-owned QA cleanup passed. These are retained point-in-time receipts, not new live inspections performed during this documentation reconciliation. No 256/64 qualification ran.

To continue beyond the emulator, supply an approved **nonproduction** independent checkpoint destination and scoped service access; independently retained physical backup/WAL storage with synchronous security-history preservation; and an external deployment/traffic authority enforcing approved image digests and a protected policy floor. Evidence must establish separate storage/administrative recovery domains, retention/deletion protection, trusted current reference/clock, continuity through every acknowledged security change and a separate controlled quarantine-release identity. Do not provide secret values in reports. No production infrastructure was provisioned or configured. Required application configuration names and the recovery runbook remain below.

This reconciliation changes only this report and `ops/auth-recovery-reconciliation-20261023/` (reconciliation script, original report snapshot, receipt and file inventory). The original snapshot preserves the report content referenced by historical hashes.

All production, Chess/Games, OTT corrections, Journey and Instagram holds remain intact. Stop at local review. No production authorization is requested or inferred.

## Implemented architecture



`app.main` installs ASGI recovery admission. User/admin authentication paths, cookie-bearing authenticated requests and WebSocket handshakes require a live READY checkpoint, matching primary PostgreSQL security state and current revocation-fence evidence. Public requests without authentication cookies remain available. Unknown authentication mutation paths are refused. Existing session validation, including the Chess socket's admission, receive/send and idle watcher, requires the same gate; there is no cached positive authentication verdict or Redis fallback.



Session issuance and logout use READY → CAS PENDING → durable local change → validated security digest/checkpoint → external publication before acknowledgement. Registration, login (including existing rehash/bootstrap behavior), email verification/resend, forgotten-password token issuance and password reset now enroll the existing handlers in that transaction protocol. Existing hashing, same-origin checks, rate-limit calls and authentication deadlines were retained. Expected HTTP validation/rate denials publish only if security state is unchanged; partial or uncertain writes stay PENDING and cannot be acknowledged as successful.



Code review identified and fixed a publication race: checkpoint creation must match the exact digest already validated against the permitted write set. A second, undeclared write between validation and checkpoint creation now leaves admission closed rather than being included in a new checkpoint. A dedicated regression exercises this interleaving.



Fingerprints cover account identity/status/role/password hash/session version/email verification, token hashes/use/expiry, session ledger, local denial fence, current signing/admin credentials, session generation and selected bootstrap/origin/environment policy. The application has no recovery-release capability. Missing configuration, failed authority access, bad identity/protocol/JSON, mismatched state, storage loss and an incomplete transition deny authentication. A detected state mismatch attempts to latch external quarantine. Failed latch access still denies locally.



The client requires HTTPS outside the explicit test environment, verifies the authority identity and rejects redirects to avoid forwarding capability credentials. It uses the existing bounded 4-worker/8-outstanding recovery-check pool and 750-ms caller deadline. PostgreSQL snapshot work remains separately bounded. These are correctness prototypes, not qualified production throughput settings.



## Protected-checkpoint durability evidence and limits



QA used a separately retained, fsynced SQLite reference emulator with CAS sequence numbers, immutable publication records, separate read/write/control capabilities and restart admission closed until a controller supplied its retained current reference. A stale journal while the newer reference remains available is rejected. Account/security history is fingerprinted; replayable history resides in PostgreSQL base backups and WAL. The digest alone cannot reconstruct lost password changes or deletions.



All QA PostgreSQL, Redis, fence, reference volumes and controller memory share one Docker host. A separate volume is **not** independent infrastructure. The tested controller reference is not a qualified durable external monotonic reference. No production provider, off-host checkpoint store, retained-WAL authority or cloud resources were provisioned.



The explicit negative control rolled back PostgreSQL, local fence, reference journal, configuration and controller reference together. It accepted the historical cookie (HTTP 200). This is an unsafe, outside-contract result and a production security blocker, not a passing revocation check. No code can detect rollback of all trusted inputs without an independently protected surviving reference.



External reference downtime/corruption must block authentication. A checkpoint older than current database security state cannot be adopted as a new baseline; a database behind the checkpoint also stays quarantined. New cluster identities or lost WAL require operator reconciliation against trusted evidence, never automatic bootstrap, empty fence creation or automatic release. A restart of the authority is deliberately unarmed in the emulator.



## Exact runtime and migration files



- `app/main.py`.

- `app/core/durable_sessions.py`.

- `app/core/recovery_state.py`.

- `app/core/recovery_admission.py`.

- `app/core/recovery_middleware.py`.

- `app/core/recovery_mutations.py`.

- `app/api/v1/auth.py`.

- `alembic/versions/c15a2026auth_recovery_checkpoint.py`.



`integration.patch` is incremental against this operation's opening snapshots. Those snapshots matched both pinned parent images for all three existing modified files. New QA tests, harnesses, before/after receipts, build contexts and evidence are confined to `ops/auth-recovery-integration-20261022/`; this report is the only new documentation file outside that directory. `changed-file-inventory.json` records exact hashes. No game, frontend, WebSocket protocol, movie/OTT, media or Journey source was edited. No separate session-refresh route was found; current validation and new session issuance both use the gate.



Local forward candidate: `sha256:ceec04ba01c29e6d851e9460f0be8c049aba878a90159eff10fd988d2abc0222`.



Local security-fixed rollback candidate: `sha256:6e1dff5666c3006e983ac41e2c56357772d41f488d8ef157b2222b624c08b31e`.



Both preserve their respective pinned parent image configuration. `final-verification.json` confirms all eight runtime/migration files in each image match the local tested source. The local candidate images/build cache are retained for review; they were not pushed or deployed.



## Recovery test outcomes



The final run recorded 138 phase receipts. See `results-qualified.json` for exact expected/observed booleans, synthetic fixtures and stage order.



1. Normal user login/logout: accepted legitimate credentials; acknowledged logout rejected replay with HTTP 401 and denied socket reconnect.

2. Revoked cookie after stale database restore: authentication stayed quarantined; release against the old security checkpoint was refused.

3. Password change and reset followed by old database restoration: controller-enrolled security changes were retained by the trusted checkpoint; old restores stayed quarantined. Separately, the real HTTP reset endpoint rejected the prior cookie/password, accepted the replacement password and rejected token reuse.

4. Disablement, deletion, user session-version and administrator role changes: stale restores denied admission. These are controller-driven mutations because no corresponding account-management HTTP writers were found in the inspected application. Raw SQL/maintenance writers are not automatically enrolled.

5. Complete PITR: actual physical base backup, manifest verification and WAL replay to named targets; replay LSN reached the trusted commit. Reconciled post-logout recovery preserved revocation and a valid unrelated session.

6. Incomplete WAL: PostgreSQL stopped before the configured target; no forced promotion; application admission/release remained denied.

7. Stale Redis RDB: historical keys were physically resurrected, but did not become authentication evidence or revive revoked sessions.

8. External reference unavailable/restarted: HTTP and reconnect admission denied; restart required the controller's current reference.

9. Stale reference journal: rejected while the retained current reference remained available; stale attachment refused. Malformed/corrupt responses are covered by runtime unit negatives.

10. PostgreSQL plus local-fence rollback: retained external reference detected the mismatch. Rollback of every trusted reference was deliberately unsafe as described above.

11. Quarantine: user/admin login, existing cookies, reset, logout acknowledgement and socket establishment denied.

12. Application rollback: both newly gated forward/rollback candidates retained revocation and current account security state. Bare older parent/production images are not approved rollback targets.

13. WebSocket revocation: existing authenticated socket closed with policy code 1008; observed closure 2.001 seconds after the probe began waiting. Reconnect denied. The existing watcher/deadlines were retained; no instantaneous revocation claim is made.

14. Explicit release: only exact reconciled state matching the retained trusted checkpoint was released. Stale/mismatched state, invalidated publication tickets and out-of-bound recovery-point times were refused.



The public HTTP lifecycle also exercised registration, verification, registered login, forgotten-password token issuance, administrator login/logout and replay denial. Single-use tokens and existing rate limiting remained enabled; the wrong-password probe observed HTTP 429. Email delivery to a real provider was not qualified.



Physical synthetic backup duration: 7.116 seconds. Verified recovery-point age at the successful recovery: 19.807 seconds, below the preferred five minutes and maximum fifteen minutes in that experiment. This is not continuous production RPO evidence. WAL was archived after acknowledgement in the fixture; synchronous independently durable WAL retention at acknowledgement was **not** demonstrated.



## Regression, migration and Chess evidence



- Checkpoint contract/runtime suite: 31 passed in 5.04s forward; 31 passed in 5.04s rollback.

- Existing authentication/security/game component suite: 239 passed, 24 warnings in 15.35s forward; 239 passed, 24 warnings in 14.78s rollback. Existing 24 framework deprecation warnings per image remain. An explicit test-only checkpoint substitute isolates those component tests; they do not prove real provider integration. The real-service recovery suite supplies that separate conditional evidence.

- Real unchanged deployed Chess assets: hash matched the qualified deployed bundle; 390×844 mobile and 1280×900 desktop boards; real e2–e4 move; fixed-image rollback/reconnect retained the board; logout replay denied; no page JavaScript errors. All game API/WebSocket traffic was routed to disposable QA. Production traffic consisted only of public static GET requests.

- Real c15 migration executed on fresh disposable PostgreSQL. Four CHECK constraints verified, singleton primary key created, no initial trusted row manufactured, and transactional DDL rollback removed the provisional schema/table. Destructive downgrade explicitly refused. The full lifecycle ran with the migrated checkpoint table.

- No 256/64 or other performance qualification was run. No capacity, latency or full production load guarantee is inferred from these tests.



Initial failed receipts remain: the probe originally expected AssertionError instead of the newly hardened RuntimeError for an undeclared write, and the browser proxy could not be reached on an internal-only Docker network. The corrected harness recognizes the rejection and uses a separate labelled QA bridge for loopback browser access. These failures were retained, not counted as passing runs. Pre-publication-binding receipts are also retained and are superseded by the final candidates. A later full recovery attempt encountered HTTP connection reset by peer during the password probe while other owned functional QA was active. The cause was not captured before cleanup and remains unconfirmed; `results-connection-reset.json` retains the failure. A subsequent serial run does not establish a root cause or prove concurrent capacity.



## Migration and rollback requirements



Migration `c15a2026auth` follows the existing, still-undeployed `c14a2026auth` session ledger migration. It adds only the singleton checkpoint table, with positive version, nonce length and lowercase SHA-256 format constraints; no backfill or mutation of existing user/movie/game/donation/media records occurs in its upgrade. Its single-row primary key supplies the required lookup index; another index is unnecessary. Production currently remains at `c13a2026dream`, without the session table.



An image rollback must retain PostgreSQL security tables, external current head/history and local denial evidence, and use only a qualified gated image with the same security policy. Downgrading or deleting either security table is prohibited. A failed migration transaction can roll back its uncommitted DDL in isolation; committed security-history deletion is not a supported rollback. Fresh production-backup migration rehearsal and least-privilege access to cluster identity still require qualification before any cutover.



Historical pre-cutover cookies require the separately approved-in-principle generation/reset policy and user reauthentication, but no reset was executed. A reset by itself cannot repair superseded passwords or disabled/deleted accounts in an old backup; trusted recovery history must first establish current account state.



## Required external infrastructure and recovery runbook



Application configuration required for this candidate: `AUTH_RECOVERY_URL` (HTTPS outside test), `AUTH_RECOVERY_ID` (pinned provider identity), `AUTH_RECOVERY_READ` and `AUTH_RECOVERY_WRITE` (separate protected capabilities). No recovery control capability is accepted by the application. Existing `DATABASE_URL`, `AUTH_SESSION_GENERATION`, `AUTH_REVOCATION_FENCE_PATH` and `AUTH_REVOCATION_FENCE_ID` remain required. The database checkpoint must match the protected current reference; missing configuration or an empty checkpoint does not enable authentication. `QA_WITNESS_*` settings belong exclusively to the disposable emulator/controller, not a production integration. A production provider/backend and its independently protected retention/identity policy still need selection and qualification.



Before provisioning or production approval, define and qualify:



1. A strongly durable, linearizable CAS checkpoint service in a genuinely separate administrative/storage recovery domain, with an independently protected monotonic latest reference. Restoring the service itself must not overwrite that reference. Prove failure-domain separation, retention/deletion controls and tamper/rollback detection, rather than naming a second volume.

2. Encrypted, independently retained physical backups and continuous WAL with verified timeline/segment continuity. Gate security acknowledgements on independently durable security history (for example, a qualified synchronous durable standby or independently durable event/WAL receipts), not only local commit and later segment archiving. Current code does not enforce such an off-host durability receipt.

3. TLS/service identity, protected read/write capabilities, separate offline/operator recovery-control credentials, audited recovery actions and trusted time. No recovery-control secret should be installed in API instances.

4. External deployment/traffic admission that rejects every ungated/retired image and unapproved security configuration. The Python gate cannot constrain an older image that lacks it. No such production control was installed or qualified here.

5. An exhaustive inventory/enrollment of all account/security writers, including future disable/delete/admin-management tools and privileged SQL. Database permissions and operational controls must prevent untracked writes. The full-state digest detects mismatches during later checks but is not a database write firewall.

6. A replay/reconciliation procedure for retired generations/keys and security-policy history. The implementation binds current configuration fingerprints; it does not implement a complete independently durable key-retirement registry.

7. Durable rate-limit history or a qualified quarantine covering the complete relevant rate window after a stale Redis restore. Existing rate-limit enforcement was not disabled, but historical counters in a lost Redis snapshot are not made durable by this checkpoint.



Recovery procedure for later approval:



- Keep external authentication admission closed; retain current independently trusted head, image policy and security history. Do not attach a reference taken from the same restored backup.

- Verify physical backup manifest, cluster/timeline and unbroken WAL through every acknowledged security transition. Restore only into an isolated target first. Incomplete evidence means continued quarantine.

- Reconcile account passwords, resets, status/deletion, admin access, generations/keys, sessions and local denial evidence against trusted history. Do not refresh the external head from whatever database happens to start.

- Verify matching nonce/version/digest, approved configuration/image and recovered durable LSN. Establish recovery-point age ≤900 seconds (preferred ≤300); clocks and receipts must be trusted.

- Using a separate controlled recovery identity, explicitly release only that verified state. API capability cannot release. Recheck revoked cookies, superseded passwords, disabled/deleted accounts and WebSocket reconnect before admitting users.

- On any failure keep quarantine. Roll back only to the qualified gated candidate while retaining current security state. Never restore older security history merely to make an old image start.



PostgreSQL documentation requires a continuous WAL sequence for PITR; logical dumps are not a WAL-replay base backup. [PostgreSQL 16 continuous archiving](https://www.postgresql.org/docs/16/continuous-archiving.html). Asynchronous log shipping has a data-loss window, so periodic archiving alone cannot prove zero-loss security acknowledgement. [PostgreSQL 16 standby documentation](https://www.postgresql.org/docs/16/warm-standby.html#SYNCHRONOUS-REPLICATION).



## Read-only production verification and cleanup



Closing production inventory matched the previous qualification checkpoint: 52 containers, no retained additions/removals or changed tracked fingerprints. A transient unrelated container appeared in an earlier sample and disappeared before metadata inspection; it was not interacted with, stopped or treated as proof of deployment ownership.



All 220 tracked production Python source hashes matched; all 26 frozen Journey files matched. Three closing health samples returned API 200, PostgreSQL transaction_read_only=on and Redis PING success. PostgreSQL fsync/synchronous_commit remain on, archive_mode remains off and wal_level replica. Nothing was configured to enable production PITR. This is point-in-time read-only evidence, not verification of external maintenance ownership.



No task-owned QA containers, networks or volumes remain (`final-verification.json`). Candidate images and evidence/build contexts are retained locally. No production database writes/migrations, session reset, restart, deployment, signing-key/configuration changes, media changes, advertisement activation or game interruption occurred. Coordination file hash remained unchanged; owners/window/workstream acknowledgements remain unresolved and all existing holds remain in force.



## Remaining blockers and decision



**NO-GO for production.** The isolated integration passed conditional correctness tests, but the following mandatory guarantees remain absent:



- Independently durable latest checkpoint/reference and tamper/rollback-protected security history.

- Synchronous off-host preservation of acknowledged security updates; continuously verified production RPO/PITR.

- External admission preventing older ungated images from bypassing quarantine.

- Complete out-of-band writer, key-retirement, recovery-control/clock and Redis rate-history qualification.

- Production-backup migration rehearsal and restricted cluster-identity privileges.

- Capacity qualification of full-state fingerprinting and globally serialized security mutations; login failures also require checkpoint publications. Prior 256/64 failures are not resolved or retested here.

- Investigation of the unexplained HTTP connection reset under overlapping functional QA; do not infer a root cause from a later serial pass.

- Confirmed cutover/rollback owners, workstream acknowledgements and maintenance window.



No production authorization is requested or inferred. Stop at local review; any later provisioning or production change needs its own explicit scope and authorization.

