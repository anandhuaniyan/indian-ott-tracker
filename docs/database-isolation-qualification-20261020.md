# PostgreSQL database-isolation investigation and isolated qualification

**GO for separate production-security review; NO-GO for application or pilot execution without new approval.** No production security change or provisioning was performed.

## Confirmed production state

Fresh catalog inspection: October 20, 2026, **15:47:38 SGT** (07:47:38 UTC). PostgreSQL16.14, database ott_tracker, Alembic revision c13a2026dream. All eight service fingerprints match the successful worker deployment baseline; configured health checks healthy, all containers running with restart count zero. Source files for the qualified adapter were not modified.

ott_user remains the only LOGIN role. It is superuser and owns the databases. All observed client connections use ott_user. Its read-only connection tests to ott_tracker, postgres and template1 succeeded. No pilot login exists and none was created in production.

PUBLIC CONNECT applies to ott_tracker, postgres, template1 and template0. template0 has datallowconn=false, so CONNECT alone does not make it connectable. PUBLIC TEMPORARY applies to ott_tracker and postgres. Effective privileges for every role/database pair are recorded in production-security.json. Non-login predefined roles may have CONNECT privilege through PUBLIC but cannot directly log in. The only role membership edges are pg_monitor's three predefined monitoring memberships; no application membership chain exists. NOINHERIT cannot remove PUBLIC privileges.

Production authentication order is local all/all trust; IPv4/IPv6 loopback all/all trust; local/loopback replication trust; then host all/all/all scram-sha-256. No pilot-specific rule exists. The file modification time predates the recorded configuration load time; file MD5 is 3f1a04ebe46ac5af105962d6be6360c2. This catalog/file evidence is consistent with loaded configuration; it is not an actual login test with a nonexistent pilot credential.

The proposed restricted login would have effective CONNECT on unrelated databases, and the general TCP rule would authenticate its valid password there. The isolated test reproduced this with NOINHERIT. A direct role-specific CONNECT revoke did not change the outcome. Privileges are additive, including PUBLIC: [PostgreSQL16 GRANT](https://www.postgresql.org/docs/16/sql-grant.html).

No PUBLIC business-table grants, non-system security-definer routines, user triggers or RLS policies were found. Internal FK triggers remain present. Public routine privileges and full column/table/sequence privilege inventories are retained in sanitized evidence. General built-in/catalog access remains normal PostgreSQL behavior, not a single-movie capability.

## Operational dependencies and coverage

The production Compose database health check uses pg_isready with POSTGRES_USER and POSTGRES_DB. Existing application services use the current database credentials; sanitized evidence records environment-key names only, never values. Current client sessions, the existing backup/restore helper and safe-deployment Alembic query use ott_user/ott_tracker. The previous actual production backup and 88-table isolated restore evidence remains preserved; it was not rerun or replaced by synthetic testing here.

Existing maintenance/admin operations may connect to postgres or template1 to create/restore databases. Those paths remain unrestricted for ott_user under the recommended account-specific rules. Monitoring catalog queries, pg_isready, pg_dump, pg_restore, VACUUM and transactional migration DDL were smoke-tested in QA, never executed as production mutations. No migration is needed for this isolation design.

This is not proof that every external backup/monitoring tool was inventoried. Unknown remote scripts, future roles and ad-hoc human clients remain possible. The exact-login rule avoids changing their authentication or PUBLIC permissions; the global revoke alternative would affect them. Production pg_isready alone is not proof of authenticated application access.

## Options evaluated

1. **Revoke PUBLIC CONNECT on postgres/template1.** Isolated SQL: REVOKE CONNECT ON DATABASE postgres,template1 FROM PUBLIC; explicit CONNECT grants would be needed for every legitimate non-superuser administrative account. ott_user, as superuser, remains able to connect. This denies the pilot today but also denies other PUBLIC-dependent roles and does not constrain future databases that grant PUBLIC CONNECT. Rollback restores the original ACL, not an unconditional blanket grant if the production baseline changes. Not recommended for this narrow operation.

2. **Pilot-specific authentication rules, recommended.** Prepend the six lines in proposed-hba-prefix.conf before every existing general record. Leave every existing record, database ACL, application credential and service configuration otherwise unchanged. Exact proposed prefix:

```conf
local ott_tracker ott_garividi_0ec27293 scram-sha-256
local all ott_garividi_0ec27293 reject
host ott_tracker ott_garividi_0ec27293 all scram-sha-256
host all ott_garividi_0ec27293 all reject
local replication ott_garividi_0ec27293 reject
host replication ott_garividi_0ec27293 all reject
```

The target allows require the pilot's password even on formerly trusted loopback/socket paths. Rejects cover all other databases, including newly created databases, both TCP address families and physical replication. Exact role matching leaves other logins untouched. host matches SSL and non-SSL; it does not enable encryption. The production server currently reports ssl=off. Rule order is essential; adding these after the trust/all rules would not enforce isolation. PostgreSQL uses the first matching record and does not fall through after failure: [authentication documentation](https://www.postgresql.org/docs/16/auth-pg-hba-conf.html).

These are proposed production configuration differences only. No production HBA file edit, reload, restart, account creation or credential generation occurred. A later approved application would need a verified baseline file backup/hash, syntax checks, explicit reload permission and controlled authenticated tests. The desired role/table grants remain those separately reviewed in PROVISIONING-REQUEST.md; no broader privilege is introduced by this design.

3. **Combined ACL revoke and account-specific HBA.** Tested successfully, but adds global ACL impact without improving the pilot's database-denial result compared with HBA alone. Not recommended here. Restricting unrelated application-table grants and administrative role flags remains required alongside HBA; those are distinct from global CONNECT revocation.

4. **Alternatives.** A separate PostgreSQL cluster offers stronger network/data isolation but cannot update the authoritative production identity without an additional controlled write path. A proxy enforcing database identity would add credentials/infrastructure and must prevent direct-cluster bypass. A security-definer function could narrow write capability but does not itself deny other-database logins and requires separately qualified SQL/source changes. Adapter-only DSN checking is useful defense in depth but is not database-enforced login isolation. None of these alternatives was applied.

## Isolated qualification

Used the exact production PostgreSQL16 image sha256:33f923b05f64ca54ac4401c01126a6b92afe839a0aa0a52bc5aeb5cc958e5f20, a unique internal-only Docker network and a disposable tmpfs database. No host ports, production network/volume mounts, production records or real credentials were used. QA-only role passwords were generated in memory, supplied through stdin and a private QA pgpass file; not command-line arguments or persisted evidence. Containers and private data were removed afterward.

The synthetic cluster reproduced production database names, default PUBLIC database permissions and the seven authentication rules. Relevant table grants and required locking behavior were modeled, not all 88 application tables. The existing complete adapter/transaction and real backup qualification are unchanged; this report does not substitute a synthetic fixture for a fresh production backup.

Initial run: **56/56 checks passed**. Expanded final run: **62/62 checks passed**, zero failed checks. Evidence: ops/database-isolation-20261020/qualification.json; code: qualify.py. Coverage:

- Baseline cross-database access via Unix socket, IPv4 loopback and non-loopback TCP; direct revoke and NOINHERIT limitations reproduced.
- PUBLIC-revoke behavior, existing-admin survival, collateral denial of another role, and ACL rollback.
- Recommended HBA: target login succeeds via socket, IPv4, IPv6 loopback and non-loopback TCP; postgres/template1 denied on each path.
- Other role access and superuser administration retained; wrong-password attempts rejected on socket/TCP; physical replication explicitly HBA-rejected.
- Required row/table locks succeed; unrelated table reads/inserts and schema creation denied.
- TCP pg_dump/pg_restore into a new QA database; protected-fixture hash matches; pilot denied access to that new database.
- Monitoring, health check, maintenance VACUUM and rollback-only migration DDL remain functional in QA.
- Combined controls work; reversing only ACL controls cannot bypass active HBA controls.
- HBA rollback restores original authentication and target access; protected fixture hash unchanged; QA container removed.

IPv6 loopback was exercised. A separately routed IPv6 network, SSL/GSS deployment, malicious superuser and every third-party maintenance client were not independently qualified. The address keyword all covers both families according to PostgreSQL matching semantics. No TLS security claim is made.

## Proposed controlled application and rollback, NOT EXECUTED

Separate approval must cover the exact prefix, target role, baseline hash, filesystem operation and PostgreSQL configuration reload. Before later application, capture an exact protected copy of the current HBA and its permissions, verify fingerprints/holds and absence of drift, and retain a working administrative session. Prepend only the reviewed prefix with an atomic replacement preserving ownership/mode; inspect pg_hba_file_rules for errors, reload only under explicit authorization, then test authenticated pilot target/denial plus administrative/health paths. A successful pg_reload_conf return alone is not proof of successful rule loading. No restart is inherently required for HBA reload.

If validation fails, stop the pilot path and restore only the exact saved HBA if no concurrent change occurred; preserve ownership/mode, reload under the same approved rollback scope, verify parsing and administrative access. Do not overwrite concurrent security changes. Restoring baseline HBA removes pilot database isolation: therefore a provisioned pilot must not execute afterward. Credential disable/expiry or session termination would need explicit scope; HBA changes do not terminate existing sessions. Provisioning should follow successful isolation validation so the account has no pre-existing unrestricted sessions. No automatic pilot retry.

For the ACL alternative, snapshot ACLs beforehand and reverse only approved changes. Restoring PUBLIC CONNECT broadens access again. Do not grant extra privileges merely to resolve a failed test.

## Residual risks and next approval

HBA restricts database connection identity, not rows within ott_tracker. The accepted external_ids table UPDATE exception and movies.id UPDATE permission remain real capabilities outside the frozen adapter; no RLS limits them to movie49219. PUBLIC TEMPORARY, schema USAGE, built-in functions and catalog visibility also remain. Existing trust access can impersonate privileged roles for clients already able to reach those trusted paths; this is a pre-existing cluster boundary, not fixed by exact pilot-role rules. The pilot must remain non-superuser, without memberships, ownership or role-creation capability, and run in the qualified non-root isolated environment with tightly protected credentials. Wider trust/TLS hardening is separate work, not an incidental change.

Both standing holds remain active by the recorded user/owner agreement; neither was released or changed. Their previous pilot permission is not assumed to authorize HBA changes. Coordinate the precise security-change exception with both owners before a future production change.

**Recommendation: GO for separate approval of the reviewed pilot-specific HBA correction and its rollback, conditional on fresh baseline/hold verification. NO-GO for any production change under this inspection authorization.** Provisioning still requires fresh effective-permission verification, an explicit account expiry/credential lifecycle, and controlled target/other-database login tests after isolation. The Garividi identity/audit transaction remains unexecuted and requires a new independently reviewed final policy and separate authorization.

Closing verification: fresh worker registry/schedules and discovery/manual-queue checks passed. Both exact QA container and QA network are confirmed absent (cleanup.json). All nine original qualified adapter source hashes remain unchanged. No production security setting or pilot record was modified.
