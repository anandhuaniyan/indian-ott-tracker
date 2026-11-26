# Phase 53 â€” Authoritative migration applied-state inspection plan

28 October 2026, Asia/Singapore. **INSPECTION PLAN: BLOCKED pending authoritative target identification and existing authorized connection details. SQL QUERIES: PREPARED, not executed.** Applied state UNKNOWN; parent UNRESOLVED; migration graph INVALID; duplicate-column risk CONFIRMED. Nine P1 blockers remain. Production UNCHANGED; deployment NO-GO.

## Latest disposition — one-time elevated metadata inspection PASSED

At 28 October 2026, 22:47:01 SGT, the authorized elevated Docker metadata inspection succeeded. Current container/Compose/database configuration/volume references are now VERIFIED within metadata scope: `indian_ott_postgres`, project `indian-ott-tracker`, service `postgres`, explicit configured database `ott_tracker`, volume `indian-ott-tracker_ott_postgres_data`. This supersedes earlier metadata UNKNOWN/access-denied dispositions below; historical sections remain preserved. Database catalog and applied state remain unqueried/UNKNOWN. Inspection execution plan remains BLOCKED on an approved read-only database access route and separate exact connection/SQL authorization. No connection or SQL occurred.

## Scope and existing findings

This is preparation only. No database connection, SQL execution, migration import, driver/app settings import, Docker operation, credential/account creation, installation or protected-file edit occurred. No prior Git/graph/backup census or diagnostic suite was repeated. Phase 51 and Phase 52 findings are reused with their original limitations. Only this report is created. The exact affected file's fingerprint was checked as a preservation check, not a repeated provenance investigation.

Affected protected migration: `alembic/versions/20241027_add_pinterest_columns.py`.

- Revision: `20241027_add_pinterest_columns`.
- Declared parent: `<previous_rev>`; unresolved placeholder.
- Size: 1,776 bytes; SHA-256 `4076ad4b2a873ee32e55b42115da7bb6ba770886ce94fcf8b3095d21bee14079`.
- Untracked protected Pinterest-workstream draft. Existing errors: line 1 SQL-style comment; line 14 unexpected indentation. Neither is repaired.
- Intended target relation: `public.pinterest_pins` in the historical snapshot. The draft uses an unqualified relation name; the actual historical search_path/schema must be confirmed, not assumed from this snapshot.
- Intended effects: template nullable/default branded_template; add retry_count, last_error, cost_estimate_usd; add `uq_pinterest_movie_board_template(movie_id,pin_type,template)`.
- Related existing objects: retry_count, last_error, template, `uq_pinterest_pin_idempotency(movie_id,pin_type,platform)`, primary/foreign keys and indexes on pinterest_pins; related source-parity question for api_environment.
- Known source anchors: Pinterest table creation `a1b2c3d4f5e6` parent `f7c8d9e0f1a2`; related `4301165dabd9` file currently has no-op bodies despite api_environment in the historical schema. Neither establishes the draft's correct parent.

## Authoritative environment and existing records

**Logical authority:** the database(s) actually used by OTTTracker's relevant Pinterest/application deployment(s), paired with their immutable deployed migration artifacts and execution/stamp records. The application domain otttracker.in does not identify a PostgreSQL endpoint, database name, role or connection route. No such value is inferred from that domain, container naming conventions or local environment files.

**Exact target database/environment: UNKNOWN. Existing authorized connection method: UNKNOWN.** Phase 52 explicitly had no authorized connection. Historical read-only collection does not provide continuing authorization. No credentials, environment secrets, credential stores, protected DB files or live services were inspected to fill this gap.

Before approval is executable, the owner/database custodian must identify:

1. The authoritative environment inventory: production and any relevant QA/staging/manual deployment that could have used the draft; accountable owner for each. A single current production sample cannot prove never applied anywhere.
2. Exact target instance identity/endpoint and database name, actual schema and version-table schema, and whether it is a primary, read replica or existing snapshot/restore. Supply endpoint/role identifiers through the approved private operational channel, not passwords in this report/chat.
3. Existing approved client/service-profile/connection route and existing metadata-only read role; TLS identity validation or approved equivalent local transport; credential custodian. No new account, grant, tunnel, credential or Docker exec is part of this plan.
4. Observation/snapshot timestamp, deployment/release/image identity, artifact hash and relevant journal coverage. A replica needs a custodian-confirmed consistency/replay point; a replica or restore is not automatically authoritative for current primary state.
5. The exact collection authorization, maintenance/low-load window, output custodian and exclusion of application rows/secrets. Approving this document with these fields missing does not authorize choosing a production target.

Prefer **owner-provided existing sanitized receipts** before any new connection. Phase 52 already reviewed:

- `ops/tv-series-phase9-20261024/production-version-only.sql`: historical c13a2026dream, SHA-256 `58b6c44a126e2fb4826ed95ee69947077f29277e305d13da80910116683b4854`.
- Corresponding schema-only artifact: SHA-256 `f0d8e5f60fae3561a811d91e45ff9e90cf413755c723eb11e5cd5e6a689811a1`; retry_count/last_error already present, template NOT NULL/no branded default, cost_estimate_usd absent, old platform-based uniqueness present, api_environment present.
- Historical 11 October backup verification metadata records f1a4c8d20501. Phase 9's separate synthetic rehearsal records s01a2026series; neither is the draft's applied receipt.

These artifacts predate the later draft observation and cannot establish its subsequent application or current state. They were not restored or re-executed here. Newer existing records are sufficient only if the custodian authenticates target identity, time, coverage through relevant deployments, exact executed source and any manual SQL/stamps. No new archive extraction, restore, production query or environment census is authorized by Phase 53.

## Smallest proposed collection and read-only controls

First ask the custodian for existing records plus the authenticated deployed revision files. If insufficient, seek separate approval for **one bounded observation session per explicitly named target**, initially just Q0â€“Q5 below. Default expectation is owner-operated export; direct Codex connection requires explicit approval naming its existing connection route. Do not silently switch targets or fall back to write-capable credentials.

Proposed connection setup, not performed:

- Use the named existing metadata-read role, with no superuser, role-creation, database-creation, RLS bypass or application write grants. Do not impersonate another role or change grants. Custodian must confirm this role/access policy before connection.
- Existing TLS configuration must authenticate the approved server identity (e.g. verify-full where supported), or use the owner's explicitly approved equivalent transport. No security setting changes or new forwarding.
- Use an approved client with startup scripts disabled (psql -X if already available), no ORM/app startup, no Alembic CLI or env.py. Stop on the first error; never use migration commands just to inspect current revision.
- Request a repeatable-read, read-only transaction explicitly. Set session startup default_transaction_read_only=on, statement_timeout=5000ms, lock_timeout=1000ms, idle_in_transaction_session_timeout=15000ms and an identifying application_name through the existing client's supported options. Do not disable existing stricter limits. These transient session options are proposed for later approval, not persistent configuration changes.
- Approved transaction envelope would be `BEGIN TRANSACTION ISOLATION LEVEL REPEATABLE READ READ ONLY;` followed by Q0â€“Q5 and `ROLLBACK;`. These are transaction-control statements, separately disclosed from the SELECT-only inspection statements. No SET/DML/DDL/function creation, temp tables, locks requested by application SQL, EXPLAIN ANALYZE, COPY, extension operation or database dump.
- Total window: at most 60 seconds; individual statement 5 seconds; output caps below. Read-only transactions still acquire normal lightweight/access-share locks and consume resources; abort on contention, timeout, identity mismatch, unexpected privileges or unsupported settings. Do not terminate any other process/session.
- Q0 must report transaction_read_only=on, default_transaction_read_only=on, repeatable read and the approved exact database/role/version/timeouts. This verifies transaction restrictions, **not a proof that the credential itself can never write**. Role-policy attestation and Q1b privilege checks are separate. Do not prove read-only access by attempting a write, CREATE TEMP or a deliberate error.
- Keep results in a sanitized metadata-only receipt with collection time, custodian-approved environment alias, release/source fingerprint and query IDs. Do not log DSNs, passwords, tokens, full client environment, IPs, application row values or unrelated schemas. Target/database/role identifiers needed for verification should remain in the restricted receipt; publish aliases and pass/fail matches in project docs.

## Exact proposed SELECT queries

**Nothing below has been executed.** These query PostgreSQL built-in catalogs plus the explicitly scoped Alembic version table. They assume `public` only because that is the retained schema; if owner identification contradicts this, stop and prepare an exact revised query set for approval. Do not auto-discover and query unrelated schemas. Metadata visibility can be limited by privileges; permission errors or partial visibility mean UNKNOWN, not absent.

### Q0 â€” Connection identity and transaction safety

```sql
SELECT current_database() AS database_name,
       session_user AS connection_role,
       current_user AS effective_role,
       pg_catalog.current_setting('server_version') AS server_version,
       pg_catalog.current_setting('transaction_read_only') AS transaction_read_only,
       pg_catalog.current_setting('default_transaction_read_only') AS default_read_only,
       pg_catalog.current_setting('transaction_isolation') AS isolation_level,
       pg_catalog.current_setting('statement_timeout') AS statement_timeout,
       pg_catalog.current_setting('lock_timeout') AS lock_timeout,
       pg_catalog.current_setting('idle_in_transaction_session_timeout') AS idle_timeout,
       pg_catalog.current_setting('search_path') AS search_path,
       pg_catalog.pg_is_in_recovery() AS is_replica,
       pg_catalog.transaction_timestamp() AS observed_at;
```

Expected: one row; identity matches the separately approved target/role and custodian-attested instance route, both read-only flags on, repeatable read, declared limits, anticipated replica status. Database name alone cannot distinguish two instances. Any mismatch stops collection. No hostname/IP query is needed in the shareable output.

### Q1a â€” Restricted relation identity

```sql
SELECT n.nspname AS schema_name, c.relname AS relation_name, c.relkind
FROM pg_catalog.pg_class AS c
JOIN pg_catalog.pg_namespace AS n ON n.oid = c.relnamespace
WHERE n.nspname = 'public'
  AND c.relname IN ('alembic_version', 'pinterest_pins')
ORDER BY c.relname
LIMIT 3;
```

Expected: the two owner-confirmed ordinary/partitioned table relations, not views/foreign tables. Missing, unexpected relation kinds/schema or privilege uncertainty stops the corresponding checks; do not redirect to another table automatically.

### Q1b â€” Current-role privilege checks on these relations

```sql
SELECT r.rolsuper, r.rolcreatedb, r.rolcreaterole, r.rolbypassrls,
       n.nspname AS schema_name, c.relname AS relation_name,
       pg_catalog.pg_has_role(current_user, c.relowner, 'USAGE') AS owner_privileges,
       pg_catalog.has_table_privilege(c.oid, 'SELECT') AS can_select,
       pg_catalog.has_table_privilege(c.oid, 'INSERT') AS can_insert,
       pg_catalog.has_table_privilege(c.oid, 'UPDATE') AS can_update,
       pg_catalog.has_table_privilege(c.oid, 'DELETE') AS can_delete,
       pg_catalog.has_table_privilege(c.oid, 'TRUNCATE') AS can_truncate,
       pg_catalog.has_table_privilege(c.oid, 'TRIGGER') AS can_trigger,
       pg_catalog.has_table_privilege(c.oid, 'REFERENCES') AS can_reference,
       pg_catalog.has_schema_privilege(n.oid, 'CREATE') AS can_create_in_schema,
       pg_catalog.has_database_privilege(current_database(), 'CREATE') AS can_create_in_database,
       pg_catalog.has_database_privilege(current_database(), 'TEMP') AS can_create_temp
FROM pg_catalog.pg_roles AS r
CROSS JOIN pg_catalog.pg_class AS c
JOIN pg_catalog.pg_namespace AS n ON n.oid = c.relnamespace
WHERE r.rolname = current_user
  AND n.nspname = 'public'
  AND c.relname IN ('alembic_version', 'pinterest_pins')
ORDER BY c.relname
LIMIT 3;
```

Expected: SELECT true and all listed elevated/owner/write/create privileges false, under a custodian-confirmed metadata-only role. TEMP is commonly granted via PUBLIC; if true, stop and request disposition rather than changing a grant or silently allowing a broader role. These bounded checks do not audit privileges across the entire cluster, memberships allowing later SET ROLE, or security-definer routines; no SET ROLE or custom function calls are allowed. Independent custodian role-policy evidence is mandatory.

### Q2 â€” All installed version heads, bounded

```sql
SELECT version_num
FROM public.alembic_version
ORDER BY version_num
LIMIT 17;
```

Expected: all installed heads, normally one in the recorded topology. Zero rows, multiple heads or 17 returned rows require review; do not choose one, stamp, delete rows or infer safe non-application. At most 16 heads are accepted for bounded capture; reaching the cap means incomplete and requires a separately reviewed scope. If this draft ID appears, preserve it as evidence the database is **stamped at that revision**, not conclusive proof of executed file bytes/DDL. If absent, it could be an ancestor, have been downgraded, stamped around, or manually replicated.

### Q3 â€” Exact relevant columns, types/defaults/nullability

```sql
SELECT a.attnum AS ordinal_position, a.attname AS column_name,
       pg_catalog.format_type(a.atttypid, a.atttypmod) AS data_type,
       a.attnotnull AS not_null,
       pg_catalog.pg_get_expr(d.adbin, d.adrelid) AS column_default
FROM pg_catalog.pg_attribute AS a
JOIN pg_catalog.pg_class AS c ON c.oid = a.attrelid
JOIN pg_catalog.pg_namespace AS n ON n.oid = c.relnamespace
LEFT JOIN pg_catalog.pg_attrdef AS d
       ON d.adrelid = a.attrelid AND d.adnum = a.attnum
WHERE n.nspname = 'public' AND c.relname = 'pinterest_pins'
  AND a.attnum > 0 AND NOT a.attisdropped
  AND a.attname IN ('id', 'movie_id', 'board_id', 'pin_type', 'platform',
                   'template', 'retry_count', 'last_error',
                   'cost_estimate_usd', 'api_environment')
ORDER BY a.attnum
LIMIT 11;
```

Expected: at most ten named columns; compare to the retained snapshot and authenticated deployed DDL. Specifically distinguish pre-existing retry_count/last_error from proposed cost_estimate_usd/template changes. This does not read last_error text or other application values. Matching effects establish schema state at observation time, not the responsible migration.

### Q4 â€” Relation constraints, including uniqueness keys

```sql
SELECT con.conname AS constraint_name, con.contype AS constraint_type,
       con.convalidated, con.condeferrable, con.condeferred,
       pg_catalog.pg_get_constraintdef(con.oid, true) AS definition
FROM pg_catalog.pg_constraint AS con
JOIN pg_catalog.pg_class AS c ON c.oid = con.conrelid
JOIN pg_catalog.pg_namespace AS n ON n.oid = c.relnamespace
WHERE n.nspname = 'public' AND c.relname = 'pinterest_pins'
ORDER BY con.conname
LIMIT 129;
```

Expected: capture primary/foreign/check/unique constraints on this one table and compare old `(movie_id,pin_type,platform)` with proposed `(movie_id,pin_type,template)`. Their keys differ. More than 128 rows is incomplete; stop rather than silently truncate. Do not read movie/board rows or change constraints.

### Q5 â€” Supporting and independent indexes

```sql
SELECT ic.relname AS index_name, i.indisunique, i.indisprimary,
       i.indisvalid, i.indisready,
       pg_catalog.pg_get_indexdef(i.indexrelid) AS definition
FROM pg_catalog.pg_index AS i
JOIN pg_catalog.pg_class AS tc ON tc.oid = i.indrelid
JOIN pg_catalog.pg_namespace AS n ON n.oid = tc.relnamespace
JOIN pg_catalog.pg_class AS ic ON ic.oid = i.indexrelid
WHERE n.nspname = 'public' AND tc.relname = 'pinterest_pins'
ORDER BY ic.relname
LIMIT 129;
```

Expected: at most 128 index definitions with keys/predicates/uniqueness and readiness. Record invalid/unready entries without rebuilding or dropping anything. No table scan, counts, duplicate-group query, NULL-value query or query-plan workload is required for the initial applied-state observation.

## Revision ancestry and attribution: required companion evidence

**There is no ancestry SELECT in this plan.** Alembic's standard version table stores current heads, not a complete application journal, parent graph or source checksums. No migration-history table with a verified contract was identified, so querying a guessed history table would invent evidence. Do not query broad logs/audit tables without additional named scope.

Request from the deployment/migration custodian, offline:

1. Immutable release/image/artifact identity and the actual deployed revision source files, with hashes and revision/down_revision/depends_on declarations, paired to the target and collection/release time. Specifically request authentic source for `20241027_add_pinterest_columns`, if ever shipped, plus its asserted parent and the relevant ancestry closure; recover the deployed Pinterest creation and 4301165dabd9 source for parity.
2. Existing approved migration execution receipts, including failed/rolled-back runs, upgrades, downgrades and stamps; owner statement about manual SQL/schema changes; environment coverage/time range. A missing record is not proof of non-application.
3. Owner-authoritative draft classification (active, abandoned or superseded) and intended parent, backed by the approved source/review record rather than a guess from current head/date. If the draft never had an approved parent, report that fact instead of inventing one.

Compare those supplied artifacts offline against Q2 and Q3â€“Q5: recover source declarations as text/AST only; do not import the broken migration or run Alembic. A current head can imply ancestry only within an authenticated, unambiguous deployed graph. Even valid ancestry does not authenticate executed bytes without the matching deployment records; a downgraded revision can be historically applied while no longer installed. Schema similarities alone cannot attribute DDL to the draft.

Applied-state dispositions after a later approved observation:

- Exact ID in version rows: stamped/current marker confirmed for that target; execution/source attribution still requires receipts.
- Authenticated descendant plus execution receipts: ancestor application may be confirmed for that named target/time, subject to stamp/manual-change reconciliation.
- No marker and no distinctive schema effects: currently not observed; historical/global applied state stays UNKNOWN without complete custodian evidence.
- Proposed effects without trustworthy source history: schema drift/manual-or-other-source attribution UNKNOWN; no repair authorized.
- Conflicting/missing records or incomplete environment coverage: UNKNOWN; keep P1-05 open.

The smallest inspection can narrow current state, but cannot guarantee both objectives without external source/journal evidence. No backup/restore, migration/rollback qualification or P1 gate is passed merely by obtaining these SELECT results.

## Specific authorization request â€” no execution yet

**First requested approval (no database access):** authorize the database/deployment custodian to provide existing sanitized target identity, connection-method identifier/access-policy attestation, current version/schema receipts and authentic deployed source/execution records for the affected revision/parent and related Pinterest schema. Do not send secrets. This can be provided as existing records; no new connection, restore or account is implied.

**Subsequent exact collection approval, only after target details are supplied:**

> I authorize [named operator/custodian] to use existing approved [client/service-profile/route identifier] with existing [metadata-read role identifier] against exactly [environment, attested instance/endpoint, database], schema [public or separately reviewed replacement], during [window], for one session of at most 60 seconds. Scope is the disclosed read-only repeatable-read transaction envelope and Q0, Q1a, Q1b, Q2, Q3, Q4 and Q5 only, with the stated time/output limits. Stop on mismatch, non-read-only state, privilege excess, error, contention or incomplete evidence. Export only sanitized version/schema metadata and provenance receipts to [approved evidence destination]. No DML/DDL, migrations/stamps, role/grant changes, credentials/accounts, Docker changes, application-row reads or deployment. No automatic retries or alternate targets.

The bracketed target/operator/method fields are currently UNKNOWN, **not executable placeholders or blanket production authorization**. If no qualifying existing access method/role exists, remain BLOCKED; do not create one under this request. No database connection may occur until the fully identified exact scope receives separate approval. Production deployment remains NO-GO regardless of inspection approval.

## Validation and disposition

Document/source preservation checks only; no SQL parser/server validation or PostgreSQL result is claimed. PostgreSQL syntax is prepared for review against the owner-confirmed installed version (historical metadata reports PostgreSQL 16.14, not necessarily current). No regression or Phase 51â€“52 diagnostic suite was rerun. SQL must receive custodian review before any later execution; unsupported query/settings behavior stops collection, not permission for fallback probing.

Protected migration fingerprint remained unchanged. Prior reports/registers/evidence were not rewritten. Native Narrator acceptance remains outstanding; Phase 48 automated evidence is unaffected. P1 resolved: 0; P1 remaining: 9. **INSPECTION PLAN BLOCKED on target/method/provenance authority; SQL PREPARED; APPLIED STATE UNKNOWN; PARENT UNRESOLVED; PRODUCTION UNCHANGED; DEPLOYMENT NO-GO.**


## Authorized existing-evidence collection â€” 28 October 2026

**Execution plan remains BLOCKED.** The owner authorized local configuration-documentation/retained-record collection only. This addendum narrows historical target identity without guessing a current endpoint or granting connection permission. The earlier UNKNOWN fields mean the exact executable target and currently authorized access method; they remain unresolved. No database connection, SQL, Docker command or script execution occurred. Existing configuration was read as text only; no secret environment files, runtime settings imports or credential stores were opened. No production data rows were read.

### Verified historical service identity; current database name unverified

Retained Phase 9 `production-initial.json` and the Phase 9 final preflight identify the historical production stack as Compose project **indian-ott-tracker**, PostgreSQL service/container **postgres / indian_ott_postgres**, postgres:16, with database volume **indian-ott-tracker_ott_postgres_data**. The retained observation dates are 24 October 2026, not a fresh live verification. Current daemon/resource liveness was not checked.

Read-only text extraction from root `docker-compose.yml` confirms service postgres, container_name indian_ott_postgres, and `POSTGRES_DB: ${POSTGRES_DB:-ott_tracker}` (line 11). **ott_tracker is a configured fallback, not a verified effective database name.** POSTGRES_DB may override it; neither the override nor a live connection was consulted. The Compose source alone does not establish current deployment parity, an authoritative server endpoint or a running instance. No connection URI/password/token was collected or published. The separate Antigravity checkout was not assumed to be authoritative or used as a replacement target.

**DATABASE TARGET UNKNOWN for a current executable observation; ENVIRONMENT PRODUCTION as identified by the historical deployment records.** No staging/development/backup environment was promoted to authority. Required missing target evidence: custodian confirmation of the current instance identity and exact effective database name/schema/version-table schema, plus identification of all other relevant environments that might have executed or stamped this draft. The known logical production service is not a substitute for that confirmation.

### Historical access method found; existing approved read-only access unresolved

The retained Phase 9 `production_readonly.py` is a source artifact, not executed here. It describes host Docker exec into **indian_ott_api**, then Python SQLAlchemy with NullPool, using the already configured in-container database URL, a short connect timeout and explicit BEGIN READ ONLY/timeouts; the retained result records transaction_read_only=on. No configured URL was evaluated, copied or exposed. No Docker process was invoked.

This identifies the **historical method family**, not a currently approved metadata-only credential or least-privilege route. A transaction marked read-only does not prove its underlying application role lacks write privileges. Current credential/role identity, permissions, transport/TLS identity and authorization are UNKNOWN. The old collector includes broader operational metadata and is **not approved for re-execution** under the proposed narrow Q0â€“Q5 scope. Current restrictions forbid Docker changes; this evidence collection did not use Docker at all. Any future Docker-mediated access would need explicit named authorization and an independently reviewed narrow collector; it is not implied by identifying the old source.

**READ-ONLY ACCESS METHOD UNKNOWN** in the sense required to authorize a current connection. Missing: custodian-approved existing client/service-profile/route identifier, exact existing metadata-read role and access-policy attestation, target/transport binding and approved collection operator/window. Do not create credentials/accounts/grants or reuse the application's configured connection just because it exists.

### Existing source and execution evidence

Reuse Phase 52's already completed canonical-source analysis rather than repeat history/graph searches. `ops/tv-series-phase52/canonical-comparison.json` binds the related committed Pinterest creation migration a1b2c3d4f5e6 to commit **aa13a7c57ac6a12cb4c4b8bb0d9ea2c782cbc6c1** and SHA-256 `d923f1635616c597d5cae9527d5072de26171e3968ba67ce12300562f9cc52da`. This is a verified related local source anchor, **not proof that this commit/image is the current deployment or the authority for the untracked draft**. The draft has no established canonical committed/deployed source or real parent. CANONICAL MIGRATION SOURCE remains PARTIAL.

Historical records are AVAILABLE: Phase 9 production version observations c13a2026dream; matching retained schema/version artifact receipts; synthetic schema-only rehearsal to s01a2026series; and the previously reviewed older backup metadata at f1a4c8d20501. The production observation is not a receipt executing this draft; the QA rehearsal is explicitly synthetic and not a production upgrade. None establishes that revision 20241027_add_pinterest_columns was applied, stamped, downgraded or never applied. **Affected-draft authoritative execution receipts: UNAVAILABLE in the reviewed evidence; APPLIED STATE UNKNOWN.** This is not a claim that no such receipt exists elsewhere.

The historical schema's retry_count/last_error, old platform-based uniqueness and api_environment/source mismatch retain their Phase 52 interpretation. No repeated schema scan, backup extraction/restore, SQL or new static graph diagnostic was run to manufacture additional certainty. Current revision ancestry still needs actual deployed source artifacts and owner execution/stamp/manual-change records; SELECT alembic_version alone cannot supply the parent.

### Collected sanitized evidence and remaining approval boundary

`ops/tv-series-phase53/sanitized-evidence.json` records only allowlisted service identifiers, historical-vs-current distinctions, source anchors, gaps and hashes. `plan-before-evidence-collection.md` preserves this plan before the addendum. No passwords, tokens, secret-containing connection strings, application row values or credential-store contents are included. Source documents are referenced, not copied wholesale into the sanitized receipt. Fingerprints bind local artifacts, not custodial authorship or current deployment identity.

**Next approval request:** have the custodian provide the exact effective database name/current instance attestation, existing metadata-read route/role policy and authentic deployed source/execution receipts. This existing-evidence approval is consumed only for local collection; it is **not approval for a connection**. Once those fields are supplied, request separate authorization naming that exact target, operator and method for the disclosed read-only Q0â€“Q5 inspection and transaction envelope. Do not connect while fields remain UNKNOWN. No repair, migration, stamp, account creation, Docker change, backup restore or deployment is authorized.

Database connections **0**; SQL executed **0**. Only this report and new Phase 53 evidence files were written. Protected source fingerprint remains `4076ad4b2a873ee32e55b42115da7bb6ba770886ce94fcf8b3095d21bee14079`; previous evidence/source/configuration remained unchanged. No regression tests rerun for this documentation-only collection. Nine P1 blockers remain open; native Narrator acceptance outstanding. Production UNCHANGED; deployment NO-GO. Stop after evidence collection.


## Newly attempted live Docker metadata inspection â€” 28 October 2026, 22:43 SGT

**DOCKER METADATA INSPECTION BLOCKED by engine API access denial.** This supersedes the previous NOT ATTEMPTED live-inspection disposition only; historical/default identifiers are not promoted to verified current values.

Authorization accounting: the prior collection turn did not attempt live Docker inspection. Its visible authorization named existing local configuration documentation and retained records; the agent interpreted that as artifact-only collection and did not treat it as permission for a Docker API request. The owner now states earlier Docker metadata authorization existed and explicitly directs the narrowly scoped live inspection. Receipt of this current authorization is confirmed. No claim is made about unretained authorization messages; the earlier conservative interpretation is not evidence that an authorized inspection actually ran.

New actions: located the installed Docker CLI, read its configured context with `docker context show`, then attempted **one** formatted `docker container inspect indian_ott_postgres --format ...` call. The format selected only container ID/name/image/status, Compose project/service labels and mount metadata; it did not request environment values or credentials. The planned subsequent non-secret POSTGRES_DB-only request was **not reached**. No full inspect/environment dump was printed or stored.

Observed configured context: **desktop-linux** (local CLI configuration, not successful engine identity verification). The container inspection exited 1 with the exact error:

```text
permission denied while trying to connect to the docker API at npipe:////./pipe/dockerDesktopLinuxEngine
```

Thus no current container identity, Compose project, database name or volume metadata was returned. The confirmed blocker is API permission denial in this execution context; the evidence does not distinguish sandbox restrictions, pipe ACL/host account permissions or another access-control cause. It does not prove Docker is stopped, the container is absent, or the historical/default identifiers are current. No elevated retry, permission adjustment, daemon/context switch, alternate client or docker exec was attempted after the denial.

Sanitized fresh receipt: `ops/tv-series-phase53/docker-metadata-inspection.json`. It records the attempt/time/context/error and zero database connections/SQL, without secret environment values. Earlier evidence files and manifests remain historical and unchanged.

Current results: container identity UNKNOWN; Compose project UNKNOWN; database name UNKNOWN; database volume UNKNOWN. Database read-only access NOT AUTHORIZED. Database connections 0; SQL executed 0. No Docker resources/volumes, protected migrations/configuration, credentials/accounts or production data were changed or accessed. Only the new receipt and this report addendum were written. Production UNCHANGED; deployment NO-GO.

**Smallest specific next action:** authorize retrying the same formatted read-only Docker metadata inspection through the supported elevated tool-permission path, or have the database custodian provide its sanitized output from an already authorized host account. No Docker permission/ACL/security change, resource action, docker exec, PostgreSQL connection or SQL is included. Do not supply credentials or raw inspect/environment dumps. Stop here pending that access remedy; no database name is inferred from the Compose fallback.


## One-time elevated Docker metadata inspection — actual results

The owner's explicit authorization for ONE elevated metadata retry was received and used once through `exec_command` with `sandbox_permissions=require_escalated`. Elevation was accepted; exactly one formatted `docker container inspect indian_ott_postgres --format ...` was executed. No alternative target, repeated inspection or alternate access method was used. Earlier access denial was not bypassed by changing ACLs, Windows permissions, Docker settings or daemon configuration.

New verified receipt at **2026-10-28T14:47:01.486714Z / 22:47:01.486714 SGT**:

- Container name: `/indian_ott_postgres`; state returned: running.
- Full container ID: `aa5bc4d0f9178f4880a5d67f91fed38faa34825425e28b3acb1db3e867994a8a`.
- Compose project label: `indian-ott-tracker`; Compose service label: `postgres`.
- Image reference: `postgres:16`; image ID: `sha256:33f923b05f64ca54ac4401c01126a6b92afe839a0aa0a52bc5aeb5cc958e5f20`.
- Explicit container-configured database name: **ott_tracker**, obtained solely by selecting the `POSTGRES_DB` entry in the Docker formatter. This is fresh metadata, not an assumption that the Compose fallback is active.
- Existing named volume: **indian-ott-tracker_ott_postgres_data**, mounted at `/var/lib/postgresql/data`, type volume, RW=true. RW is observed mount configuration, not permission to read/write/traverse its files; no volume contents were accessed.

Formatting returned only the allowed identity/image/status/Compose fields, selected mount references and POSTGRES_DB. It did not print or persist a full environment dump, credentials, passwords, tokens or connection strings. The selected non-secret name was validated as an identifier before writing evidence.

**Database-name verification boundary:** VERIFIED as the explicit setting on this currently inspected container. PostgreSQL entrypoint settings may differ from an already initialized volume's catalog; catalog existence, application connection resolution, current revision and schema cannot be established by Docker metadata alone. These remain unverified until a separately approved database inspection. No claim is made that the observed revision is c13 or that the draft was/was not applied. The production classification is supported by the retained deployment mapping and matching live service/volume/image identity, not by querying application data.

**Approved read-only database access route:** still UNKNOWN. Retained Phase 9 documentation describes a historical application-container-mediated collector with explicit read-only transactions, but does not establish a currently approved dedicated metadata-read role, credential policy, TLS/instance binding or reusable authorization. That historical script was not run; it uses docker exec and broader queries outside this authorization. No new role, credential or connection was created or tested. READ-ONLY DATABASE ACCESS remains NOT AUTHORIZED by this metadata-only approval.

Sanitized receipt: `ops/tv-series-phase53/docker-metadata-elevated-once.json`.

Receipt SHA-256: `33948a973ecf1dcef2f8d2855a7e97d0288729d04cd2ab84a38cbfdd3e75ea40`.


**Next approval boundary:** custodian supplies/attests an existing narrowly privileged read-only access route and operator for this identified service/configured database. Then obtain separate exact authorization for the proposed Q0–Q5 metadata SELECTs and read-only transaction envelope, bound to the verified instance/database and approved route. No docker exec, database connection, SQL or credential/role creation is implied by identifying these metadata fields. Source provenance/parent/execution receipts and nine P1 gates remain unresolved. Do not repair protected migrations or authorize deployment.

ELEVATED INSPECTION PASS; CONTAINER IDENTITY VERIFIED; COMPOSE PROJECT VERIFIED; DATABASE NAME VERIFIED (container configuration only); DATABASE VOLUME VERIFIED. DATABASE CONNECTIONS 0; SQL EXECUTED 0; DOCKER EXEC 0. Only the new sanitized receipt and this report were written. Production resources, volume data, configuration and protected migrations unchanged; production UNCHANGED; deployment NO-GO. Stop after evidence collection.


## Read-only access-route qualification — 28 October 2026, 22:49 SGT

**READ-ONLY ROUTE UNKNOWN; configured existing-role candidate IDENTIFIED as ott_user; read-only enforcement PROPOSED, not verified.** This supersedes the earlier lack of any role/transport metadata, but does not establish an approved database connection. No connection or SQL occurred.

### Newly verified non-secret configuration

One supported elevated, formatted Docker metadata read returned the same verified container ID `aa5bc4d0f9178f4880a5d67f91fed38faa34825425e28b3acb1db3e867994a8a`. It selected only identity, published port mappings and the non-secret POSTGRES_USER entry; no other environment values were returned. Actual mapping: **127.0.0.1:5433 → 5432/tcp**. Explicit configured role name: **ott_user**. Database remains **ott_tracker (configured)** from the prior live metadata receipt. Neither role existence nor privileges were queried. Receipt: `ops/tv-series-phase53/access-route-metadata.json`; assessment: `access-route-assessment.json`.

Root Compose text matches this loopback mapping and the role/database configuration defaults, but live metadata, not the defaults, supplies the observed identifiers. No network connection test was performed. Loopback binding limits transport exposure; it does not restrict a role to one database, establish TLS identity or prove read-only privileges.

Reviewed existing documentation and the prepared Q0–Q5 scope. `docs/dream-cast-production-readiness-20261015.md` explicitly names ott_user in a historical migration execution command. This is evidence of an existing documented role/method, not a permission to rerun it and not read-only qualification. The Phase 9 collector instead used the API container's configured connection with an explicit read-only transaction; its credentials were not evaluated or inspected. Neither historical method is reused: both rely on docker exec, which remains forbidden. The read-role design in Phase 12 is synthetic recovery infrastructure and explicitly does not establish a production reader role. No named production metadata-reader/service profile was found in the bounded documentation search; no claim is made that none exists outside it.

`Get-Command psql` found no executable on this session's PATH. This does not prove psql is absent from the whole host or custodian workstation. No client search in personal credential directories, installation, pg_service/pgpass file inspection, database-driver connection or fallback method was attempted.

### Required capabilities and limits

- **alembic_version:** an attested existing role needs SELECT on the exact `public.alembic_version` relation. Q2 reads version identifiers only, not full history. Current grants are UNKNOWN.
- **pg_catalog:** Q0/Q1/Q3–Q5 use built-in catalog functions/views. Catalog visibility is not an authenticated deployed revision graph and may be insufficient for role-policy verification. Current effective visibility/grants are UNKNOWN.
- **information_schema:** views filter results based on privileges. An empty result cannot establish absence without catalog cross-check and an attested visibility policy. No information_schema query was executed; Q0–Q5 already use the narrower built-in catalogs. No broad information_schema collection is required for the initial draft inspection.
- **TV objects:** the affected draft is Pinterest schema, not s01a2026series. Any optional TV-presence cross-check should be metadata-only and explicitly named, e.g. public.series_seasons, series_episodes, series_subjects, series_offers and series_availability_observations; no private series_user_state/progress/account or episode/application rows. Current presence/permissions remain UNKNOWN. Such an extra query is outside Q0–Q5 and requires a reviewed query amendment before execution, rather than expanding the connection scope silently.
- **Least-privilege clarification to Q1b:** can_select must be true for alembic_version; SELECT on pinterest_pins application rows is **not required** for catalog-only Q3–Q5 and must not be requested solely to make both SELECT flags true. Q1b's earlier blanket expectation of SELECT on both relations is superseded by this narrower interpretation. Preserve the query to record actual flags; any unnecessary privilege must be reviewed rather than upgraded automatically. No grants are changed.

The candidate host route can be pinned explicitly to port 5433 and dbname ott_tracker, with endpoint identity matched to the inspected container. It is not yet an approved safe read-only route: an existing role's CONNECT scope, membership/owner/superuser/write/security-definer privileges, authentication policy, applicable TLS identity and actual database binding require custodian attestation and later separately authorized verification. No secrets are needed in project documentation. Do not label ott_user a reader or attempt writes to test it.

### Proposed enforcement and exact future method

Preferred first method: **custodian provides existing sanitized current version/schema receipts plus authentic deployed migration source/execution/stamp records**, without opening any new connection under this phase. Existing Phase 9/older backups are too old to resolve the later draft's application. An already existing isolated restore could answer source-time state only if its target/source identity, snapshot coverage, immutable receipt and integrity are attested. It cannot certify changes after its snapshot or prove never applied globally. No currently qualified recent restore/replica is identified. Creating/restoring one or provisioning a reader is outside this scope.

If existing evidence is insufficient, preferred later live method is **custodian-operated existing host PostgreSQL client through the observed loopback mapping**, using an already-existing attested metadata-only role, never docker exec or the application connection by assumption. Proposed client invocation, documented only and NOT executed:

```text
psql -X -w --dbname="service=<EXISTING_CUSTODIAN_APPROVED_SERVICE> dbname=ott_tracker connect_timeout=5 application_name=otttracker_phase53_metadata options='-c default_transaction_read_only=on -c statement_timeout=5000 -c lock_timeout=1000 -c idle_in_transaction_session_timeout=15000'" --set=ON_ERROR_STOP=1
```

The service identifier is currently UNKNOWN; this is an exact method template, not a runnable/verified command. Its pre-existing approved definition must bind host 127.0.0.1, port 5433, approved existing role and database/transport identity. Do not create a profile/credential, inspect secret values or silently select a different host. If a service profile does not exist, obtain a separately reviewed existing client method; do not invent one. `-w` prevents password prompting and must fail rather than solicit/expose a credential. Existing authentication must be managed by the custodian. TLS must authenticate the instance where applicable; if the observed loopback path cannot meet the owner's identity/transport policy, remain BLOCKED rather than weaken TLS or change Docker.

Proposed transaction: BEGIN TRANSACTION ISOLATION LEVEL REPEATABLE READ READ ONLY; Q0 first verifies both read-only flags, target/role, limits and isolation; Q1 checks relation/role policy; only then Q2–Q5; always ROLLBACK/close. Read-only startup options plus explicit transaction are defense in depth, not proof that the underlying role can never write. They do not change grants or persistent configuration. Apply the existing 60-second total, 5-second statement, 1-second lock and 15-second idle limits, output caps and stop-on-error/mismatch rules. No default startup script, arbitrary SQL/function, DML/DDL or migration tool execution. As with any read transaction, normal access-share locks/resource load remain possible.

### Precise next approval request and outstanding details

First obtain the custodian's existing role/service-client identifier and permissions/visibility/target attestation, plus existing snapshot/source/execution receipts. Current authorization permits documentation/metadata investigation only; no database connection is authorized.

Once the missing service/role/operator/transport details are supplied, request approval for:

> ONE session by [named custodian] using [existing approved client/service identifier and existing metadata-read role], bound to verified indian_ott_postgres ID aa5bc4d0f9178f4880a5d67f91fed38faa34825425e28b3acb1db3e867994a8a via approved 127.0.0.1:5433 transport, dbname ott_tracker. Reconfirm instance and role policy through the approved mechanism; use the disclosed transient read-only startup options, explicit repeatable-read read-only transaction, Q0/Q1a/Q1b/Q2–Q5 only, then rollback/close within 60 seconds. Apply the SELECT privilege clarification above. Sanitize outputs to the approved receipt destination. Stop on mismatch/error/privilege excess. No docker exec, credentials/roles/grants/profiles creation, application rows, extra TV query, migrations, resource changes or deployment.

The bracketed operator, service/role policy and transport approval are unresolved; do not execute this template or connect while they remain unknown. Approval for this role-evidence collection is not approval to run its proposed command. If no qualifying existing role/client exists, report the missing prerequisite and obtain separate scope rather than provision one.

DATABASE CONNECTIONS 0; SQL EXECUTED 0; DOCKER EXEC 0. Only scoped Docker non-secret metadata was read; no secret values, production data or volume files were inspected. Protected source/configuration unchanged. Native Narrator remains outstanding; nine P1 blockers remain. Production UNCHANGED; deployment NO-GO. Stop after route preparation and request separate connection authorization.


## Safety-harness implementation addendum

External watchdog/evidence/prerequisite harness now prepared and mock-qualified: `ops/tv-series-phase53/inspection_runner.py`, runner SHA-256 `3c424c5157cb2bf6bf2d9f4205fb2109eadf1d93de110a3728a9996525251dcc`. Thirty distinct safety tests passed, zero failed; four overlapping output-format checks reverified. Full 30-second mock watchdog and nested-child termination passed. Container GNU timeout/sleep escalation, socket filesystem and sanitized default-file trust policy identified without any PostgreSQL connection or SQL. Evidence: `ops/tv-series-phase53/custodian-run-001/harness-preparation-summary.json`. This root contains MOCK/PREFLIGHT evidence, not an executed database inspection. The updated custodian procedure holds the exact new command/approval request. Earlier missing-watchdog/containment blockers are superseded; authentication/effective database/role privileges remain UNVERIFIED. No actual inspection, protected edit or deployment occurred. Separate explicit execution approval still required. Production UNCHANGED; deployment NO-GO.


## ONE authorized connection attempt — actual result, 29 October 2026 SGT

**INSPECTION BLOCKED by S1 privilege policy. No retry.** The owner explicitly authorized one guarded metadata attempt expiring 29 October 2026 00:15 SGT. At approval verification the UTC clock was 28 October 15:56:23 (23:56:23 SGT), within the window. SQL and runner hashes matched before the approval record was exclusively created under custodian-run-001. The verified runner alone was invoked once through supported elevation, with its 30-second overall deadline and independent container timeout; no standalone psql command or second connection was invoked.

Effective PostgreSQL database **ott_tracker** and session/effective role **ott_user** matched S0's explicit expected values. The observed database was primary, default_transaction_read_only=on, transaction_read_only=on and repeatable-read isolation. These are actual connection observations, not configured defaults. Client execution completed in 0.25 seconds within the budget; the full guarded operation was also within the window. No secrets or raw output were printed/persisted.

### Verified privilege findings and stop

Actual S1 boolean results:

- no_elevated_role=false: at least one checked elevated capability exists on the role or a membership-accessible role. The query combined superuser/CREATEDB/CREATEROLE/BYPASSRLS; it does **not** establish which specific flag or role caused this. Do not relabel this as a proven direct superuser result.
- no_database_create=false: effective CREATE privilege on this database exists.
- no_temp_privilege=false: effective TEMP privilege exists.
- no_public_create=false: public-schema CREATE privilege exists.
- no_scoped_write_or_owner=false: scoped relation ownership or at least one checked table/column write/administrative privilege exists; exact table/privilege was not collected.
- can_read_version=true: permission to SELECT the version table exists. **No version row was read.**
- scoped_relations_are_tables=true: no unexpected relation kind was detected among the existing scoped relations; this is not proof all TV relations exist.

The least-privilege policy failed. The SQL failure branch reached rollback/quit before S2–S6, so **Alembic revision UNKNOWN; TV-series columns/indexes/constraints NOT INSPECTED**. No unrelated schema or application-row results were collected. Empty output collections mean NOT REACHED, not absent tables or an empty version table. Applied state remains UNKNOWN; authoritative parent UNRESOLVED; nine P1 gates remain open.

### Exit-status limitation discovered

The underlying client returned exit 0 and the transport-level runner receipt labels status PASS, despite the explicit false S1 gate flags. That raw receipt is preserved unchanged. **PASS is not semantic inspection acceptance.** The companion inspection-assessment.json records final BLOCKED and the verified policy findings. The script's failed-policy branch has psql quit handling; the observed zero process status is a real limitation of relying on process exit alone. Raw stderr was intentionally withheld, so no exact warning text or unsupported diagnosis is invented. No code, SQL or approval fingerprint was altered to retry or force success. Before any future separately approved attempt, correct/review semantic classification and exit handling using local mocks/compatible client validation; no fix/execution is authorized by this result.

### Evidence and production safety

All new inspection evidence is confined to **ops/tv-series-phase53/custodian-run-001/**:

- owner-approval.json: exact owner authorization, expiration, runner/SQL hashes and target ID.
- execution-reserved.json: exclusive one-attempt reservation; preserve it to prevent reuse.
- execution-preflight.json: fresh non-connection target/utility/socket/HBA checks.
- inspection-receipt.json: original bounded execution receipt, sanitized identity/policy flags and output hashes; raw transport PASS must be read with the failed flags.
- inspection-assessment.json: authoritative overall BLOCKED classification, interpretation and original-receipt hash.

No passwords/tokens, full environment, secret DSN, raw SQL literals or raw client error output were stored or published. The runner's actual statement/lock/idle settings come from the fingerprinted script; the identity receipt verifies read-only/isolation but does not individually retain timeout values. No claim of a full successful schema inspection or historical attribution is made.

Database connection attempts **1**. SQL was executed only for the disclosed S0/S1 identity/privilege metadata and read-only transaction controls. No DML, DDL, migration/stamp, role/grant/configuration change, volume modification, container restart/provisioning, deployment or second attempt occurred. Protected migration retains its approved original fingerprint. Production UNCHANGED; deployment NO-GO.

**Stop after this single attempt.** Next work requires separate authorization: local harness semantic-status remediation, and custodian evidence identifying an existing suitably restricted role/route if available. Do not alter ott_user privileges, create a role, weaken S1, reuse this approval/reservation or reconnect. P1 applied-state/parent investigation remains blocked pending an approved suitable route/source receipts. Native Narrator acceptance remains outstanding.
