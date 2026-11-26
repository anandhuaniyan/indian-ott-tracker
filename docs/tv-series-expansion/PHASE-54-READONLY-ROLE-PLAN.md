# Phase 54 — Dedicated read-only inspection role plan

29 October 2026, Asia/Singapore. **Planning completed; no production operation authorized or performed.** Phase 53 BLOCKED—least privilege. Role design READY as a conditional specification; provisioning SQL PREPARED but production feasibility BLOCKED pending PUBLIC/authentication/custody evidence. Authentication route PROPOSED. Rollback plan READY for separate review. This phase: database connections 0; SQL executed 0; production UNCHANGED; deployment NO-GO.

## Verified Phase 53 findings

Source: `ops/tv-series-phase53/custodian-run-001/inspection-assessment.json`, paired with its original bounded execution receipt. The one prior connection verified ott_tracker / ott_user and read-only/repeatable-read transaction settings. **No new observation is made here.**

The failed effective-privilege conditions were: no_elevated_role=false; no_database_create=false; no_temp_privilege=false; no_public_create=false; no_scoped_write_or_owner=false. Version SELECT permission was true, but no version rows were read; relation-kind policy passed only for relations encountered, without proving TV-table presence. The elevated predicate combined SUPERUSER/CREATEDB/CREATEROLE/BYPASSRLS across the login and reachable memberships; exact individual attributes/grant sources were not collected. The write/ownership predicate likewise does not identify each affected object. Do not conclude that all elevated attributes or all writes are individually proven.

The underlying process returned 0 despite the failed policy. Preserve the original receipt and semantic BLOCKED assessment; process success is not inspection acceptance. Phase 53 SQL/runner and reservation remain unchanged and must not be reused with its consumed approval. Current applied state UNKNOWN; parent UNRESOLVED; graph INVALID; duplicate-column risk CONFIRMED; nine P1 blockers remain.

## Preferred approach and comparison

**Prefer owner-authenticated existing current version/schema/source/execution receipts, then an already available qualified isolated restored copy if it covers the relevant time and environment. Do not provision a production role merely to avoid an evidence gap.** No current sufficiently recent qualified restore is established by the retained records; this is a preference, not a claim that such a target exists.

- **Production dedicated role:** can observe current primary state after separate role/connection approval. Adds a cluster-wide login principal and requires audited PUBLIC, membership, routine and database ACL compatibility. Cannot satisfy no-TEMP/no-CREATE/target-only access by a private revoke if PUBLIC grants those rights. Existing authentication might not cover the new role. Needs creation, verification, one-session and removal receipts; a live snapshot alone still cannot prove historical execution/source identity.
- **Existing isolated restore:** avoids a new production principal and permits role/PUBLIC compatibility work only on the independently controlled copy after separate approval. Requires authentic backup hash, source instance, snapshot/cutoff, restore integrity and deployed source/journals. Its conclusions are limited to the source snapshot and cannot prove later production state. Creation/restoration or access to a protected backup is not authorized here; no current-host production daemon may be treated as isolated merely by naming a container QA.
- **Existing sanitized receipts:** lowest additional operational impact. Need accountable source/time/target and complete execution/stamp/downgrade/manual-DDL coverage. Absence of this draft's marker in a historical version sample does not prove never applied.

Phase 9's 24 October schema/version evidence at c13a2026dream and the older f1a4c8d20501 backup metadata predate the later draft observation. The synthetic s01 schema rehearsal is not a current production restore. None establishes the disputed draft's applied history. No backup archives or production data were accessed in Phase 54.

## Role specification

Proposed fixed name **ott_migration_inspector**, cluster-wide role, created initially NOLOGIN and enabled LOGIN only after all transactional postconditions pass. Attributes: NOSUPERUSER, NOCREATEDB, NOCREATEROLE, NOREPLICATION, NOBYPASSRLS, NOINHERIT, connection limit 1, no password set. No outbound role memberships, no object ownership, no grant options or ownership/delegation rights.

Only explicit grants:

1. CONNECT on database ott_tracker.
2. USAGE on schema public.
3. SELECT on public.alembic_version.

No SELECT on Pinterest/TV/movie/account application rows, sequences, views or other user tables; no INSERT/UPDATE/DELETE/TRUNCATE/REFERENCES/TRIGGER; no pg_read_all_data/pg_monitor group role; no default-privilege grants, schema/database CREATE or TEMP. Built-in metadata catalog visibility is used without a broad data-reader role. information_schema views can hide objects without table privileges; prefer the exact catalog queries and report incomplete visibility rather than broadening grants.

Role defaults: default_transaction_read_only=on, statement_timeout=5s, lock_timeout=1s, idle_in_transaction_session_timeout=15s, search_path=pg_catalog. These are session defaults, **not immutable restrictions**: an ordinary user can change user-settable settings. Actual object ACLs, fixed script, read-only transaction, host deadline, explicit target/role and semantic gate remain necessary. No maintenance window or unattended login shutdown is implied by defaults.

### PUBLIC and memberships: fundamental feasibility gate

PostgreSQL grants new roles privileges assigned to PUBLIC; database CONNECT/TEMP and function EXECUTE are common defaults. NOINHERIT does not exclude PUBLIC, and a role-specific REVOKE is not a DENY against shared rights. See [PostgreSQL 16 privileges](https://www.postgresql.org/docs/16/ddl-priv.html) and [GRANT](https://www.postgresql.org/docs/16/sql-grant.html).

The prepared SQL does **not** revoke from PUBLIC, change shared default privileges, modify ott_user, alter functions or change authentication. It aborts if effective shared ACLs prevent the specification. It conservatively checks CREATE/TEMP across databases, PUBLIC-derived access to other connectable databases, schema CREATE, user-relation/column writes or excess reads, sequence access and callable non-system routines. That last gate includes possible SECURITY DEFINER data access; no routine is executed. PUBLIC routine EXECUTE is not harmless simply because table GRANTs look minimal.

The known ott_user flags do not identify PUBLIC as their cause. Existing PUBLIC ACL feasibility remains UNKNOWN without approved records/observation. Default PostgreSQL PUBLIC grants would typically conflict with this strict role design, but current ACL values are not assumed. If a conflict is confirmed, **production provisioning stops**. Shared database/schema/routine/default-ACL changes would require a new application-impact assessment and separate scope, not a workaround in this plan. Role login is also cluster-wide; a dbname argument alone cannot restrict its CONNECT rights elsewhere.

No membership is granted at all. Existing-role reuse checks every outbound membership, not just automatically inherited permissions; PG16 membership options can allow SET ROLE even when inheritance is disabled. Reference: [PostgreSQL 16 role membership](https://www.postgresql.org/docs/16/role-membership.html).

Future grants/objects/role changes can invalidate a passed snapshot. This is a short, owner-controlled one-session principal with explicit cleanup, not a permanent guarantee against administrators or future PUBLIC changes. Reverify immediately before any approved connection and disable/remove promptly afterwards.

## Authentication without policy changes

Proposed route: existing container-local socket /var/run/postgresql:5432 in the already identified production container; explicit ott_migration_inspector / ott_tracker. Phase 53 identified a matching trust rule for **ott_user**, but its sanitized metadata does not establish whether that user selector was all or only ott_user. Do not infer it admits the new role.

Custodian must attest the existing non-secret applicable HBA rule/order/selectors, socket binding and administrator-controlled access boundary for the **new** name. If unchanged policy admits it through trust, no password is created/supplied; clear ambient libpq settings, disable password-file lookup/prompts and use the fixed route. If existing policy requires a password, unsupported peer mapping or a policy edit, STOP: no credential, pg_hba edit, OS mapping, network exposure or fallback is proposed here. Authentication success is UNVERIFIED until separately authorized runtime testing.

Trust authentication does not authenticate a password; any process already allowed through that rule could select this new login. Owner must explicitly accept the existing local trust boundary, record the role's short lifecycle and retain the strict ACL policy. This plan does not declare trust independently secure or authorize broader access.

Do not claim role expiration through VALID UNTIL: PostgreSQL defines it as **password expiration**, not general role-login expiration, so it does not expire a trust login. Explicit approved NOLOGIN/removal is required; NOLOGIN itself does not terminate already-open sessions. See [PostgreSQL 16 CREATE ROLE](https://www.postgresql.org/docs/16/sql-createrole.html).

## Prepared provisioning SQL and idempotency

Inert local drafts under `ops/tv-series-phase54/`:

- `provision-inspector-role.review.sql` — SHA-256 `d390681c52927b6e87ac5f4f40bc0554d21e232081610188f1cc585c9d265184`.
- `effective-policy-check.inc.sql` — review-only text shared by the embedded checks; not standalone executable SQL.
- `verify-inspector-role.review.sql` — fresh-connection read-only identity/privilege verification draft.
- `rollback-inspector-role.review.sql` — owner/OID-bound cleanup draft.

These contain proposed DDL/GRANT/REVOKE only as text for future review. **Nothing was executed.** No PostgreSQL parser/runtime validation is claimed. A separate review of exact SQL fingerprints, installed version and custodian administrative authority is required before any use.

Provisioning is one explicit transaction with short timeouts and ON_ERROR_STOP. It checks database/schema/version identity and PUBLIC feasibility before creating the role. Missing/false provisioning_approved causes a no-execution branch. Required non-secret variables: expected_existing_oid (0 for approved first creation, actual prior receipt OID for repeat), authentication_policy_attested (true only after separate route approval). Missing/invalid values error before role creation. No password parameter exists.

For an absent name and expected OID 0, create a NOLOGIN role, attach a custody marker, grant the three privileges and set defaults, verify all effective postconditions, then enable LOGIN and commit. Any exception rolls back role creation/grants in the transaction. Ownership/membership/extra ACL failures do not trigger automatic repairs or shared revocations.

For an existing name, require matching owner-recorded OID, marker, LOGIN state, attributes/defaults/privileges. A name or marker alone does not prove custody. If exact policy matches, **no role/grant/settings modifications occur** and the transaction reports verified NOOP. Drift, disabled role, absent expected role or foreign collision causes an exception; no silent adoption, recreation, elevation or re-enabling. This is receipt-bound idempotency, not unconditional CREATE IF NOT EXISTS. It requires an authentic owner receipt and coordinated write window; simultaneous provisioning is not authorized and no database advisory lock is used.

Custodian must record the committed role OID/comment/fingerprint and operator/target receipt. Role data contains no password. Do not inspect pg_authid password fields or infer password absence from an arbitrary existing role; owner custody/authentication attestation remains necessary on repeat.

## Fail-closed verification and harness prerequisite

1. Separate owner approval for administrative catalog evidence, if existing records cannot establish PUBLIC/authentication feasibility; no role change implied.
2. After separately approved provisioning, inspect the commit marker, role OID and exact source hash. Missing COMMIT/native result or a false policy is failure, irrespective of process exit code.
3. Only after fresh connection approval, the verification draft opens READ ONLY/repeatable read with 5s/1s/15s timeouts; confirms database ott_tracker, session/effective role ott_migration_inspector, approved OID, LOGIN, marker and primary status; then checks effective ACL/memberships/ownership/defaults. RAISE EXCEPTION + ON_ERROR_STOP prevents proceeding after a false gate. No deliberate write/CREATE TEMP is used to test read-only status.
4. The dedicated role cannot be used via the unchanged Phase 53 runner: its command, identity sanitizer and approval fingerprints are bound to ott_user. A new separately scoped local runner/approval must bind the new role, address the observed exit-zero semantic-classification defect, reject missing/false/partial gate results and retain all watchdog/containment/no-retry protections. Do not weaken gates or edit the consumed Phase 53 evidence. Local mocked remediation can be approved independently of production.
5. Record privileges as verified only from actual successful gates and custodian source/target attestation; no head/schema/applied acceptance follows merely from process status. [psql 16](https://www.postgresql.org/docs/16/app-psql.html) distinguishes script errors under ON_ERROR_STOP; marker/semantic verification is still mandatory.

Catalog-only checks cover actual role attributes including REPLICATION, all outbound memberships, any object ownership, effective PUBLIC/column/sequence/routine exposure, grant options and role-specific future/default settings. They do not execute application code. Unexpected privilege or missing visibility means BLOCKED; do not grant broad access to make the verifier green. Checks across schemas/databases inspect metadata/ACLs, not other databases' row data or secrets. Fresh connection to each other database is not part of the draft.

## Rollback/removal plan

Creation before COMMIT: any failure rolls back the entire role/grant transaction. Connection loss before a commit receipt is an UNKNOWN outcome; do not retry creation until separately approved role/OID evidence reconciles it.

After COMMIT, the rollback draft requires separate rollback_approved and genuine created_role_oid. Phase A verifies current database/name/OID/marker, sets **only the created role NOLOGIN**, commits. An absent role is a no-op; collision/mismatch stops without altering anything. This does not terminate active sessions.

Phase B requires no active inspection-role sessions, no ownership and no unexpected memberships. Revoke only its SELECT on public.alembic_version, USAGE on public and CONNECT on ott_tracker; DROP exactly that role, without CASCADE. Unexpected dependencies make cleanup fail/roll back, leaving the already committed NOLOGIN state. No DROP OWNED, REASSIGN OWNED, table/schema deletion, shared PUBLIC/ott_user revocation or session termination is allowed. Existing sessions must close through their approved owner-controlled client; incident termination would require separate scope.

Rollback is idempotent for an absent role and receipt-bound for a present one, never a license to delete an unrelated same-name role. Global-role effects and every grant must be accounted for. Preserve original ACL/role receipts and confirm removal/unchanged application ACLs with separately approved metadata evidence. No data/database restore is part of role cleanup.

## Approval boundaries and required evidence

Current approval: planning/local artifacts only. **No production connection or change is authorized.** Separate approvals must name:

1. Existing source/backup/role-policy evidence collection or precise read-only catalog preflight, including target, operator, queries and no secret output.
2. If feasible, exact provision draft hash/name, absent-name or approved-OID custody, PUBLIC/routine/other-database ACL disposition, unchanged authentication eligibility, administrator role, short coordination window and rollback. If shared ACL changes are needed, this path remains blocked and needs a distinct design/impact approval.
3. New-role connection and corrected fingerprint-bound inspection harness: one attempt, explicit role/database/socket, deadline, semantic gate, approved SQL and contained evidence. Neither role creation nor Phase 53's consumed approval grants this.
4. Exact NOLOGIN/removal cleanup and verification; account for active sessions without automatically terminating them.
5. Any backup access/restore, dedicated QA resources, protected migration repair or deployment, all outside this phase and not implied by any above approval.

Required sanitized receipts: authoritative target/cutoff/source image/commit and source hashes; existing HBA match without secret options; PUBLIC/membership/routine/ACL boolean/structural evidence; name/OID collision check; reviewed provisioning/rollback hashes; commit/role-OID/attributes/effective-grant evidence; verification predicates and native exit/semantic markers; session closure and role removal; original vs final ACL preservation. Exclude passwords, role password hashes, tokens, full DSNs/environments and application values. Keep any privileged operational receipts in approved restricted custody.

**Next request:** authorize obtaining existing sufficiently current owner-authenticated backup/source/version/execution receipts and their environment/cutoff mapping. Do not approve production provisioning until PUBLIC/authentication feasibility and custody evidence are supplied. If no such evidence exists, propose a separately bounded read-only ACL/authentication preflight or isolated-environment plan; do not connect under Phase 54.

## Preparation results and limitations

New files only: this report and `ops/tv-series-phase54/` SQL/design/static-review/hash artifacts. Static preparation checks found the required restricted attributes/three grants, owner/OID stops and null-safe defaults, no shared-role/PUBLIC ACL edits and no destructive cleanup operations. These are source review checks, **not server SQL parsing, functional privilege tests or PostgreSQL execution**. The original protected migration SHA-256, Phase 53 SQL and runner fingerprints match prior records; no existing application/protected artifact was changed. Phase 48 native Narrator acceptance remains outstanding. P1 resolved 0; P1 remaining 9.

**Final:** Phase 53 BLOCKED—LEAST PRIVILEGE; preferred approach authoritative existing receipts/qualified isolated restore; read-only role design READY (conditional), authentication PROPOSED, provisioning SQL PREPARED (execution/feasibility blocked), rollback READY (separate approval). Phase 54 database connections 0; SQL executed 0; production UNCHANGED; deployment NO-GO. Stop before any production change.
