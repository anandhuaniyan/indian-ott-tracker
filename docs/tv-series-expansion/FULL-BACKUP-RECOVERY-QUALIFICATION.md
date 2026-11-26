# Full backup and recovery qualification

24 October 2026, Asia/Singapore. **FULL BACKUP RESTORE: BLOCKED. Production unchanged.** Synthetic restore success is not substituted for a protected production-data restore.

## Read-only database baseline

Initial/closing metadata receipts are in `ops/tv-series-technical-resolution-20261024/production-{initial,closing}.json`. Explicit `BEGIN READ ONLY`, bounded connection/statement/lock timeouts and metadata-only queries were used. Observed installed revision c13a2026dream, 88 public tables, PostgreSQL16.14, approximately2.03GB database size. Database identity is the database selected by the current API's DATABASE_URL; no URL or credentials were emitted. Seven container IDs/images/start times/restarts/mounts and schema/configuration fingerprints match between observations.

Observed archive_mode OFF, fsync ON, synchronous_commit ON, no synchronous standby configured and zero connected WAL senders. A configured archive_command with archiving OFF is not continuous off-host WAL evidence. max_connections100 is a configuration observation, not connection-capacity qualification. No production backup, WAL/configuration change or mutation was performed.

## Existing full-looking artifact reviewed

`backups/games-pre-upgrade-20261005.dump`:

- 147,420,857 bytes; filesystem mtime 2026-10-05T08:57:46Z. Mtime is not proof of database snapshot consistency or actual recovery point.
- SHA256 `fb6201dc1b9486fe48ac3c4d1134c3da7f2e9cb94ca49c6ea2ab4ca26d46236f`.
- PGDMP header identifies a PostgreSQL custom archive. No backup-level encryption wrapper is apparent; filesystem/storage encryption remains NOT VERIFIED.
- Provenance manifest/source identity, completeness, source counts/integrity, trusted creation receipt, retention approval and <=15-minute recovery-point compliance: NOT VERIFIED.
- ACL metadata shows inherited permissions including sandbox-group Modify. This is not an approved least-privilege personal-data recovery boundary; storage protection and handling authorization were not supplied. No ACL was changed. This observation does not establish a breach.
- No contents were restored, copied to QA or disclosed. Only file metadata, a cryptographic file hash, five-byte format header and access-control metadata were inspected. Evidence: backup-qualification.json and backup-acl-metadata.json.

An API key or read-only database connection is not authorization to place personal production records into a disposable fixture environment. The existing artifact was not overwritten or repackaged.

## Required full-data checks and present status

Full restoration of movies, users, ratings, requests, games/scores/multiplayer, Dream Cast, donations, Reader's Corner, legacy TV, migration records, constraints and source-manifest table counts is **BLOCKED**. No suitable current protected backup and authorized secure restoration boundary was supplied. Do not infer completeness from size/header, an old filename, current schema-only restore or successful synthetic fixtures.

Phase 9 actual-production-schema-only PG16 restoration and pending 27-table additive migration rehearsal passed with synthetic sentinels. New historical recovery drills restored synthetic full fixtures and exact row values. Neither includes the real personal/content records required here. Actual full restore duration, restore resource headroom, recovery time and retention/recovery-point continuity remain unmeasured.

## Minimum input for an authorized rehearsal

Provide non-secret references for:

1. Current protected immutable backup identity, checksum, source database/system identity, PG version, consistent creation/recovery timestamp, complete object/table manifest, expected counts and integrity evidence. Define role/extension/ownership requirements without leaking production credentials.
2. Backup retention and encryption policy; independent key access, restricted named handling/recovery operators, auditable access and explicit permission to restore personal data in the designated environment.
3. A secure disposable restoration boundary: no public exposure, restricted local access, no production mounts/network/credentials, outbound notifications/integrations disabled, approved storage encryption and retention/erasure policy. Do not automatically reuse this synthetic-fixture environment for personal data.
4. An independently protected current security reference and acknowledged-revocation receipts, plus verified complete off-host WAL/checkpoint history. Required maximum recovery-point age15minutes, preferred<=5minutes; **no acknowledged security revocation may be lost**. A recent backup alone cannot meet that guarantee after a later acknowledged security change.
5. Separate authorization for any new production backup operation/provisioning outside the current read-only scope. No production migration/deployment/reset is included.

## Future rehearsal procedure — not executed

Verify artifact hash/provenance and access policy; create the approved isolated PG16 target; restrict credentials/egress and disable all jobs/integrations before restoration; verify backup consistency and restore without connecting restored applications to production. Compare manifest counts, constraints, sequences and migration records across every listed domain. Retain aggregate/redacted receipts only. Rehearse pending additive migrations with no unrelated data mutations, secure image rollback with schema retained, and recovery admission against the independently trusted reference. Stop on missing WAL, inconsistent checkpoint, auth acceptance regression or unexplained restore difference; do not force promotion, stamp or seed trust from restored state.

Require exact acknowledged logout/password/admin invalidation preservation through PostgreSQL/Redis restore and both rollback images. A simultaneous rollback of all trusted references cannot be detected without an independent reference. The existing security negative control remains a failure, not a passed disaster-recovery guarantee. Record measured restore time/RPO, integrity results, access/cleanup evidence and operator approval before considering this gate cleared.

## Decision

Full-backup and zero-loss security recovery remain BLOCKED. Code-only and full TV deployment remain NO-GO. Safest next step is supplying the protected artifact/handling authority while the separate security workstream resolves durable recovery admission. No production backup creation, restoration, migration, reset or container operation is authorized by this document.
