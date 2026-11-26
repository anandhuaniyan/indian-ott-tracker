# Durable authentication revocation: implementation and security evidence

21 October 2026, Asia/Singapore. **Local validation PASS; production NO-GO pending review and separate execution approval.** No production deployment, reset, migration, database write, Redis configuration change, container restart, media operation or Journey change occurred. Production inspection was limited to container metadata and one read-only database transaction checking revision/durability settings.

## Root cause and exploit

The reviewed authentication images used Redis allowlist deletion as logout. The cookie signature remained valid until expiry. Restoring an older RDB restored the allowlist entry without the newer deletion. The current generation label could not distinguish this individually revoked session from valid sessions.

`ops/auth-durable-revocation-20261021/recovery.cjs` reproduced this with actual RDB recovery: create valid synthetic user/admin sessions, explicitly SAVE the QA Redis snapshot, logout successfully, verify HTTP 401, SIGKILL only QA Redis, and restart it from that stale RDB. Both revoked cookies returned **200 on the previous image**. This was not merely key reinsertion. No production cookies were inspected or replayed.

After the fix, the same restored Redis entries exist but replay remains **401**, including after PostgreSQL crash recovery, API replacement and the distinct recovery image. A revoked snapshot-fixture cookie also cannot establish a WebSocket connection.

## Architecture decision

Use a **PostgreSQL-primary session allowlist with durable revocation**, with no Redis authentication cache. Login inserts a unique session row and commits before issuing a cookie. Logout commits `revoked_at` before acknowledging success. Every HTTP and authenticated WebSocket check requires a matching, unrevoked, unexpired primary row. Missing state is denial; no Redis record is imported. A restored Redis record cannot override PostgreSQL.

Alternatives:

- A PostgreSQL denylist would still trust old Redis-backed cookies absent from it, including historical logout failures. An allowlist safely rejects these unknown sessions.
- A durable global generation is useful for disaster recovery/reset, but does not distinguish individual current-generation logout. A per-user generation unnecessarily invalidates concurrent sessions. Per-session rows preserve independently valid sessions.
- RDB loses intervening writes/deletes. AOF every second still permits a loss window. Fsync on every write improves crash persistence but cannot make a deliberately older recovery source current. Redis persistence alone retains the stale-restore problem and would require infrastructure changes. None were made. See [Redis persistence](https://redis.io/docs/latest/operate/oss_and_stack/management/persistence/).
- PostgreSQL writes explicitly use transaction-local `synchronous_commit=on`; reads/writes reject a standby or `fsync=off`. READ COMMITTED avoids older request snapshots. Guarantees depend on healthy primary WAL/storage. A stale **PostgreSQL** restore or uncertain failover requires a new external session generation before reopening: an old database alone cannot reveal lost logout history. See [PostgreSQL WAL settings](https://www.postgresql.org/docs/current/runtime-config-wal.html).

Authority calls have a 1.5-second caller deadline, eight workers and at most 32 outstanding calls. Saturation/errors deny authentication and prevent successful login/logout persistence responses. This also bounds caller wait when pool pre-ping stalls before SQL timeout can apply. Transaction-local statement/lock timeouts provide additional protection. No positive cache or process-local authorization fallback exists.

A timed-out write may later commit, but is never acknowledged as successful. Logout retries are safe. Already-authorized in-flight work cannot be recalled atomically from the network. WebSockets revalidate at admission, each inbound/outbound operation and the idle guard; the measured outage closure is documented below rather than claiming instant revocation.

## Compatibility and exact scope

Redis-only sessions cannot safely be imported because historical logout evidence is unreliable. They require reauthentication at cutover. This is the intended bounded reset; it does not require deleting production Redis keys or mass-updating users. Nothing executed that reset here. Keep the same new generation in every API worker and recovery image. After cutover, independently valid ledger sessions survive Redis recovery, API replacement and qualified rollback. Existing account activity, role, session-version, credential-version, signature, password and cookie-security checks remain.

Application/schema files changed in this continuation:

- `app/core/durable_sessions.py`: primary ledger, durable commit and bounded authority calls.
- `app/core/user_auth.py`: ledger-backed user session issuance, validation and revocation.
- `app/core/session_auth.py`: ledger-backed administrator sessions.
- `alembic/env.py`: register ledger metadata for future schema comparisons.
- `alembic/versions/c14a2026auth_durable_sessions.py`: additive, forward-only migration.

Test changes: `tests/conftest.py`, `tests/test_session_persistence.py`, and new `tests/test_durable_sessions.py`. Earlier unrelated fixture changes were preserved. The report and all new review evidence/scripts live in this report and `ops/auth-durable-revocation-20261021/`.

`durable-authority.patch` is the exact eight-file delta from the previously reviewed local authentication work, **not a patch for the unmodified production tree**. Reverse-apply validation passed. Image contexts inherit the previously isolated authentication images and add only three core modules, the migration and Alembic environment. Earlier session policy, WebSocket guard and multiplayer transport fixes remain identical in both images. No frontend, game rules, media, credentials, Compose, Redis configuration or Journey changes are included.

## Tests and recovery evidence

- `unit-tests.log`: **207 passed, 24 existing framework deprecation warnings**. Selected authentication, security, community/admin, multiplayer, room/voice, games and chess regressions include ten new cases covering stale Redis, missing authority, independent expiry, identity/generation mismatch, collision/reactivation prevention, Redis independence, authority deadlines/backlog and commit failure.
- `recovery-results.json`: **183 checks passed**, plus targeted migration and ledger backup-digest verification, including actual stale-RDB replay before/after, two API workers, 32 concurrent issue/logout/replay operations, signature and database expiry, active/idle/inbound/outbound/voice WebSocket revocation, account disable/version, Redis outage, PostgreSQL outage/crash, current PostgreSQL backup restoration, API replacement and distinct security-fixed rollback. All owned QA resources were removed.
- PostgreSQL outage: HTTP user/admin authentication denied, logout returned 503 without acknowledging success, and issuance helpers returned 503. The held socket closed **1008 after 2.496 seconds**, measured from the probe's ready point including orchestration. Untouched valid sessions recovered afterward. The existing user-login account-query path still depends on database availability; the bounded ledger helper does not guarantee timeout handling for every unrelated account/database operation.
- Redis outage: existing ledger sessions remained authenticated; new sessions and durable logout worked without Redis. Room transport still depends on Redis, so this does not promise gameplay availability during its outage.
- The current synthetic PostgreSQL dump was restored into a separate QA database. Ledger total/revoked counts and ordered content digest matched; valid/revoked cookie and rollback checks then ran against that restored database. No production data was used.
- `schema-current.json`: read-only production inspection confirmed parent **c13a2026dream**, `fsync=on`, default `synchronous_commit=on`, primary mode. Targeted migration to **c14a2026auth** ran only in QA.
- `isolation-proof.json`: source bytes agree with both new images, security inventories match each other, inherited image configuration/base layers are preserved, and the sole authenticated WebSocket route remains guarded. **Nine OTT container fingerprints and 26 frozen Journey artifacts** match the prior baseline. Evidence contains no raw session tokens, credentials or production application records.

## Performance results

Paired sequential 20-second tiers: one API worker capped at 2 CPU/1 GiB; PostgreSQL 1 CPU/512 MiB; Redis 0.25 CPU/128 MiB; client 0.5 CPU/384 MiB. Two PINGs/second/socket, room broadcasts and target 20 authenticated HTTP requests/second. All baseline/fixed tiers had zero errors and passed the preselected p95 below 500 ms criteria.

- 16 sockets: WebSocket p95 **100.21 to 87.84 ms**; HTTP p95 **33.33 to 33.88 ms**. Fixed samples: 640 PING / 394 HTTP.
- 32 sockets: WebSocket p95 **160.34 to 158.49 ms**; HTTP p95 **40.38 to 39.46 ms**. Fixed samples: 1,280 PING / 394 HTTP.
- 64 sockets: WebSocket p95 **395.42 to 264.64 ms**; HTTP p95 **49.73 to 45.05 ms**. Fixed samples: 2,560 PING / 393 HTTP.

See `performance-comparison.json` and both capacity result files. These are bounded local measurements, not an endurance test, production peak estimate or proof PostgreSQL is inherently faster. Scheduling and sequential-run variation affect apparent improvements. Authority adds primary database work per validation; monitor connections/query latency, executor saturation and auth failures. Refresh production workload/headroom before execution. Resource statistics sampled around tiers are not peak-memory measurements.

## Schema, backups and recovery requirements

The table contains SHA-256(kind plus random session ID), kind, generation, identity (user ID/version or administrator credential digest), issued/expiry/revoked timestamps, and an expiry index. It stores no raw cookies, session IDs, passwords, IPs or emails. No account FK: deleting an account must not erase revocation evidence; authorization separately requires an existing active user. Review retention/access controls. Any later cleanup should delete expired rows in bounded batches under separate approval; no cleanup job is introduced.

Migration creates only this table/index, imports no Redis entries and changes no existing account/movie/game records. Downgrade deliberately raises an error. **The previous API-only/no-migration approach approval is insufficient: a separately approved additive production migration is now required.** The targeted command is `alembic upgrade c14a2026auth`, after checking the exact parent. Never use `upgrade head`, an unrelated migration chain, runtime create_all or the inherited image's implicit migration startup.

Before approved cutover, refresh and restore-test an accepted PostgreSQL backup, include the ledger in future backup/WAL policies, verify primary/fsync/storage health, retain exact security images and quiesce auth/socket admission while retiring all Redis-authoritative API workers. Do not import old allowlists. The external generation must never regress through an old environment backup.

Redis restart or stale RDB restoration cannot change authentication. Room/cache restoration remains a separately authorized operation. For PostgreSQL crash recovery with current WAL, verify primary health and ledger before reopening. For stale database restoration, unknown WAL loss or an asynchronous failover with uncertain revocation durability, keep authentication closed and advance the external generation in **all** workers and recovery configuration; users reauthenticate. Never restore an older ledger under the same generation and claim preserved revocations. Replication/failover RPO and hardware write guarantees need operational review.

## Deployment and rollback plan: review only

`release-plan.json` binds the only qualified new local image IDs:

- Forward: `sha256:a1ce4ed34ac5b16e5e579b9af9220a6672f36731ce9cee3c3b2bcef897127637`
- Recovery: `sha256:d0f434d8f0bda72e8095de2263752be18cc92e7529b1b632dcecbed63cf7489d`

Both enforce the same ledger contract. All four earlier Redis-authoritative images are forbidden rollback targets. These are local Docker image IDs; remote registry availability is not established. Preserve/export and verify them before approved production use. No image was pushed.

Repeatable isolated commands:

```powershell
node ops/auth-durable-revocation-20261021/recovery.cjs
node ops/auth-durable-revocation-20261021/baseline-capacity.cjs
node ops/auth-durable-revocation-20261021/capacity.cjs
node ops/auth-durable-revocation-20261021/verify-isolation.cjs
git apply --reverse --check ops/auth-durable-revocation-20261021/durable-authority.patch
```

Run capacity comparisons sequentially. The recovery harness asserts unused names, creates owner-labelled QA storage/internal network, applies the targeted migration to synthetic state, replaces only owned QA APIs, tests recovery/rollback and removes only owner-verified resources. It has no production deployment path. The verifier reads production metadata but changes no production container.

For a future explicitly approved production change: refresh parent/backup/restore/RPO, workload/headroom, maintenance holds and image hashes; obtain approval covering migration and reauthentication; close auth/old socket admission; apply only the additive migration; select the pinned forward API with the reviewed generation and existing mounts/environment; start **direct Uvicorn**, without implicit Alembic, dependency recreation, build or pull. Reopen only after approved health/login/role/logout-replay/WebSocket checks. Expect one reauthentication for pre-cutover sessions and interrupted active game sockets; room clocks may continue while clients reconnect.

Rollback selects only the pinned recovery API and retains the **same generation and current primary ledger**. Keep the table/index/records. Never downgrade, restore database/Redis/media, revert the generation or select an earlier auth image. Dependency failure requires closed admission and diagnosis, not an authentication bypass. Exact production Compose override/invocation must be reviewed against refreshed drift evidence before execution; this report authorizes none.

Immediate stop triggers: accepted revoked/unknown/pre-cutover cookie; authenticated WebSocket data beyond the checked/in-flight boundary; wrong image/generation/schema; standby/unsafe authority; unexpected dependency/volume/config change; implicit migrations. Proposed availability triggers remain startup over 90 seconds, unexpected OOM/restart, 5xx above 1% for one minute, or authenticated p95 above 500 ms for two minutes within the tested envelope. Investigate authority saturation before widening traffic.

## Decision and outstanding actions

**GO for human review of the local fix; NO-GO for production execution.** Current-primary session authority addresses Redis snapshot resurrection, and forward/recovery guarantees passed isolation tests. Required next actions: security/schema/retention review; accept/refresh backup RPO and disaster-recovery generation policy; refresh production health/capacity/drift and maintenance/traffic holds; review exact production invocation; then obtain separate explicit approval for additive migration, reauthentication and API replacement. Journey/publisher/legal/analytics gates remain separate, advertising stays disabled, and the Journey package remains excluded.
