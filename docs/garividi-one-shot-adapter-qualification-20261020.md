# Garividi one-shot production adapter — isolated qualification

Completed October20,2026, approximately11:51SGT. Reviewed the stopped execution-path report, atomic qualification and original candidate investigation.

**GO: local adapter and transaction qualification. NO-GO for production execution under this preparation-only authorization.** A separately approved final operation policy, fresh production preflight/backup and suitable restricted credential remain mandatory. No production adapter, worker deployment, database change, job or invocation occurred.

## Fixed architecture

adapter.py exposes one CLI accepting only policy/approval/hash, secret/evidence and durable-journal file paths. Movie49219, TMDB1555847, language te and IMDb tt37645628 are constants. No alternate target, SQL, task, callback or metadata-update parameter exists.

The bundle contains the corrected atomic.py copied byte-for-byte from the qualified app/services/manual_discovery_pilot.py (SHA4b4c1115b100363572df6770247fbd927ce76ef748a5e4a8ca567a593781bcd4). The adapter validates the human-pinned manifest, all bundle hashes, exact policy hash, exact independent approval hash and matching operation ID/scope/image. It rehashes atomic.py bytes immediately before compiling and executing those bytes as a separate module, avoiding the old image module and cached .pyc substitution. Dependencies come from the immutable existing image80a60d48...; no image rebuild is needed.

Admission requires a canonical unique UUID, independent approval with max_attempts1, a bounded timezone-aware window, live-clock admission and commit deadlines, exact DB host/port/database/user, fixed target/evidence and journal binding. No clock override or automatic retry is exposed. Before a DB connection is opened, an exclusive O_EXCL/fsynced claim is created in the approved durable journal. Every admitted attempt remains consumed after COMPLETE, STOPPED, UNKNOWN or process interruption. Its claim is never deleted/reopened; missing result files cannot authorize replay. Invalid/unapproved admission is rejected before opening a production attempt. The adapter itself has no retry or scheduler path.

A separate result file stores only operation UUID, status/reason category, timestamps, counts and successful identity/audit IDs. No raw SQL errors, credentials or provider payloads are written. A post-commit result-journal failure is UNKNOWN, not a claimed rollback.

The SQL firewall applies to every connection on the adapter's engine. It rejects UPDATE, DELETE, DDL, unknown SQL, reads of unrelated movie rows, broad movie batches, unrelated audit reads and inserts outside the exact identity/success-audit pair. It permits only the fixed target, required IMDb-owner-index checks, approved run audit, bounded transaction settings and existing reconciliation advisory/table locks. Required ownership-index reads can return another owner's ID when detecting a conflict; this is not access to that movie's metadata. It counts the two inserts and checks exact values, empty metadata changes, COMPLETE audit, no pending mutations, normalized final ownership and live deadline before COMMIT. It also rejects existing mappings, target identity drift and pre-existing audit records before calling the qualified core.

The corrected core flushes the identity and success audit in ONE PostgreSQL transaction and commits once. It never writes a separate HELD/FAILED audit on failure. The shared reconciliation lock and external-ID table/row locks remain intact. No existing scheduled audit service was changed.

## Final qualification results

Commands: `python ops/garividi-one-shot-20261020/qualify.py` and `python ops/garividi-one-shot-20261020/independence.py`.

- Existing **20 real PostgreSQL transaction tests passed** (11.10s).
- **43 new adapter tests passed twice** (33.50s and25.62s), zero failures, setup errors or skips.
- Existing **24 discovery regression tests passed** (1.43s), unmodified.
- An additional standalone CLI check **passed** (2.09s) with the image's original old service untouched and NO app-source overlay.
- Thus87 distinct pytest cases passed in the main qualification; the43 adapter cases were repeated, with one further independent CLI recheck. Prior387 worker regression qualification remains historical evidence for the unchanged atomic core, not a fresh387-test run here.

The new tests cover independent/missing/wrong approval; wrong operation/policy/manifest/target/image; early/expired admission; source/evidence/journal tampering; wrong or stale evidence; privileged credentials; live-broker rejection; existing/different/normalized IMDb conflicts; both insert failures; final pre-commit failure; actual competing invocation; concurrent audit uniqueness; terminated backends before identity/audit; failed rollback after identity insertion/audit attempt with invalidation; lost commit acknowledgement; post-commit journal failure; forbidden read/write scopes; repeated invocation; standalone credential-file loading; and a substituted unchecked-hash bytecode cache.

All confirmed pre-commit failure cases have **0 committed inserts,0 updates,0 deletes**, including no failure audit. Success has **2 inserts,0 updates,0 deletes**. Triggers on all87 application tables count committed mutation rows. The competing-audit test deliberately retains only the independent competing writer's audit; the pilot contributes zero changes and does not overwrite it.

A lost COMMIT acknowledgement deliberately demonstrates **UNKNOWN** with the pair already committed, followed by replay rejection. PostgreSQL atomicity guarantees the pair or neither; a network acknowledgement cannot guarantee which. No automatic retry, compensating deletion or independent failure audit occurs. Read-only reconciliation of the exact audit UUID and identity is required after UNKNOWN. Sequence allocation can leave ordinary ID gaps after rollback; no sequence reset is attempted.

## Restored-database end-to-end evidence

The existing20 tests created the disposable87-table PostgreSQL schema. A synthetic baseline with nonempty protected movie credits, image/poster metadata, rating, OTT evidence and OTT availability was backed up in pg_dump custom format. The QA database was then dropped/recreated and restored using pg_restore --exit-on-error. Adapter tests ran against this restored database, using isolated fixtures with protected graph data and an unrelated audit sentinel.

All87 table hashes before and after restoration matched. Baseline protected counts were one each for movie_credits, movie_images, movie_ratings, ott_evidence and ott_availability. Success comparisons permit changes ONLY in external_ids and operation_states; all85 other table hashes match. Metadata and relationships stay unchanged on failure. New/old run replay cannot duplicate the identity or audit.

Backup: `ops/garividi-one-shot-20261020/restored-e2e-baseline.dump`, 397119bytes, SHA256 `946cf9a7f83edc37a11f4672988fbc3e9506572e6aa6bd06307a61b9e2a74f9c`. Restore exit0. Full hashes/counts are in restore-evidence.json. **This is a synthetic isolated backup, not a production backup.** No private user data or production record was restored or copied by this task.

All QA containers had unique garividi-adapter-qa/garividi-independence-qa names, an internal network, no published ports, no production volumes/credentials and project label ott-isolated-qa. All created QA containers and networks were removed. SQL role creation/grants occurred ONLY inside those disposable databases. qa-commands.jsonl retains commands/exits/stdout/stderr for orchestration; image inspection output is reduced to image IDs so full image configuration is not retained. Intermediate successful suites were rerun as hardening/tests were added. One local text-edit utility initially hit Windows cp1252 decoding and was rerun with explicit UTF-8; no application or test execution was affected by that utility error.

## Independence from the running worker

The final standalone CLI demonstration used the exact existing worker image without mounting over /app/app/services/manual_discovery_pilot.py. Its original normalized-source hash remained147ea7ec58bf0756d13881de0812b9211d1bb0c4c14b9c068616514727030a57. The adapter still committed exactly the approved pair using its separately bundled corrected source. Evidence: independence-evidence.json and unmodified-image-cli.txt. This proves no replacement of the existing worker/API/frontend/beat or image rebuild is required for this design.

This task did not inspect current production containers or query production databases: its authorization was local-only. It does not claim a newly refreshed live health or ownership result. No hold messages/releases, production Docker exec, jobs, discovery flags, consumers, startup hooks, migrations, Cloudflare changes or existing-service modifications occurred. Both recorded production holds were left in place.

## Proposed future execution method and privileges

See EXECUTION-DESIGN.md for the exact design. A future explicitly authorized manual invocation would create ONE new disposable container from image sha256:80a60d48ec71610c4ee2bfa266b9759638a3a4efaff4309dc5968a4af979ca96, with the frozen bundle and approved inputs read-only, a dedicated durable /journal mount, small /tmp tmpfs, dummy unreachable Redis URL and a read-only DB secret file. No Docker socket, media volume, existing container modification, exposed port, Compose action, scheduled startup or Celery consumer is needed. The secret is loaded inside the process rather than placed in Docker Config.Env or command arguments.

Production constraints must include non-root execution, dropped capabilities, no-new-privileges, explicit resource limits and independently verified DB network/endpoint. **The final standalone CLI also passed as UID65534:65534 with all capabilities dropped, no-new-privileges, read-only root, PID limit64,512MiB memory and one CPU.** Actual production-network identity, secret/journal mount permissions and endpoint/account still require fresh preflight and a reviewed exact launch command; no production launch was attempted.

The test account was a nonsuperuser without CREATEDB/CREATEROLE/REPLICATION/BYPASSRLS. It had SELECT on movies/external_ids/operation_states, INSERT on external_ids/operation_states, sequence USAGE/SELECT, column UPDATE(id) on movies for FOR UPDATE, and table UPDATE on external_ids because the inherited SHARE ROW EXCLUSIVE lock requires it. The firewall denies all UPDATE/DELETE SQL despite that PostgreSQL lock privilege. No other table write grant was required. Production must use a suitably restricted account, not silently reuse privileged worker credentials; the adapter rejects dangerous role flags.

**Residual privilege limit:** role flags and SQL guards are checked, but complete inherited/public ACLs, security-definer routines, production triggers and DB row-level access are not automatically certified. The account's external_ids UPDATE capability exists outside this fixed adapter; this must be accepted after DBA/security review or replaced through a separately qualified narrower privilege mechanism. The SQL guard enforces the adapter's fixed-row access; it is not a claim that the DB role alone has row-level security. No production grant/provisioning is authorized or performed here. If no suitable account exists, that provisioning requires separate authorization beyond the two-insert pilot.

## Draft identity and non-executability

Draft operation ID: `0ec27293-cf07-4abf-8cb9-b93adfdf3b53`.

Runtime manifest SHA256: `28466fbbb290aac5e7d6ce2d4edd68457a2c64c0e58394c17a4cdee4a2bb270b`.

Draft policy SHA256: `44ba2a8a91ef73b0217cae90fdd7421c57d0142850707670aa59cfc18a70caa5`.

This draft is DRAFT_NOT_AUTHORIZED. Its admission/commit/end times, DB host/user and evidence hash are null; no approval file, live production credential, invocation claim or scheduled operation exists. It is NOT a policy to approve for immediate execution. Filling its fields changes the hash and requires independent review/approval of that exact final policy. No authorization/claims/timestamps were inherited from old deployments or pilots. Test approvals existed only for isolated-qa/discovery_qa inside deleted QA containers.

## Exact new files and source hashes

No existing application source, deployment wrapper, qualified atomic file or existing regression test was edited in this task. atomic.py is a new frozen copy, not a production replacement.

- `ops/garividi-one-shot-20261020/adapter.py`: `4dba6992430c7cfed9ece0fb93cefc0654383050fd671d547fa4661f6accf971`.
- `ops/garividi-one-shot-20261020/atomic.py`: `4b4c1115b100363572df6770247fbd927ce76ef748a5e4a8ca567a593781bcd4`.
- `ops/garividi-one-shot-20261020/independence.py`: `a42e0d546be885e29ef0c1dae9ec67bef6628c0fcc67a0b0438056dbb1ac0421`.
- `ops/garividi-one-shot-20261020/qualify.py`: `595befe514a3599013a86243f900c9078ef5144050d3998415f1df6f4926b355`.
- `ops/garividi-one-shot-20261020/seed_protected.py`: `3e88b1e63135ce7e22e7a309f6b3972ecedd7c4f833677e1f8db817b4a35db09`.
- `ops/garividi-one-shot-20261020/test_adapter.py`: `324c8972ffb829e005280c22672cba661036246879f731e552c5192d6c551a6e`.
- `ops/garividi-one-shot-20261020/manifest.json`: `28466fbbb290aac5e7d6ce2d4edd68457a2c64c0e58394c17a4cdee4a2bb270b`.
- `ops/garividi-one-shot-20261020/operation.draft.json`: `44ba2a8a91ef73b0217cae90fdd7421c57d0142850707670aa59cfc18a70caa5`.
- `ops/garividi-one-shot-20261020/EXECUTION-DESIGN.md`: `87e6c6dc19f131173020b74b464cad9712c3f0213fcadfce5f4bc0fc92cc4934`.

Hash manifest: source-hashes.json. Evidence artifacts include the backup, QA command log, test outputs, restored table hashes, independence evidence and non-executable-proof.json.

## Required before any production attempt

1. Separately authorize read-only live readiness/credential verification and final execution-environment preparation as needed; do not change production grants or services implicitly.
2. Verify a suitable account, exact running baseline/schema/triggers, target identity and exclusive IMDb ownership, source evidence, both hold-owner write exceptions and absence of conflicting catalogue work.
3. Take a fresh production backup and test its restore in isolation. Do not mistake this synthetic archive for it.
4. Verify the qualified non-root launch restrictions against the actual approved endpoint/mounts, pin the exact bundle/launch hashes and create a complete independently reviewable policy with bounded live deadlines and evidence hash.
5. Obtain separate explicit production authorization for that exact operation ID, final policy hash, manifest and method. Do not transfer earlier stopped approval or approve the incomplete draft as executable.
6. On approved success, verify exactly one identity and success audit plus full preservation. On UNKNOWN, preserve the claim/evidence and use SELECT-only reconciliation; never retry or delete automatically.

No production execution is ready to run merely because the local tests passed. The local adapter and atomic semantics are qualified; live credential/launch/preflight gates remain outstanding. No expansion to other movies, worker deployment, discovery activation or hold release is authorized.
