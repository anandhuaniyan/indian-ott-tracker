# Phase 57 — Final production inspection authorization package

29 October 2026. **BLOCKED.** Dedicated-role feasibility UNKNOWN; PUBLIC compatibility UNVERIFIED. No production-executable package is approved or represented as ready. Database connections 0; SQL executed 0; production unchanged; deployment NO-GO.

## Review outcome

Reused the Phase53 runner/safety tests, its sanitized failed-inspection assessment and the Phase54 role/provision/verify/cleanup drafts. No historical evidence search was repeated. Source hashes are recorded in source-fingerprints.json. The original runner remains SHA-256 3c424c5157cb2bf6bf2d9f4205fb2109eadf1d93de110a3728a9996525251dcc; original SQL remains 9af5140b04abf268579531eed74ae704ffab3b97c37293d104796feae022741d. Neither was modified and neither may be executed under its consumed Phase53 approval.

Phase53 ott_user failed the combined elevated-role, database CREATE, database TEMP, public-schema CREATE and scoped-write/ownership gates. That establishes excess effective privileges, **not their exact grant sources**. It does not establish PUBLIC ACL compatibility or incompatibility for a fresh role. No current ACL/authentication evidence sufficient to establish feasibility is available in the reviewed package. PostgreSQL's PUBLIC rights apply to every role; NOINHERIT and a role-specific REVOKE cannot deny PUBLIC rights. Do not relax the policy or change PUBLIC to make this design work.

The Phase54 provisioning draft already aborts on PUBLIC database CREATE/TEMP/other-database CONNECT or schema CREATE. Its postconditions abort on excess relation/column/sequence/routine rights, ownership, memberships or settings drift. Those checks can prevent commit, but they cannot prove compatibility without authorized runtime evidence. Ordinary PostgreSQL defaults are not evidence of this instance's actual ACLs. No role can be declared FEASIBLE from the Phase53 result alone.

## Minimum read scope

Only explicit grants proposed: CONNECT on ott_tracker, USAGE on public, SELECT on public.alembic_version. No SELECT on TV/movie/Pinterest/account rows, views or sequences, no pg_read_all_data/pg_monitor membership and no table ownership. Column/index/constraint presence, relation kinds, role attributes, memberships and effective privilege checks use reviewed pg_catalog metadata. information_schema may filter objects by privilege; incomplete visibility must block conclusions, not trigger broad GRANTs. Built-in catalog access must itself be verified in the approved environment; no blanket catalog grant is proposed.

Inspection metadata must include database/session/effective-role identity, primary status, READ ONLY/repeatable-read settings, fixed role OID/custody marker, effective ACL policy, public.alembic_version heads, the fixed Phase53 relation inventory and normalized series_* relation/column/index/constraint metadata. Missing tables must be explicit absence, not silently missing output. Data defaults/routine bodies and unrelated values must be redacted. Expected names and allowlists must be reconciled against the reviewed TV migration before a future SQL fingerprint is approved. Current heads plus schema can establish an as-of state; they cannot prove the entire historical execution/ancestry of the malformed draft or distinguish all manual/stamped operations. Never convert a version sample to proof that the disputed draft was never applied.

## Conditional provisioning procedure — NOT RELEASED FOR EXECUTION

Reuse ops/tv-series-phase54/provision-inspector-role.review.sql as the review baseline, without altering existing role/PUBLIC/application/authentication artifacts. No production command is issued here.

1. Before gate A, custodian supplies authoritative non-secret PUBLIC/role-policy and unchanged HBA eligibility attestation for ott_migration_inspector, plus the exact existing administrative route and privilege identity. None is currently verified. Do not infer new-role socket eligibility from ott_user's matching trust rule. No password, peer mapping or HBA change is in scope.
2. Bind approval to target container indian_ott_postgres, Compose indian-ott-tracker, database ott_tracker, fixed container ID in Phase53, exact SQL hash, operator, administrative role, route, absent-name expectation or genuine prior OID, and one short coordinated window. No simultaneous role provisioning or retry on unknown outcomes.
3. Exact guarded transaction: ON_ERROR_STOP; 10-second statement, 1-second lock, 15-second idle timeouts; verify target and authorization; run PUBLIC compatibility checks **before** CREATE. A false/unknown check aborts with no role committed.
4. For approved absent name only, create ott_migration_inspector initially NOLOGIN, NOSUPERUSER/NOCREATEDB/NOCREATEROLE/NOREPLICATION/NOBYPASSRLS/NOINHERIT, CONNECTION LIMIT 1, PASSWORD NULL, no memberships. Grant only the three privileges above; set read-only/timeouts/search_path defaults. Verify effective privileges/ownership and exact policy, then enable LOGIN and commit. Defaults supplement ACL restrictions and are not immutable security controls.
5. Existing name requires receipt-bound OID/custody and exact policy; no adoption/recreation, repair, re-enabling or silent permission changes. Every failure rolls back; missing commit receipt means UNKNOWN and no retry. Require role OID/commit/ACL evidence, not a zero exit alone.

This procedure changes only the newly approved role and its three grants. It must not alter ott_user, PUBLIC grants/default ACLs, application objects, authentication or migrations. Callable application routines (including SECURITY DEFINER), column grants, ownership, memberships and cross-database access remain fail-closed gates. Future administrator/PUBLIC changes can invalidate a passed snapshot; this is not a guarantee against privileged actors.

## Bounded inspection and runner disposition

The existing watchdog/containment primitives are reusable. Fresh execution of all **30 original synthetic safety tests passed, 0 failed, 0 errors**. Only their in-memory evidence destination/default was relocated to ops/tv-series-phase57/mock-evidence; original source and consumed evidence were not edited. Tests use synthetic local subprocesses/mocked Docker responses; the full 30-second deadline and nested-child termination checks ran. Results: safety-results.json and safety-tests.log. These are not PostgreSQL parsing/ACL or new-role integration tests.

The unchanged runner cannot perform gate B: live_argv, HBA selector, sanitizer, approved script/hash and approval bindings explicitly target ott_user; the old output destination/reservation is already consumed. Its process PASS can coexist with a failed SQL privilege gate. Reusing its safety mechanisms does **not** authorize changing only the username or rerunning the old command.

Before B can be READY, a separately fingerprinted local role-bound adapter/SQL package must preserve the verified Windows Job Object 30-second outer deadline, container timeout/kill behavior, strict evidence ancestry/no-overwrite controls, fixed Docker context/container/Compose verification, exact script/approval hashes, expiry and one-attempt reservation. It must bind both session/effective user to ott_migration_inspector and approved OID, clear ambient libpq credentials/fallbacks, fix socket/database/port, use -X/-w/ON_ERROR_STOP, and reject any missing/duplicate/false/partial semantic stage regardless of exit code. SQL errors must raise; explicit successful completion and expected section schemas are required. Add mocked negative tests for false gate with exit0, truncated/missing result, foreign role/OID, wrong target, expired approval, timeout and reuse. New contained evidence directory must be separately approved; never reuse custodian-run-001.

One connection only, READ ONLY/repeatable read, 5s statement/1s lock/15s idle limits, no DDL/DML/temporary objects/advisory locks/application routines/write probes. Stop before version/schema on any identity or privilege discrepancy. Sanitize output; no credentials/full environment/app data. A host timeout alone kills the Docker client process, not remote daemon work: container-side timeout is mandatory as in Phase53. Unknown termination outcome remains BLOCKED, no automatic reconnect.

No new live adapter or SQL hash is released because the underlying PUBLIC/authentication feasibility gate is unresolved. Producing an apparently executable new-role command now would misrepresent readiness.

## Separate cleanup procedure

Reuse ops/tv-series-phase54/rollback-inspector-role.review.sql as a conditional, non-executed baseline. Gate C must approve its exact hash, target, created-role OID/marker, administrative identity, session-closure evidence and window. First transaction disables only that verified role using NOLOGIN and commits. This does not terminate already open sessions. Second transaction requires no sessions, no ownership and no membership drift; revokes only the role's three grants and drops exactly that role without CASCADE. No DROP OWNED, REASSIGN OWNED, PUBLIC/application-role changes, broad cleanup or automatic backend termination. Absent role is a verified no-op; OID/custody mismatch stops. Unexpected dependencies roll back removal and leave the earlier NOLOGIN commit intact. Preserve receipts and verify removal/unchanged shared ACLs. Provisioning approval cannot imply cleanup approval; if B fails, cleanup still requires C. Production-executable cleanup is BLOCKED pending a genuine A receipt/admin route; design is prepared.

## Three approval gates and production risks

**A — Role provisioning: BLOCKED.** Requires confirmed PUBLIC compatibility, unchanged authentication eligibility, exact administrative route/identity, reviewed SQL fingerprint and one bounded write transaction. Risk: adds a cluster-wide login, catalog writes/locks and trust-login exposure; failed/ambiguous commits need reconciliation. Short timeouts, NOLOGIN-first/postchecks and custody receipt reduce risk. No shared grant/authentication changes permitted. A does not authorize B or C.

**B — One read-only inspection: BLOCKED.** Depends on A's committed OID/policy receipt and a corrected, tested new-role-bound harness/SQL approval. Risk: one production connection, catalog/read locks, load and metadata disclosure. Enforce 30-second watchdog, strict timeouts, fixed query/metadata allowlists and no retry. No database writes permitted. B does not authorize A or C.

**C — Role cleanup: BLOCKED pending A receipt.** Separate approval for exact NOLOGIN/revoke/drop operations and verification. Risk: catalog writes/locks and lingering sessions/dependencies; never kill sessions or expand cleanup scope automatically. Owner must schedule this gate before enabling a short-lived login, while retaining distinct execution approval. NOLOGIN is not a session terminator and password VALID UNTIL is not trust-login expiration.

Approvals must each name exact target/operator/route, fingerprints, start/end SGT, one attempt, timeout, evidence destination and stop conditions. No standing or implicit approval is requested by this package.

## Stop decision and next approval request

The dedicated role is **UNKNOWN**, not proven impossible. PUBLIC compatibility and new-role authentication cannot be established under this no-connection scope. Therefore the final executable production package is **BLOCKED**. No new production principal or shared ACL change is recommended on these facts.

**Preferred fallback:** a verified **current** backup supplied through the custodian and restored only on an independently qualified isolated target under separate acquisition/custody/transfer/resource/restore/cleanup approval. Unlike a new role, this need not add a production login or alter PUBLIC. A newly acquired backup still requires authorized production access/read load; no current backup or destination is claimed ready. Bind source identity/snapshot cutoff/hash and inspect as-restored metadata before upgrades; old October22/25 evidence cannot answer today's state.

**Specific request, not execution authority:** please separately authorize preparation of the exact current-backup acquisition and isolated-restore execution scope, with the owner identifying the approved backup route and independent destination. That preparation must issue a concrete command/hash/resource/evidence approval package before any production connection, backup creation or restore. If instead the owner supplies authoritative current PUBLIC and unchanged new-role authentication attestations, the role approach can be reconsidered without another historical search. No gate A/B/C is authorized or ready now.

## Integrity and status

Only this report and ops/tv-series-phase57/ local review/mock evidence were added. Original Phase53/54 artifacts, consumed receipts, protected migration, application code and production settings remain unchanged. Source-fingerprints.json records the protected migration hash. No migration/provisioning/cleanup SQL was run; no Docker command was invoked. Native Narrator remains outstanding; existing release gates unchanged.

PHASE57 BLOCKED; DEDICATED ROLE UNKNOWN; PUBLIC PRIVILEGE COMPATIBILITY UNVERIFIED; PROVISIONING PROCEDURE BLOCKED; INSPECTION PROCEDURE BLOCKED; CLEANUP PROCEDURE BLOCKED (conditional design prepared); APPROVAL GATES A/B/C distinct. Database connections 0; SQL executed 0; production UNCHANGED; deployment NO-GO.
