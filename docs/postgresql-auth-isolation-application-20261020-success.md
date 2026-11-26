# PostgreSQL authentication-source isolation application — SUCCESS

Authentication-only operation October20,2026. No role provisioning or Garividi transaction was performed.

## Execution and exact difference

- Original baseline/fresh inspection:16:42:18SGT.
- Configuration application began16:45:06.443SGT.
- Atomic publication completed16:45:07.020SGT.
- Reload requested/acknowledged16:45:07.369SGT; PostgreSQL logs record SIGHUP and reloading configuration files at the same time.
- Main verification completed16:45:48.062SGT. Additional unauthenticated rule-matching/replication checks also passed.

Only /var/lib/postgresql/data/pg_hba.conf in the existing indian_ott_postgres container was replaced atomically. Existing file ownership/mode999:999:600 were preserved. The exact qualified prefix below was inserted before all original bytes:

```conf
# Prepend before every existing broader authentication rule.
local all ott_garividi_0ec27293 reject
local replication ott_garividi_0ec27293 reject
host replication ott_garividi_0ec27293 all reject
host ott_tracker ott_garividi_0ec27293 172.21.0.0/16 scram-sha-256
host all ott_garividi_0ec27293 all reject
```

The original seven authentication rules remain unchanged, in their original relative order. There were no existing includes; none was added. There are now12 parsed rules: five dedicated-role rules followed by the original seven. Local artifact CRLF/LF handling was normalized to UTF-8 LF for the prefix; semantic content was checked against the exact qualified source, and the original suffix was preserved byte-for-byte. The active file is not asserted to have the same hash as the prefix artifact.

## Hashes and backup

- Original full-file SHA256: **af0fdb739b67d1a552cd82c19311b813e753d4f651a61e6b563f48b55dca5e74**.
- Applied full-file SHA256: **15f383819b6b6e57a5d1f2a875c529f6cf1707b49acf4d432e5f1a0fb0ff2073**.
- Qualified prefix artifact SHA256:6070036bebb02e5a20e93f9b87920d10a4d074c2f2f1867d0703d350dfa7f1a0.
- Qualified harness SHA256:0ae1e3718d347a5fd80711ed4739376c261ecbb5416280d3cbe4ef11d60cac64.
- Original exact backup: C:\Users\anadh\Development\indian-ott-tracker\backups\postgresql-auth-isolation-20261020\pg_hba.original.

The backup was created exclusively, flushed/fsynced, reread and verified byte-for-byte before application and again after verification. NTFS ACL permits only the current Windows account and SYSTEM. No password or application record was copied into the backup. The directory is under the existing Git-ignored backups tree. Qualified isolation sources and both74/74 qualification results were verified unchanged before the production action. No qualified adapter source was modified.

## Mandatory preflight

PostgreSQL16.14 and HBA path matched the qualified report. Original MD5 matched3f1a04ebe46ac5af105962d6be6360c2; seven original rows parsed without errors. The original file had no includes or unexpected dedicated-role rule. The pilot role did not exist. Docker network indian_ott_network still used172.21.0.0/16, gateway172.21.0.1. All eight production fingerprints and configured health checks matched the successful worker baseline.

Fresh read-only activity inspection found no competing active maintenance/catalogue operation or target-table lock; no conflict was reported by either hold owner. Existing scheduled production work was not paused, cancelled or dispatched. This is point-in-time coordination/activity evidence, not a universal audit of remote operators.

Both owners explicitly permitted this precise authentication-only exception, validation/reload and configuration-only rollback while preserving the general holds:

- Games/frontend thread01a0f161-0d07-7833-8f7d-f93c7315856b, turn01a15879-5477-7232-8294-27ff74b82f91.
- September OTT thread01a13b7b-fcc8-72d3-be2c-effe64cf71c3, turn01a15879-5f74-7ff3-8013-ce23202d2afe.

Neither reports conflicting active/planned production work. Pending Games and OTT changes were not changed or released.

Baseline connectivity checks succeeded for API, worker and beat using their own current settings and fresh READ ONLY database queries; ott_user administrative connections to ott_tracker/postgres/template1; monitoring catalogs; schema-only pg_dump to discarded output; and pg_isready. The existing administrative session was retained through publication, reload and verification. No production migration or maintenance write was used as a probe.

## Loading and active-rule evidence

Publication used a temporary file in the same configuration directory, preserving original metadata. The original SHA256 was checked immediately before atomic rename. File syntax and expected rule fields were verified before reload; all12 rows had no parse error. Existing-rule fields were compared against the saved baseline, excluding only their shifted line/rule numbers.

PostgreSQL pg_reload_conf returned true through the retained administrative session. The load timestamp advanced after publication, and server logs recorded reloading configuration files, without an HBA-not-reloaded error in the operation's reload evidence. This is supplemented by live unauthenticated matching tests below; file parsing or signal acknowledgement alone was not considered sufficient proof. No database/container restart occurred.

Without creating a role or supplying a password, fresh live connections for the future role demonstrated:

- From the existing API container on the approved subnet, ott_tracker requested SCRAM/password authentication (client reported no password supplied).
- From that same source, postgres and template1 were explicitly HBA-rejected.
- Local Unix socket and IPv4/IPv6 loopback target connections were explicitly HBA-rejected, overriding the old broader trust records.
- A physical-replication connection from the approved network was explicitly HBA-rejected.

These deliberately unsuccessful probes can generate expected authentication-rejection log entries. They are not application errors or successful logins. No pilot query executed; no nonexistent role could authenticate. Evidence is in no-role-live-matching.json and no-role-live-replication.json.

## Post-change existing-client checks

All baseline checks repeated successfully after reload:

- API, worker and beat each established a new connection and completed a READ ONLY query.
- ott_user connected to ott_tracker, postgres and template1.
- Monitoring queries of pg_stat_activity and pg_stat_database succeeded.
- Schema-only pg_dump succeeded; output was discarded, no restore or data write performed.
- pg_isready succeeded.

Administrative/maintenance connectivity is preserved; no actual VACUUM, migration, reconciliation or catalogue repair was run as verification. The prior isolated qualification covers maintenance-operation behavior.

All eight full container/image/configuration fingerprints remain unchanged. Six configured health checks are healthy; Cloudflare Tunnel and Discord are running without configured health checks. All restart counts remain zero. Worker image remains sha256:80a60d48ec71610c4ee2bfa266b9759638a3a4efaff4309dc5968a4af979ca96. Completed Chess/Farmstead frontend and all unrelated services were not replaced, restarted or reconfigured. Worker registry/schedules remain unchanged, both new discovery paths disabled, manual consumer absent. No Celery business task was dispatched.

## Rollback readiness

Rollback was **not required or executed**. The verified exact original bytes remain protected locally. The qualified rollback approach is to stop the pilot path, verify no concurrent HBA drift, restore only those exact bytes atomically with original ownership/mode, reload via the retained/admin path and verify original ordering, parse state, fresh administrative/application connectivity and file hash. Do not overwrite an unexpected concurrent configuration. Any later rollback outside this completed operation needs applicable authorization.

Restoring the old rules removes pilot-specific database/source isolation. Therefore provisioning/pilot execution must not proceed after such a rollback. HBA reload does not terminate existing sessions; there are no pre-existing sessions for the absent future role. No broader role disable, grant change or session termination was added to this operation.

## Remaining limitations and next approval

The role ott_garividi_0ec27293 still does not exist. No credentials, memberships or table grants were created or changed. Successful login with its future secret, expiry, exact effective privileges and real one-shot source address must be tested after separately authorized provisioning. The live tests prove rule selection/rejection without creating a role, not successful account authentication or single-movie write containment.

Physical replication is rejected by HBA. Logical replication to the target uses a database connection and additionally requires the future account to be NOSUPERUSER/NOREPLICATION; HBA's replication keyword does not classify logical replication. The separately reviewed provisioning plan must preserve those flags. No account was created to bypass this requirement.

The /16 permits any reachable client with an observed approved-subnet address and correct future credential. It is not container identity; routing/NAT and another attached container remain residual considerations. SCRAM does not add TLS to the previously observed ssl=off server. Existing broader trust behavior for other roles was intentionally preserved. PUBLIC CONNECT/TEMPORARY and routine/catalog privileges were not changed. The accepted external_ids UPDATE risk remains a future provisioning concern, not a grant made here.

Production application inserts/updates/deletes by this operation: **0/0/0**. No movie/audit records, schema or data grants were changed. Normal unrelated scheduled writes may continue and are not attributed to this authentication operation. No new full-database hash/backup claim is made.

**SUCCESS for the approved authentication-only application. Stop here.** Both holds remain active. Restricted-account provisioning, its expiry/credential controls and permission review require separate authorization; Garividi execution requires its own independently reviewed policy and separate approval. No automatic progression occurred.

Evidence: ops/postgresql-auth-application-20261020/application-journal.json, hold-permissions.json, production-security.json, runtime.json, registry.json, worker-state.json, no-role-live-matching.json and no-role-live-replication.json. Local change procedure: apply.py. No historical closed operation or one-shot invocation claim was reused.
