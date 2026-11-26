# Phase 53 — Custodian-assisted read-only PostgreSQL inspection

28 October 2026, Asia/Singapore. **INSPECTION PROCEDURE READY for owner/custodian review; SQL SCRIPT PREPARED. Execution NOT AUTHORIZED.** Role privileges UNVERIFIED. Database connections 0; SQL executed 0. Production UNCHANGED; deployment NO-GO.

## Deliverables and scope

Prepared after reviewing the existing Phase 53 plan and its metadata/route addenda:

- Transaction-scoped psql script: `ops/tv-series-phase53/custodian-readonly.sql`.
- Script SHA-256: `9af5140b04abf268579531eed74ae704ffab3b97c37293d104796feae022741d`.
- Sanitized result template: `ops/tv-series-phase53/custodian-evidence-template.json`, explicitly NOT_EXECUTED with no invented results.

This is a new proposed exact script scope. It includes the requested bounded TV catalog inspection, which earlier Q0–Q5 did not include. Earlier connection proposals do not authorize this script or its new scope. Neither psql nor a driver was invoked; no database connection, SQL execution, Docker inspection/exec, package installation or protected artifact modification occurred in this preparation.

## Target confirmation before any execution

The custodian must have separate explicit approval naming the operator, time window, existing client/service, role, target and script fingerprint. Known metadata from the preceding authorized inspection:

- Production PostgreSQL container `indian_ott_postgres`, ID `aa5bc4d0f9178f4880a5d67f91fed38faa34825425e28b3acb1db3e867994a8a`.
- Compose project `indian-ott-tracker`, service `postgres`.
- Configured database `ott_tracker`; host loopback endpoint `127.0.0.1:5433`, container port 5432.
- Volume `indian-ott-tracker_ott_postgres_data` at `/var/lib/postgresql/data`.
- Configured role candidate `ott_user`, whose existence/permissions are not established by its environment setting alone.

Before connecting, the custodian verifies these identities against their current approved operational records/metadata and the existing client's target binding. Use a trusted existing service/client route on the Docker host, not an arbitrary workstation's similarly numbered localhost port. Confirm that the route reaches this exact instance, uses dbname ott_tracker, has approved authentication/transport identity, and is not a proxy to another database. Do not inspect passwords, credential stores or full environment dumps to prove it. No new Docker inspection or client configuration change is granted by this preparation.

The configured database name is not proof of initialized-volume contents. After separate connection approval, the script's first transaction SELECT verifies database/login/effective role, primary status and read-only settings before reading revisions/schema. Database name alone cannot identify an instance; both the independent pre-connection attestation and the SQL identity gate are required. A changed container, uncertain route, replica, unexpected role/database or missing attestation means STOP before execution or immediately at the identity gate.

## Existing role and minimum privileges

The custodian must identify an **existing** role and supply an access-policy attestation. Do not automatically select ott_user because it is configured. Historical migration documentation used that name; it may be highly privileged. No qualifying metadata-reader role/service is currently verified. No role/grant/password/profile creation or alteration is authorized.

Minimum inspection need: CONNECT/USAGE appropriate to this database/schema, SELECT on public.alembic_version, and visibility of the specific built-in catalog definitions. No SELECT of Pinterest or TV application rows is needed. information_schema views are privilege-filtered; this script uses pg_catalog for scoped metadata instead, without inventing table absence from an empty information_schema view.

The script rejects superuser/CREATEDB/CREATEROLE/BYPASSRLS on the login or membership-accessible roles; database CREATE/TEMP and public-schema CREATE; scoped table ownership and table/column INSERT/UPDATE/DELETE/TRUNCATE/TRIGGER/REFERENCES capabilities; missing version SELECT; and unexpected relation kinds. Default PUBLIC TEMP privilege may fail this deliberately strict policy. **If any gate fails, stop; do not revoke grants, alter roles, SET ROLE, change the script or continue under privileged credentials.** Any policy exception or new reader provisioning requires separate review/authorization.

This is a bounded privilege check, not a proof of cluster-wide least privilege. It does not audit every other schema, function EXECUTE privilege/security-definer path, role's CONNECT rights on other databases or every membership policy. Custodian attestation of an existing metadata-only access route remains necessary. A read-only transaction constrains this transaction; **it does not establish that the login role itself is restricted to read-only privileges**, nor prevent another client using that role from writing.

## Transaction and automatic stop behavior

The file is a **psql script**, not generic SQL for an ORM/migration runner. Use an already available approved compatible psql client; it was not found on this session's PATH and will not be installed here. Candidate syntax targets PostgreSQL/psql 16. It has not been server/parser-validated; the custodian must review compatibility before approval. Any error exits through ON_ERROR_STOP; do not retry or bypass it.

1. Start psql with startup scripts disabled (`-X`), password prompts disabled (`-w`), ON_ERROR_STOP, and the existing approved credential mechanism. No password/DSN with secrets in commands, shell history, chat or evidence. The approved service route must set default_transaction_read_only=on and a short connect timeout before this script starts.
2. Pass only the non-secret expected_role and scope_approved flags. scope_approved is a human precondition, **not cryptographic proof of approval**. Set it true only after the exact owner approval and custodian target/role attestation exist. Missing/false approval flag or missing role exits before BEGIN.
3. Script executes `BEGIN TRANSACTION ISOLATION LEVEL REPEATABLE READ READ ONLY`, then transient `SET LOCAL` statement_timeout=5s, lock_timeout=1s, idle_in_transaction_session_timeout=15s and search_path=pg_catalog. These are transaction-local controls, not persistent settings or schema changes.
4. S0 emits one identity/settings record. Its automatic gate requires dbname ott_tracker, matching session/effective/approved role, primary status, default read-only on, transaction read-only on and repeatable-read isolation. Failure performs ROLLBACK and exits with status 3 before privileges/revision/schema inspection.
5. S1 checks scoped role/permission policy; failure performs ROLLBACK and exits with status 3 before revisions/schema inspection. Never infer pass from absence of an error alone: retain the boolean policy fields and process exit code.
6. S2 bounds the version table to 1–16 heads and stops on empty/oversized state. S3–S6 collect only the exact metadata described below. End with ROLLBACK and connection close. On SQL error/timeout, client must exit/close; any open transaction is rolled back on disconnect. Never leave a failed transaction open for interactive experiments.

No DDL, DML, temporary tables, advisory locks, extensions, schema changes, application-row reads or migration/Alembic commands appear in the script. Only SELECT, BEGIN/SET LOCAL/ROLLBACK and psql control commands are used. Ordinary metadata SELECTs can still consume resources and acquire normal access-share locks; the procedure does not claim zero operational impact. Custodian enforces a 60-second overall window, captures error/exit status and closes only this own connection on timeout; no other session/process is stopped.

## Minimal evidence collected

- **S0:** current_database, session_user/current_user, server version, transaction/default read-only flags, isolation/timeouts, primary/replica and observation time. No IP/hostname/password/token query.
- **S1:** boolean elevated/ownership/write/create privilege policy and ability to SELECT version data; no account rows or unrelated role names are exported.
- **S2:** current version heads only. Multiple heads are recorded for review, not resolved or stamped.
- **S3:** presence/kind and SELECT flag for exactly public.alembic_version, pinterest_pins, series_subjects, series_seasons, series_episodes, series_release_events, series_offers, series_availability_observations and series_offer_decisions.
- **S4:** column name/type/default/nullability for the seven named TV relations and the nine relevant Pinterest columns (movie_id, board_id, pin_type, platform, template, retry_count, last_error, cost_estimate_usd, api_environment). No last_error text or other column **values** are read.
- **S5/S6:** constraints and indexes, including definitions, keys, validity/readiness and uniqueness for those eight application relations. Referenced movie/board table definitions may appear in FK text, but no rows or unrelated catalog inventory is requested.

The current invalid draft concerns Pinterest; including pinterest_pins is necessary to compare the disputed schema effects. TV checks cross-check relevant s01 schema presence; this is not an exhaustive 25-table TV audit or proof of the whole schema. Private user/progress/account data is excluded. A missing TV relation is recorded, not created. No missing relation is assumed absent where identity/catalog visibility is unverified.

Column output is capped at 513 rows (512 accepted), constraint/index outputs at 257 each (256 accepted). Reaching a cap makes that result INCOMPLETE, even if the script later prints COMPLETE; the final marker means the read-only script reached rollback, not acceptance of evidence. Custodian stops any further inspection and requests a revised scope rather than treating truncated output as a pass. Do not substitute unbounded queries.

## Applied-state and parent interpretation

The affected revision remains `20241027_add_pinterest_columns`, with unresolved `<previous_rev>` and protected SHA-256 `4076ad4b2a873ee32e55b42115da7bb6ba770886ce94fcf8b3095d21bee14079`. This preparation neither imports nor repairs it.

Alembic version rows store **current heads**, not complete applied history or source-byte fingerprints. A matching marker confirms a stamp/current marker, not independently that these file bytes executed. An absent marker does not prove never applied: descendants, downgrades, stamps or manual DDL remain possible. Matching columns/indexes cannot attribute a change to this draft. No ancestry SQL/history table is invented.

The custodian must pair outputs with authentic deployed migration files/release hashes, actual down_revision/depends_on closure, execution/stamp/downgrade/manual-change receipts and relevant-environment coverage. Those records are needed to establish historical application and the authoritative parent. Otherwise report applied state UNKNOWN and parent UNRESOLVED even if every read-only check succeeds. No gate is cleared by the script's completion alone.

## Sanitized evidence record

Copy `custodian-evidence-template.json` only after separate approval. Keep its status NOT_EXECUTED until an actual run. Record approval/operator/environment aliases, script hash, time, target-ID/route attestation, expected-role match, identity/privilege gate booleans, current heads, scoped metadata attachments/hashes, output-cap/incompleteness status, rollback/exit code, sanitized errors and companion source/execution receipts. Use NOT_RUN/UNVERIFIED for unobserved fields; no invented results.

Capture exact database/role identifiers only in the approved restricted custodian receipt where required to verify identity; share aliases/match verdicts in project summaries. Exclude passwords/tokens, secret DSNs, full environments, personal IP/host/user information, unrelated role lists, application data and raw unreviewed client logs. Review generated default/index/constraint text and errors for sensitive custom literals/paths before release; redact irrelevant secrets while marking any evidence limitation. Do not change original protected operational logs. Template fields databaseConnections/sqlExecuted are counters to update only from the real run, not historical observations.

## Precise approval request — execution still blocked pending details

> Authorize ONE custodian-run metadata inspection using script SHA-256 9af5140b04abf268579531eed74ae704ffab3b97c37293d104796feae022741d, named operator [custodian], existing approved compatible client/service [identifier] and existing attested metadata-only role [identifier], at [window], against attested production container aa5bc4d0f9178f4880a5d67f91fed38faa34825425e28b3acb1db3e867994a8a / approved 127.0.0.1:5433 route / database ott_tracker. Scope: disclosed transient read-only startup configuration, BEGIN/SET LOCAL, S0–S6 catalog/version SELECTs, automatic fail-closed gates, ROLLBACK/close within 60 seconds and sanitized receipt at [approved destination]. No docker exec, writes, DDL, migration/stamp, account/grant/profile changes, extra queries, new resource or deployment; stop on any mismatch, error, privilege failure or incomplete evidence.

The operator, approved existing role/client/service, transport attestation/window and evidence destination still require confirmation. Do not auto-fill them from application credentials. If no qualifying existing route exists, leave execution BLOCKED rather than create one. **Explicit separate approval is required before any connection; preparation approval is not execution approval.**

## Preparation verification and release status

Only static preparation checks were performed: required transaction controls/gates present; no executable DDL/DML/exec commands; template valid JSON and NOT_EXECUTED; source file fingerprint unchanged. No PostgreSQL/psql syntax execution or privilege verification is claimed. No application regression suite was rerun for this documentation/tooling-only preparation. Existing Phase 48 evidence and native acceptance gate unchanged; nine P1 blockers remain. Protected artifacts UNCHANGED; production UNCHANGED; deployment NO-GO.


## Owner custodian designation and execution-scope verification

The owner explicitly designates themself database custodian. **Custodian: Owner.** No additional custodian identity is required. This instruction authorizes preparation/verification only, not a connection or execution. The following findings refine the preceding proposed procedure without changing the SQL file or authorizing its use.

### Client and role determination

New non-connecting client checks found no psql or pg_config on PATH and no psql.exe beneath the existing standard directories checked: `C:\Program Files\PostgreSQL`, `C:\Program Files (x86)\PostgreSQL`, `C:\tools\pgsql\bin`. This is a bounded filesystem check, not proof that a client is absent from the entire host or the owner's other approved environment. No personal credential/profile directories were searched and no client was installed or started.

Package metadata identifies existing host Python client libraries psycopg 3.2.12, psycopg2-binary 2.9.12 and SQLAlchemy 2.0.51. Reading installed distribution metadata does not open a database. These are not compatible direct executors of this psql control script: `\if`, `\gset`, `\echo` and `\quit` require psql handling. No adapter, alternate collector or automated fallback was created or used. Do not feed this file to a driver, omit its guards or assume a psql binary inside Docker is an approved host client. docker exec remains outside the approved preparation scope.

**CLIENT UNKNOWN for the prepared inspection. ROLE IDENTIFIED as configured candidate ott_user; ROLE PRIVILEGES UNVERIFIED.** psql itself does not choose a safe database role. The proposed approved client/service must explicitly bind the role, and S0 must match it to both session_user/current_user. Do not inherit an ambient PGUSER, use an OS-name default, prompt for a secret or assume ott_user is a metadata-reader. Historical use in migration documentation prevents presenting that name as established least privilege. No role/query/credential check was performed.

### Target binding and privilege suitability

The previously verified Docker mapping establishes the proposed endpoint/container association at its observation time; target database is configured ott_tracker, production container ID `aa5bc4d0f9178f4880a5d67f91fed38faa34825425e28b3acb1db3e867994a8a`, project indian-ott-tracker, volume indian-ott-tracker_ott_postgres_data. No new Docker operation was needed or performed here. **TARGET BINDING remains UNVERIFIED end to end** because no approved existing client/service authentication/transport configuration or PostgreSQL identity has been attested/tested. The owner's target designation identifies intent but does not prove that any unspecified client's connection reaches it.

Before execution, the owner must identify an existing compatible client path/service binding on the intended Docker host and attest endpoint 127.0.0.1:5433, database ott_tracker, explicit existing role and approved authentication/transport identity. Do not submit passwords/DSNs with secrets. No connection can be attempted merely to discover which role it chooses. If a qualifying existing client/role is unavailable, remain BLOCKED; no installation, role/grant/profile change or alternative access method is implied.

Role suitability cannot be established conclusively without trusted existing role-policy records or a separately approved S0/S1 observation. If those records are unavailable, a future approval can permit **only the existing script's guarded attempt**, whose S1 must fail closed rather than continue under an unsuitable role. No policy exceptions are granted: elevated/owner/write/create/TEMP capabilities cause rollback/exit. If ott_user fails, stop and report the exact boolean policy failure; do not switch roles or alter grants. A read-only transaction restricts that session, not the credential across other sessions/databases.

### Script review and prerequisite stops

Script remains byte-identical: SHA-256 `9af5140b04abf268579531eed74ae704ffab3b97c37293d104796feae022741d`. Static statement/control review confirms only scoped catalog/version SELECTs plus BEGIN/SET LOCAL/ROLLBACK and psql controls; no DDL/DML, temp tables, advisory locks, extension installation, docker exec, application-row reads or schema modifications. Objects remain the explicit public version/Pinterest/seven-TV relation allowlist. No database-wide role list or application values are exported. PostgreSQL parser/runtime compatibility is still NOT TESTED.

Explicit BEGIN READ ONLY/repeatable read, 5-second statement timeout, 1-second lock timeout, 15-second idle-in-transaction timeout and ON_ERROR_STOP are present. Missing expected_role or false/missing scope_approved exits before BEGIN. Identity or privilege failure automatically rolls back and exits before revision/schema collection. Empty/oversized version state exits before schema collection. SQL error/timeout must exit/close the client, causing transaction rollback. Custodian records actual exit and rollback/disconnection outcome.

**Not every prerequisite is machine-verifiable in the file:** operator approval, client/service authenticity, pre-connection instance binding, role-policy attestation, overall wall-clock limit, evidence sanitation and output-cap acceptance require the owner/approved client launcher. scope_approved=true is not proof that these happened. Metadata output caps flag incompleteness for custodian review; they are not automatic cap-failure gates in this version. The final COMPLETE echo alone is never full acceptance. Therefore **SQL SCRIPT BLOCKED for execution until external prerequisites are satisfied**, despite its passed static scope review. Do not claim unconditional fail-closed execution readiness or bypass these prerequisites by setting a flag.

### Shortest practical window and destination

Propose **one 30-second overall observation attempt** after approval: connection timeout 5 seconds; statement 5 seconds; lock 1 second; idle 15 seconds. These small catalog queries should ordinarily be brief, but no latency measurement or successful run is claimed. The existing 60-second proposal is superseded by this stricter 30-second proposed window. No automatic retry, window extension or parallel session. A trusted existing custodian client/launcher must enforce the wall-clock ceiling or the owner must terminate only this own client promptly; no new watchdog/helper is prepared or run here. If no reliable overall deadline mechanism is available, execution stays BLOCKED rather than claiming enforcement from statement_timeout alone.

Exact proposed evidence destination: **`ops/tv-series-phase53/custodian-run-001/`** in this repository, absolute root `C:\Users\anadh\Development\indian-ott-tracker\ops\tv-series-phase53\custodian-run-001`. Not created as a completed-run artifact. After separate approval, proposed contents: `receipt.json` copied from custodian-evidence-template.json and filled with actual observations; `metadata-sanitized.txt` with S0–S6 outputs; `errors-sanitized.txt` if needed; `manifest.json` binding script/output hashes and exit/rollback state. Do not include credential-bearing commands, full environment, raw unreviewed logs or unrelated data. Keep operator/role details restricted as appropriate; share aliases/verdicts in public summaries.

### Exact bounded execution approval request

Before approval can be operational, provide only the **non-secret existing compatible psql path/version, existing service/role identifier and target/transport attestation**, plus a reliable 30-second client deadline method. Current configured role candidate is ott_user; its policy remains unverified. No new client, role or credential creation is requested.

> I, the owner and custodian, explicitly authorize ONE guarded inspection attempt using the unchanged custodian-readonly.sql SHA-256 9af5140b04abf268579531eed74ae704ffab3b97c37293d104796feae022741d, through my confirmed existing compatible client [path/version], existing approved route [service identifier], role [explicit existing identifier] to production indian_ott_postgres ID aa5bc4d0f9178f4880a5d67f91fed38faa34825425e28b3acb1db3e867994a8a, project indian-ott-tracker, endpoint 127.0.0.1:5433, database ott_tracker, during [start time]. I confirm the route/transport identity and preconditions. Use psql -X -w, disclosed transient read-only startup settings, expected_role bound to that role and scope_approved=true only for this approval; run exactly the prepared read-only transaction and S0–S6 with fail-closed identity/privilege/version gates, then ROLLBACK/close. Maximum 30 seconds using [confirmed existing deadline mechanism]; no retry. If role policy fails, stop without collecting further version/schema metadata. Record only sanitized actual evidence under ops/tv-series-phase53/custodian-run-001/. No docker exec, role/credential/grant/profile changes, DDL/DML, migrations/stamps, extra query, installation, resource change or deployment.

The unresolved bracketed client/route/deadline details cannot be guessed or waived. This is a request, not current execution authorization. No connection occurs until the owner supplies those details and separately explicitly approves the exact attempt. If existing role policy is already known inappropriate, do not attempt merely to reproduce the failure.

Evidence of these preparation checks: `ops/tv-series-phase53/custodian-designated-scope.json`. Only this addendum and that new scope record were written; SQL/evidence template and protected migration remain unchanged. Database connections 0; SQL executed 0; role privileges UNVERIFIED. Production UNCHANGED; deployment NO-GO. Stop pending separate execution authorization.


## One authorized client-version check — 28 October 2026, 23:09 SGT

Client availability is now **YES inside the verified production container**. A read-only formatted identity inspection confirmed exact container ID `aa5bc4d0f9178f4880a5d67f91fed38faa34825425e28b3acb1db3e867994a8a`, name indian_ott_postgres, Compose project indian-ott-tracker and service postgres before the authorized exec. The ONE executed command was exactly `docker exec indian_ott_postgres psql --version`. It returned exit 0 and **psql (PostgreSQL) 16.14 (Debian 16.14-1.pgdg13+1)**. No other docker exec command was run.

Receipt: `ops/tv-series-phase53/client-version-once.json`. The version invocation does not connect to PostgreSQL, authenticate, execute SQL or verify role permissions. Host psql availability remains unresolved; finding an in-container client does not authorize running the inspection through it or change the proposed host-loopback route into a socket route. No script was transferred or executed, no credential used, and no container/volume/configuration/protected artifact changed. Database connections 0; SQL executed 0. Stop after this version check. Any database connection, different exec command, script-input method, role/target/deadline binding or actual inspection requires separate explicit authorization. Production UNCHANGED; deployment NO-GO.


## Final static preflight — existing container client, preparation only

**CLIENT VERIFIED:** psql 16.14, by the preceding authorized version-only check. No new Docker command, connection, client execution or SQL occurred in this preflight. **ROLE UNVERIFIED; TARGET BINDING UNVERIFIED at the PostgreSQL socket/role level. SCRIPT STATIC VALIDATION PASS within the stated metadata scope. READ-ONLY ENFORCEMENT PREPARED. Exact candidate execution command PREPARED, not approved or runtime-qualified.**

Script remains unchanged at SHA-256 **`9af5140b04abf268579531eed74ae704ffab3b97c37293d104796feae022741d`**. Reviewed every statement class: psql variable/control/output settings; BEGIN READ ONLY; SET LOCAL transaction limits/search_path; S0 database/role/settings identity SELECTs; S1 built-in scoped role/table privilege predicates; S2 version-bound check and version-row SELECT; S3 explicit relation presence; S4 scoped catalog column definitions; S5/S6 scoped catalog constraints/index definitions; ROLLBACK. There are no DDL/DML/migration/application-value reads, temporary tables, extensions, advisory locks, arbitrary executable SQL inputs or secret-configuration queries. expected_role is SQL-literal quoted through psql, not interpolated as executable SQL. Server/parser validation remains NOT PERFORMED; static review is not a runtime success.

Identity gate requires expected database/role, primary status, transaction/default read-only and repeatable read. Privilege gate rejects elevated roles, ownership, scoped writes and CREATE/TEMP capabilities; missing version privileges and unexpected relation kinds stop before version/schema collection. ON_ERROR_STOP prevents continuation after SQL errors. Transaction uses statement_timeout 5s, lock_timeout 1s and idle_in_transaction timeout 15s. Read-only transaction enforcement does not prove the role is intrinsically read-only. ott_user is explicit, but its privileges/authentication are not assumed valid; a failed gate ends the attempt with no role switch or grant modification.

### Exact proposed invocation — DO NOT RUN before separate approval

A full argument vector is stored in `ops/tv-series-phase53/final-execution-spec.json`. Shell-readable equivalent, with stdin supplied from the unchanged host script through a pipe:

```text
docker exec -i aa5bc4d0f9178f4880a5d67f91fed38faa34825425e28b3acb1db3e867994a8a env -i PATH=/usr/lib/postgresql/16/bin:/usr/bin:/bin PGPASSFILE=/dev/null PGCONNECT_TIMEOUT=5 "PGOPTIONS=-c default_transaction_read_only=on -c statement_timeout=5000 -c lock_timeout=1000 -c idle_in_transaction_session_timeout=15000" timeout --signal=INT --kill-after=1s 23s psql -X -w --host=/var/run/postgresql --port=5432 --username=ott_user --dbname=ott_tracker --set=ON_ERROR_STOP=1 --set=expected_role=ott_user --set=scope_approved=true --file=-
```

This is a **new proposed exec scope**, not reuse of the version-only authorization. Immutable container ID binds the Docker exec target; no container name fallback is allowed. `env -i` discards inherited libpq/service/password settings; the explicit environment has no credentials. `PGPASSFILE=/dev/null` and -w prevent password-file lookup/prompts; no password, token, secret DSN or alternate credential is supplied. -X prevents psql startup scripts. Role/database are explicit rather than ambient OS/libpq defaults. This does **not** assume authentication succeeds or role policy passes. If existing approved passwordless socket authentication cannot admit this exact login, stop on authentication failure without fallback or requesting passwords.

The route is explicitly the container-local Unix socket `/var/run/postgresql:5432`, **not the host 127.0.0.1:5433 route**. This change is disclosed for exact approval because the client is inside the verified container. The owner must attest that this existing socket belongs to the intended server in that container and its existing authentication policy is appropriate. No socket/configuration changes are authorized. The SQL identity gate alone cannot distinguish two instances with the same database name. If the owner cannot attest the socket target/authentication policy, command execution is BLOCKED before connection; do not set scope_approved=true to stand in for missing evidence.

Existence/resolution of env, timeout and psql in the restricted PATH and socket/authentication behavior have not been tested. Missing env/timeout/client must fail before a connection, not remove the timeout, expand PATH, use a shell fallback or retry. The timeout executable is a runtime dependency, not a newly installed component. No extra version/availability exec is currently authorized. The later approved single attempt, if permitted, may fail on these prerequisites and must then stop.

### Hard deadline and failure handling

The owner-approved host launcher must start a monotonic **30-second outer deadline before spawning** the argument vector, feed only the fingerprinted script, and pass the remaining time budget to its subprocess wait/communicate operation. On deadline, kill only the spawned host docker CLI, close its pipes, mark output INCOMPLETE/TIMEOUT and do not retry. A host wait timeout alone is insufficient to stop an exec process inside Docker: the proposed container-side `timeout` independently sends INT at 23 seconds and escalates to KILL after one second, bounding the actual client rather than only the host observer. No container stop/restart/kill operation is permitted.

This deadline design is prepared but not runtime-qualified; no host execution launcher has been run. The 30 seconds is a hard ceiling for the authorized client attempt, **not a claim that PostgreSQL backend cancellation/cleanup is independently observed within that time**. SQL statement/lock/idle limits and closing the read-only connection bound server work, but any uncertain cleanup remains UNKNOWN. Do not issue a follow-up query, terminate another session or extend the window to investigate it. Confirm the launcher/deadline method before execution; if its prerequisites cannot be attested, remain BLOCKED rather than falsely claim a working watchdog.

No raw stdout/stderr should be streamed to the tool/chat or automatically persisted: built-in metadata functions can deparse arbitrary stored SQL literals in defaults/index/check expressions, and an error can include details. The script intentionally queries no passwords/tokens but **cannot guarantee arbitrary catalog text is secret-free**. Custodian captures in memory and reviews/redacts sensitive literals, paths, DSNs and errors before publishing. This prevents equating static no-secret-query review with proof every possible output is clean. Do not inspect credential values while performing that review. No secret output has been produced in this preparation.

### Evidence and final approval request

Evidence destination remains **`ops/tv-series-phase53/custodian-run-001/`**, absolute `C:\Users\anadh\Development\indian-ott-tracker\ops\tv-series-phase53\custodian-run-001`. Not created as if a run occurred. After approval: sanitized receipt/metadata/error files and a hash manifest only; record script hash, owner approval, exact argument-vector fingerprint, target attestation, timestamps/deadline state, boolean gates, current heads only if reached, sanitized scope outputs, exit/rollback/cleanup observations and all incomplete states. No raw credential-bearing log, secret environment, application data or guessed acceptance results. Output-cap/manual prerequisite limits in the earlier procedure still apply; no claim of fully automatic evidence acceptance.

> I, the owner/custodian, separately authorize ONE attempt using the exact final-execution-spec.json argument vector and unchanged custodian-readonly.sql SHA-256 9af5140b04abf268579531eed74ae704ffab3b97c37293d104796feae022741d, targeting container aa5bc4d0f9178f4880a5d67f91fed38faa34825425e28b3acb1db3e867994a8a, configured database ott_tracker, explicit role ott_user through the disclosed existing container-local socket. I attest that socket's production-instance binding and existing approved passwordless authentication route, and the supported 30-second host watchdog/container-timeout prerequisites. Scope includes only the disclosed env/timeout/psql invocation, read-only startup options, transaction-local limits, S0–S6 metadata/version reads, fail-closed gates and rollback/close. Start only during my designated 30-second window; save reviewed sanitized evidence under ops/tv-series-phase53/custodian-run-001/. If identity, authentication, privilege, runtime prerequisite or deadline fails, stop with no fallback or retry. No credential/role/configuration/resource change, production data write, migration/stamp, extra query or deployment is authorized.

This paragraph is the **request**, not an attestation already supplied by the owner. Current authorization remains preparation-only. Owner must confirm the socket/authentication/deadline prerequisites and start window as well as explicitly approve execution; if unable to confirm them, report execution BLOCKED. No request for passwords/tokens is made. Protected migrations/configuration unchanged. Database connections 0; SQL executed 0; production UNCHANGED; deployment NO-GO.


## Final prerequisites — static-only verification, no execution

**SOCKET ROUTE PROPOSED; AUTHENTICATION METHOD UNKNOWN; EFFECTIVE ROLE PROPOSED; TARGET IDENTITY CHECK PREPARED; EXTERNAL DEADLINE BLOCKED; SCRIPT HASH MATCH.** This supersedes any implication that an externally enforced 30-second launcher already exists. No database/client/Docker command was run during this review.

### Exact candidate command

```text
docker exec -i aa5bc4d0f9178f4880a5d67f91fed38faa34825425e28b3acb1db3e867994a8a env -i PATH=/usr/lib/postgresql/16/bin:/usr/bin:/bin PGPASSFILE=/dev/null PGCONNECT_TIMEOUT=5 "PGOPTIONS=-c default_transaction_read_only=on -c statement_timeout=5000 -c lock_timeout=1000 -c idle_in_transaction_session_timeout=15000" timeout --signal=INT --kill-after=1s 23s psql -X -w --host=/var/run/postgresql --port=5432 --username=ott_user --dbname=ott_tracker --set=ON_ERROR_STOP=1 --set=expected_role=ott_user --set=scope_approved=true --file=-
```

This displays the exact argument vector from final-execution-spec.json. Stdin is only the hash-verified SQL bytes, streamed from the host; no script copy into the container. No passwords, tokens or secret DSN appear. **The command alone is not a complete 30-second execution launcher. Do not run it.**

### Socket, authentication and role

Proposed socket directory `/var/run/postgresql`, port 5432 implies `.s.PGSQL.5432` there, if that existing endpoint is configured. Socket presence/ownership/server mapping and applicable local pg_hba.conf rule are not established. Authentication method UNKNOWN: no peer, trust or password rule is assumed. No secret/configuration/volume file was read. This route is different from the host-loopback route and needs explicit target/authentication approval.

The command explicitly selects role ott_user and database ott_tracker; no SET ROLE, psql reconnect or alternate host list exists in executable script lines. env -i discards ambient libpq/service/role/password variables, PGPASSFILE=/dev/null disables password-file lookup, -w prevents password prompting and -X disables psql startup files. Therefore the arguments contain no silent database/role fallback. Authentication failure stops, without switching user/route or sourcing credentials. Role selection is PROPOSED; actual authenticated role and privileges remain UNVERIFIED. The script's comment discussing SET ROLE is not an executable role switch.

### Identity and query gates

Owner must attest immutable container ID and socket/server association before connection; a database name alone cannot establish instance identity. S0, only after separately approved connection/read-only transaction setup, checks current_database=ott_tracker, session_user=current_user=expected_role, primary status, default/current read-only flags on and repeatable-read isolation. Failure rolls back/quits before privileges/version/schema inspection. S1 then checks scoped role policy and stops before version/schema reads on failure. S2 stops on invalid version cardinality. ON_ERROR_STOP stops SQL errors; rollback/close is required. No role or target success is inferred before those observations.

Fresh script SHA-256: **`9af5140b04abf268579531eed74ae704ffab3b97c37293d104796feae022741d`**, MATCH. Executable statements remain bounded metadata/version SELECTs plus BEGIN/SET LOCAL/ROLLBACK and psql controls, with no DDL/DML/temp/advisory/extension/migration operation. Read-only transaction and 5s statement/1s lock/15s idle limits remain present. No PostgreSQL parser or runtime success is claimed. A read-only transaction does not prove the role cannot write in another session.

### External deadline — remaining concrete blocker

Static directory review found final-execution-spec.json, SQL, templates and scope records, but **no implemented host execution/watchdog runner**. The JSON describes a deadline; it cannot enforce one. Container timeout availability/behavior is also unverified. Accordingly **EXTERNAL DEADLINE BLOCKED**, not VERIFIED. statement_timeout, tool yield/poll duration or killing only the host Docker CLI cannot replace an independent client deadline.

Required before execution: owner-controlled launcher starts a monotonic 30-second deadline before spawn, communicates with only the remaining budget, terminates its own host Docker process/closes pipes on expiry, marks INCOMPLETE and never retries. The independent in-container timeout must interrupt the actual psql child at 23s and kill after 1s, because Docker CLI termination alone may leave exec running. Missing tool fails before connection; no fallback without timeout. No such launcher was created, tested or run in this static-only scope. Client deadline still cannot prove server cancellation/cleanup completion; any uncertain cleanup must remain UNKNOWN, with no unauthorized follow-up query.

### Evidence path verification boundary

All **future inspection evidence** must be confined to `C:\Users\anadh\Development\indian-ott-tracker\ops\tv-series-phase53\custodian-run-001\` (receipt, sanitized metadata/errors, hash manifest). The directory does not yet exist as a completed-run artifact. This turn updates only this preparation document, not inspection evidence.

Script contains no output-file or shell-write command. No runner exists to enforce filesystem containment or sanitation, so this is a specified destination, **not yet a mechanically verified guarantee**. The eventual launcher must reject conflicting destinations/reparse escapes, resolve every write beneath this root and never persist raw unreviewed output elsewhere. Capture output in custodian memory for review first: deparsed defaults/constraints/index text or errors could contain arbitrary sensitive literals. No secret-query statement exists, but static review cannot guarantee arbitrary catalog output is secret-free.

### Remaining runtime unknowns

1. Existing socket and its production-instance binding/local authentication policy. Custodian may supply existing non-secret attestation without connecting; actual authentication needs later approved observation.
2. Actual role, privilege policy, server/database identity, catalog visibility, current heads/schema and applied history: trusted existing receipts or approved database observation required; no result is inferred now.
3. Availability/behavior of env, timeout and psql in the restricted PATH; working external 30s watchdog and evidence-path/sanitation enforcement. These can be qualified without PostgreSQL, but that implementation/qualification has not occurred under this static-only instruction.
4. Authentication may fail without a password; ott_user may fail strict privilege gates. Either stops the attempt, without fallback or rights changes.
5. Matching heads/schema alone do not recover the draft's authoritative parent or prove which bytes were executed; companion deployment/source/stamp/manual-change receipts remain required.

### Single final approval request

> I, owner/custodian, authorize ONE controlled attempt only **after** the external 30-second host watchdog, independent container timeout, evidence containment/sanitation and immutable container/socket/authentication binding are verified and the exact launcher is recorded. Use exactly the displayed argument vector and stdin SQL SHA-256 9af5140b04abf268579531eed74ae704ffab3b97c37293d104796feae022741d, explicit role ott_user, database ott_tracker and socket /var/run/postgresql:5432, during my specified start window. Permit only the disclosed env/timeout/psql invocation, read-only startup/transaction controls and S0–S6 metadata/version checks, then rollback/close. Stop on any missing prerequisite/tool, hash/target/authentication/role mismatch, privilege failure, query error, timeout or incomplete evidence; no retry, alternate credential/role/route or extra query. Save only reviewed sanitized evidence under ops/tv-series-phase53/custodian-run-001/. No role/credential/grant/config/resource changes, migrations/stamps, application-row reads/writes or deployment. If any precondition is unverified, do not connect and report BLOCKED.

This is a request, not current approval or proof that its prerequisites are met. Approval alone cannot supply the missing watchdog/evidence writer; execution stays BLOCKED until qualified and separately explicitly authorized. Database connections 0; SQL executed 0. Protected artifacts unchanged; production UNCHANGED; deployment NO-GO.


## Implemented safety harness and mock qualification — 29 October 2026 SGT

**HOST WATCHDOG PASS; TIMEOUT UTILITY VERIFIED; SOCKET EXISTS VERIFIED; AUTHENTICATION POLICY IDENTIFIED (scoped file-based trust rule); EVIDENCE CONTAINMENT PASS; MOCK TESTS 30 passed, 0 failed; SCRIPT HASH MATCH. No real inspection run.** This supersedes earlier missing-runner/deadline/containment BLOCKED findings. Authentication success, effective PostgreSQL database identity and role privileges remain explicitly UNVERIFIED; applied state UNKNOWN. No P1 gate resolved.

### Files and default behavior

New host runner `ops/tv-series-phase53/inspection_runner.py`; new tests `test_inspection_runner.py`. Runner SHA-256 **`3c424c5157cb2bf6bf2d9f4205fb2109eadf1d93de110a3728a9996525251dcc`**. Test source SHA-256 `47a5f635259499e9a8e06521e05c4ef776ded8c50afd08ce11fcdc8189644c04`. Unchanged SQL SHA-256 **`9af5140b04abf268579531eed74ae704ffab3b97c37293d104796feae022741d`**. Existing SQL, old candidate command specifications, protected migration, root Docker configuration and historical receipts were preserved. The harness's current pinned command supersedes the older unimplemented spec for a future approved attempt; it adds explicit Docker context desktop-linux and CSV/footer controls without changing SQL.

Default invocation `python ops/tv-series-phase53/inspection_runner.py` verifies the script and prints PLAN_ONLY/zero connections. It does not invoke Docker or psql. `--preflight` performs only the bounded read-only identity/utility/filesystem/authentication-file checks below. `--execute` requires a separate exact owner-approval file, runner/SQL fingerprints, target ID, short expiration and explicit socket authentication attestation. No such approval file was created; no --execute invocation or actual psql inspection command occurred in this phase.

### Independent watchdog and process lifecycle

The 30-second overall execution budget begins before the future approval/preflight work. Every Docker preflight wait is capped by its remaining budget. The real client cannot be released unless at least 25 seconds remain for its independent 23-second container timeout plus one-second kill grace and margin; insufficient budget refuses before connection.

A separate host watchdog thread starts before process creation and kills the owned process tree on expiry. Windows uses a Job Object with KILL_ON_JOB_CLOSE. A trusted isolated Python worker waits for input until the parent has assigned it to the Job Object, preventing the command from spawning uncontrolled descendants before assignment. Only then is the command payload released. Job assignment failure, expired release budget, command error, output overflow or unknown cleanup stops the operation. Local descendants are terminated on success/error/timeout as well. On non-Windows hosts, a new process group is used; current Windows behavior was the tested path.

The Docker CLI's lifetime alone is insufficient for remote exec cleanup: every proposed real exec has a separately verified container GNU timeout around psql (INT at 23s, KILL after 1s). This prevents an otherwise unbounded remote client from surviving host observer loss; no Docker container stop/restart or unrelated process termination is used. Mock validation proves the watchdog/client mechanisms in this environment, not a host-wide guarantee against Docker-daemon/kernel failure or malicious independent clients. PostgreSQL backend cleanup/cancellation is not inferred from client termination; any unknown result remains incomplete with no query retry.

### Containment and fingerprint safeguards

All safety-run evidence is under **ops/tv-series-phase53/custodian-run-001/**. Its presence now means **mock/preflight preparation evidence**, not a completed database inspection. Names and exact root are allowlisted; traversal/alternate destinations, Windows ADS/device names, symlinks/reparse points and pre-existing output files are rejected. Windows directory handles pin ancestry against rename/deletion while writes occur; file creation is exclusive. A one-time future execution reservation prevents concurrent/repeated real attempts. Existing mock/preflight evidence does not authorize or reserve an actual SQL run.

Script bytes are SHA-256 checked before any preflight/release, then re-read and rechecked immediately before being passed through stdin. No script file is copied into production. Host subprocess environment retains only needed non-secret Windows/profile-path identifiers for Docker context discovery, no database secrets; the container client environment is cleared and supplied explicit safe libpq options, PGPASSFILE=/dev/null and -w. No ambient database/role/service fallback, credential lookup/prompt or role switch is introduced.

Output is size-bounded and captured in memory, not streamed. The structured CSV sanitizer exports scoped identifiers/boolean gates/current version IDs, hashes arbitrary deparsed defaults/check/index SQL and recognizes only narrow known default/uniqueness forms. Unexpected tables/states/identifiers/response shapes fail without publishing raw text. Raw stderr and unreviewed SQL literals are never saved/printed. Sanitized receipt includes output fingerprints and incomplete states; it is not a general secret detector or complete original-DDL archive. A manual custodian review still governs sharing; the untested real-response parser cannot replace native execution evidence.

### Actual non-connection prerequisite checks

Used the supported elevated Docker mechanism for bounded checks only, pinned to desktop-linux and the exact container ID/Compose project/service/PGDATA. Identity returned the existing running indian_ott_postgres, project indian-ott-tracker, service postgres, PGDATA=/var/lib/postgresql/data.

- GNU timeout version family was verified without invoking psql. A bounded sleep mock returned expected exit **124**. A separate interrupt-ignoring sleep mock exercised kill-after escalation and returned expected **137**; evidence `container-timeout-escalation.json`.
- Filesystem checks verified **/var/run/postgresql/.s.PGSQL.5432** is a socket (not a substituted symlink), and PID 1 comm identifies postgres. No socket was opened/connected.
- Scoped awk extraction examined only process override indicators, non-secret configuration include/override indicators and first four fields of local HBA rules. No full file/environment/secret options were returned. No observed command/config includes or hba/data-directory overrides; the first relevant local default-file rule reports **trust** for the configured database/role scope. This identifies existing file-based policy, not authentication success or immutable proof of server runtime state; actual role/database remain UNVERIFIED. Complex/overridden/unknown policy fails closed. Live mode accepts only the attested trust route; it does not assume peer mapping or supply passwords.

No authentication attempt, database driver connection, SQL, migration, role/grant/config change, volume-content modification, container restart/provisioning or deployment occurred. Temporary exec processes were only authorized timeout/filesystem/non-secret configuration readers and mocks.

### Fresh tests and evidence

**30 distinct mock/local safety tests passed, 0 failed**, latest full report `mock-safety-results-1793202515002334900.json`. Cover success, error, exact 30-second deadline, nested descendant termination, output limit, matching/wrong hash, exclusive writes, traversal/foreign path, ADS/device names, synthetic symlink/reparse metadata, missing approval, wrong/denied/malformed Docker identity, missing timeout/socket, ambiguous authentication policy, total-budget exhaustion, scoped arguments and structured-output redaction/rejection. Symlink/reparse adversarial cases use synthetic filesystem metadata; no privileged symlink was created.

A genuine 30-second no-network sleep case was killed by the watchdog; recorded elapsed **30.016 seconds**, `watchdog-30s-*.json`. A spawned descendant that would write a later marker did not survive. Four affected CSV/footer/sanitizer assertions were rechecked after the final footer option; all passed, overlapping the 30 cases rather than four extra features. Earlier green intermediate suites (22/23/25/27) remain historical, not added to the final unique count. AST syntax validation passed. No PostgreSQL parser/SQL run was substituted for a mock.

Authoritative preparation summary: `harness-preparation-summary.json`; artifact hashes `harness-artifact-manifest.json`; fresh final prerequisite receipt `nonconnection-preflight-1793202384778180000.json`. These are all under the specified root. No real owner approval/reservation/inspection receipt exists. Actual psql authentication, server/role policy gates and real output parsing remain future qualification, not proven by these mocks.

### Exact final execution approval request — no execution now

The inner command, for review only:

```text
docker --context desktop-linux exec -i aa5bc4d0f9178f4880a5d67f91fed38faa34825425e28b3acb1db3e867994a8a env -i PATH=/usr/lib/postgresql/16/bin:/usr/bin:/bin PGPASSFILE=/dev/null PGCONNECT_TIMEOUT=5 "PGOPTIONS=-c default_transaction_read_only=on -c statement_timeout=5000 -c lock_timeout=1000 -c idle_in_transaction_session_timeout=15000" timeout --signal=INT --kill-after=1s 23s psql --csv --pset=footer=off -X -w --host=/var/run/postgresql --port=5432 --username=ott_user --dbname=ott_tracker --set=ON_ERROR_STOP=1 --set=expected_role=ott_user --set=scope_approved=true --file=-
```

Do not invoke it standalone: only the watchdog runner may release it. Future outer invocation after explicit approval and creation of the exact approval record:

```text
python ops/tv-series-phase53/inspection_runner.py --execute --approval-file ops/tv-series-phase53/custodian-run-001/owner-approval.json
```

Required owner-approval record fields (documented only; no file created): authorization=ONE_REAL_METADATA_INSPECTION; custodian=Owner; containerId=aa5bc4d0f9178f4880a5d67f91fed38faa34825425e28b3acb1db3e867994a8a; scriptSHA256=9af5140b04abf268579531eed74ae704ffab3b97c37293d104796feae022741d; runnerSHA256=3c424c5157cb2bf6bf2d9f4205fb2109eadf1d93de110a3728a9996525251dcc; socketAuthenticationAttested=true; expiresAtUnix an explicitly approved future time within one hour. Exact JSON is to be prepared only after the owner's separate execution message. Missing/ambiguous/expired/mismatched approval prevents Docker/SQL execution.

> I, owner/custodian, explicitly authorize ONE watchdog-controlled metadata inspection using runner SHA-256 3c424c5157cb2bf6bf2d9f4205fb2109eadf1d93de110a3728a9996525251dcc and unchanged SQL SHA-256 9af5140b04abf268579531eed74ae704ffab3b97c37293d104796feae022741d, via the displayed outer invocation, Docker context desktop-linux and exact verified container ID, socket /var/run/postgresql:5432, explicit role ott_user/database ott_tracker. I acknowledge the observed existing trust file policy and attest this intended socket/instance route; actual login/role/database are still to be verified by S0/S1. Authorize the bounded non-connection rechecks, then only the guarded read-only S0–S6 transaction if all checks and time budget pass, with 30-second overall host deadline and independent container timeout. Store only sanitized evidence beneath ops/tv-series-phase53/custodian-run-001/. Stop on any prerequisite/hash/identity/authentication/privilege/error/timeout/incomplete outcome; no retry, fallback, credential/role/configuration/resource changes, migrations, application-row access or deployment. Approval expires at [owner-specified time].

Current user authority is harness implementation/mock/non-connection checks **only**, so this remains a request. Stop pending that separate exact approval. Role privileges UNVERIFIED; effective database identity UNVERIFIED; applied state UNKNOWN. Native Narrator remains outstanding; nine P1 blockers remain. Protected artifacts UNCHANGED; database connections 0; SQL executed 0; production UNCHANGED; deployment NO-GO.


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
