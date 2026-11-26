# Phase 12 — protected backup and secure rollback

25 October 2026, Asia/Singapore. **Protected backup BLOCKED. Secure production rollback BLOCKED.** No protected archive content was read, hashed anew, copied or restored in Phase12.

## Available evidence

`backup-metadata-only.json` records10 local backup filenames, sizes and filesystem mtimes. Newest listed mtime is5October; filename/mtime/size do not prove consistency, recovery point, rights to restore personal data or completeness. No current approved artifact/handling boundary was supplied. Previous full-backup report limitations remain. No synthetic result substitutes for protected full-data restoration.

Fresh read-only production metadata: PG16.14, revision c13a2026dream,88tables, approximately2.035GB; archive_mode=off, wal_level=replica, fsync=on, synchronous_commit=on, no synchronous standby configured and zero WAL senders. An archive_command string while archiving is off is not off-host continuous WAL. max_connections100; sampled ten idle plus one active connection, zero waiting locks and zero matching active migration queries. This is a momentary observation, not capacity qualification or an exclusive migration hold.

## Exact approval request — not production execution

Provide non-secret references and explicit authorization for:

1. The immutable current full-backup artifact, trusted checksum/source DB identity/PG version/consistent timestamp, complete object/count/constraint/sequence manifest and independent recovery/security-history receipts. Maximum recovery-point age15minutes, preferred<=5minutes; acknowledged security changes must have zero loss, including those after the backup.
2. Named data custodian/recovery/security operators; encrypted restricted storage, key custody outside the restore boundary, retention/deletion/access/audit policy. Existing API access does not authorize personal-data restoration.
3. A designated encrypted disposable restore environment with approved access and egress controls, no production mounts/credentials/routes, all schedules/ingestion/notifications/integrations disabled before any restored application starts. Ordinary synthetic QA infrastructure is not automatically approved for personal records.
4. Permission to read and restore the specifically identified protected artifact in that environment. Any fresh production backup creation, continuous WAL provisioning, replication or configuration operation needs its own explicit production scope approval; none is performed here.

## Restore acceptance procedure — pending authorization

Verify provenance/checksum/access before restore; restore PG16 objects/roles/extensions under restricted credentials, without production integrations. Record actual consistent recovery timestamp, duration, resource use and complete WAL replay/target continuity. Missing required WAL or missing independent checkpoint keeps authentication quarantined; never promote, stamp or seed trust from stale data merely to start the application.

Compare source-manifest counts/constraints/sequences and protected record integrity for movies/search/calendar/ratings/requests, users/admin, games/Chess/multiplayer, Dream Cast, Reader's Corner, donations, Instagram state, legacy TV, series and Alembic. Retain aggregate/redacted evidence, not credentials/cookies/personal rows. Validate auth history through logout, password/reset, disable/delete/admin/key/generation invalidations, stale Redis, old DB restore and both admitted images. Demonstrate receipt preservation against an independent surviving reference. Whole-state rollback with no surviving reference remains unsafe.

Rehearse exact c13→c14→c15→s01 on the restored database and compare unrelated records. Media checks use an explicitly approved read-only manifest/hash comparison; do not attach production media to the synthetic target or mutate volumes. Required manifest authority and access are not supplied here. Do not claim that unchanged container mount identities prove media-content integrity.

After the authorized rehearsal, revoke disposable credentials, remove only owned resources after identity verification, and follow approved encrypted-storage/key-destruction/retention policy. Ordinary container/volume deletion alone is not guaranteed secure erasure. Record custody and cleanup sign-off.

## Secure rollback proposal and QA evidence

Rollback means application image replacement to an externally admitted security-fixed image while retaining current database, checkpoint, revocations, history and all media. Never use stale DB/Redis/fence restoration as a code undo. c14/c15 downgrades refuse ledger/checkpoint destruction; used s01 tables must remain. Keep TV/ingestion/account/publication flags OFF. Do not use current ungated production API168e… as the fallback for the new architecture.

QA forward80d9… and explicit rollback449c… proof executions pass, including exact source hashes and persisted grant/history sequence. Failed launch cannot acknowledge success; consumed grants cannot be retried. The host-bypass/all-reference-rollback negative controls remain failures for production. Prior actual PG/Redis/two-API148 checks retain revoked-cookie rejection, socket closure, replacement and patched rollback/forward behavior under their documented same-host witness assumptions; not repeated because runtime/images are unchanged.

Production release artifacts still need registry manifest identities/retention/signature evidence, current production-configured feature/configuration compatibility, independently protected authority, external non-bypassable admission, protected full-data restore and named operators. Both local security-fixed images are equivalent at this auth/guard scope, not a demonstration of an independently approved alternative production feature baseline. A failed rollback stays quarantined and requires security recovery; it must not select an insecure image to regain availability.

Rollback trigger immediately includes any accepted revoked credential, unexpected auth success during quarantine, failed checkpoint/history validation, wrong image/schema, unrelated service change or integrity discrepancy. Error/latency/connection/monitoring thresholds and decision deadline require operator acceptance and measured current baseline. No operational threshold approval was invented.
