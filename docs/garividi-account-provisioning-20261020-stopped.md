# Restricted pilot account provisioning — STOPPED

Read-only checkpoint: October 20, 2026, 15:02:18 SGT (07:02:18 UTC). No provisioning was attempted.

## Failed mandatory gate

The proposed login ott_garividi_0ec27293 cannot be restricted to only ott_tracker by the reviewed role/table grants. Live catalog inspection confirms PUBLIC CONNECT on postgres and template1, both accepting connections, as well as ott_tracker. PUBLIC TEMPORARY also applies on postgres and ott_tracker. template0 is not connectable.

Authentication rules contain local/all/all trust, loopback/all/all trust, and host/all/all/all scram-sha-256. There is no database-specific restriction for the proposed login. These observations establish a permission/authentication path; no new login was created to test an actual connection.

PostgreSQL privileges are additive, including PUBLIC for future roles. NOINHERIT or a direct REVOKE from the proposed role cannot override PUBLIC CONNECT. See [PostgreSQL 16 GRANT](https://www.postgresql.org/docs/16/sql-grant.html) and [authentication-rule matching](https://www.postgresql.org/docs/16/auth-pg-hba-conf.html).

The reviewed PROVISIONING-REQUEST explicitly excludes changing PUBLIC grants or pg_hba.conf. Such changes would exceed the reviewed scope. Therefore mandatory intended-database-only access cannot pass. No executable provisioning SQL was finalized or run after this failed gate. No permissions were broadened to work around it.

## Scope reviewed and residual risk

The proposal specifies a non-superuser NOINHERIT login, no CREATEDB/CREATEROLE/REPLICATION/BYPASSRLS, no memberships or ownership, connection limit two; SELECT on movies/external_ids/operation_states; INSERT on external_ids/operation_states; USAGE on their two ID sequences; UPDATE(id) on movies; table UPDATE on external_ids; CONNECT ott_tracker and schema USAGE. No DELETE/TRUNCATE or unrelated application-table grants.

The explicit external_ids UPDATE exception is recorded as accepted by the user, conditional on all other gates passing. It was NOT granted. Outside the frozen adapter that privilege could update unrelated external-ID rows; adapter SQL restrictions do not replace database row isolation. Inherited PUBLIC TEMPORARY and built-in routine privileges must also remain explicit in any revised effective-permission review.

Fresh checks found no PUBLIC business-table grants, no non-system security-definer routines and no non-internal user triggers. The only login remains ott_user. No restricted account, password, credential file, GRANT, REVOKE, application INSERT/UPDATE/DELETE, policy approval or invocation claim was created. No unrelated-write rejection test is claimed: the account does not exist and the earlier mandatory gate failed.

## Preservation verification

All eight production fingerprints match the successful deployment baseline. All eight containers are running with zero restarts; six configured health checks are healthy; tunnel and Discord have no configured health checks. The deployed worker remains sha256:80a60d48ec71610c4ee2bfa266b9759638a3a4efaff4309dc5968a4af979ca96. Fresh registry/schedule and queue-isolation inspection passed: both new discovery paths disabled and no manual consumer. No task was dispatched or interrupted.

All nine qualified source/manifest/fixture hashes match the recorded one-shot qualification. No qualified adapter source, database security configuration, production container, volume or network changed. Only local diagnostic/evidence/report files were added. No pilot ran. Neither production hold was released or changed. Existing pilot-only hold permissions were not treated as permission for broader security configuration changes.

Evidence: ops/garividi-account-provisioning-20261020/database-isolation.json, runtime.json, runtime-before.json, registry.json, worker-state.json and qualified-hashes.json. Local collector: ops/garividi-final-readiness-20261020/provisioning-check-local.py. Existing backup/restore evidence remains preserved; no new backup or restore was needed after the pre-provisioning gate failed.

## Next authorization required

NO-GO for provisioning or pilot execution under the current reviewed plan. Separately authorize preparation and isolated qualification of a concrete database-isolation design, such as role-specific authentication rules that allow only ott_tracker and reject this login on other databases across all relevant connection paths. No HBA edit/reload or PUBLIC revoke is authorized or performed here. A broader PUBLIC revoke could affect existing clients and must not be applied as an incidental account change.

After review and separate approval of the chosen design, coordinate the exact provisioning exception with both hold owners and perform fresh privilege/security checks before provisioning. A short-lived account expiry must be explicitly settled. Then prepare a fresh independently reviewable final pilot policy, evidence hash and window; separate pilot execution approval remains mandatory. No old planning window or policy approval is transferred.
