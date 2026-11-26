# Phase 13 — protected backup qualification plan

25 October 2026, Asia/Singapore. **BLOCKED: protected archive access and a secure designated restore target are not authorized/available.** This plan is ready for owner review, not execution. No production backup contents were opened, copied, hashed or restored. No fresh production backup was created.

## Exact approval C needed

Authorize only the identified immutable full-backup artifact and required WAL/security/media manifests to be read and restored by named recovery/security/data-custody operators into a named encrypted isolated target. Provide source DB/system identity, PG16 version, trusted consistent timestamp, SHA256/provenance, archive format, complete manifest/counts/constraints/sequences, encryption/key custody, restricted access/audit/retention/disposal policy and allowed transport/region. Non-secret references suffice; never paste keys or connection strings.

The designated target must have no production networks/mounts/routes/credentials; no public ingress; approved encrypted disks/backup handling; independently restricted operators; outbound jobs, mail, ingestion, notifications and external integrations disabled **before** any restored app starts. A target built for synthetic data is not automatically authorized for personal records. Also approve verification of the specific media manifest without attaching production media to arbitrary QA. Any fresh production backup/WAL/config operation requires separate scope authorization; C does not silently include one.

## Fifteen-step procedure, pending that approval

1. **Identity:** match immutable artifact/version, source DB/system and custodian signature against approval; filename alone is insufficient.
2. **Timestamp:** establish consistent snapshot/recovery time and source timezone, not filesystem mtime. General data RPO maximum 15 minutes, preferred 5; authentication acknowledgements have a separate zero-loss requirement.
3. **Integrity:** after access approval, checksum the approved bytes, verify transport/archive metadata and complete manifest. Preserve prior artifacts; do not overwrite a backup while testing it.
4. **Encryption:** validate encrypted storage and keys, separate key custody/access/retention and audit records. A compromised old host must not hold the sole decryption/control credentials.
5. **Access:** grant named least-privilege time-bounded restore access and auditable control. Do not inherit production app roles or treat existing API credentials as data-handling permission.
6. **Transfer:** use authenticated encrypted transfer with destination checksum verification, explicit source/destination identities and restricted paths. Do not use public uploads, logged secret-bearing URLs or an ad hoc tunnel.
7. **Restore:** create approved PG16 isolated target; restore required extensions/owners/roles safely, applying only reviewed role mapping. Prevent restored schedules/triggers/apps from contacting production. Capture exit status and warnings securely.
8. **DB validation:** compare every approved table/object, exact protected manifest counts, constraints/index validity, sequences, Alembic revision, referential integrity and representative integrity digests. Report unknown/extra/missing objects, do not stamp over them.
9. **History reconciliation:** independently verify current epoch, latest committed sequence, gapless chain, receipt signatures/version IDs and unresolved PENDING state. Restore PG with complete WAL to the trusted security checkpoint; stale Redis must not override PG or external authority. Missing WAL/authority history keeps all auth and existing WS admission closed. Do not turn a global session reset into permission to accept old passwords or reenabled/deleted/admin accounts.
10. **Users:** compare aggregate protected user/admin/token/session/security-version integrity; test synthetic or explicitly authorized dedicated test identities for logout/replay/password/reset/disable/delete/admin/generation/key transitions. Do not disclose real session data or send mail.
11. **Movies and existing features:** verify movie/search/calendar/ratings/requests, games/Chess/multiplayer, Dream Cast, Reader's Corner, donations, Instagram state, SEO source state and legacy TV against the approved full-data manifest. Existing normal activity means current live counts cannot casually substitute for snapshot-time counts.
12. **TV schema:** rehearse exact c13→c14→c15→s01 on the restored target, using admitted immutable image and role, comparing all unrelated records and exact 27additive tables. Keep TV/public/account/ingestion/schedules OFF. Historical e95/f1 are already ancestors, not current pending migrations.
13. **Media:** compare approved read-only manifest/object hashes and linkage, independently preserving original volume identity/content. No mutation or production media mount is authorized here; document inaccessible/unverified objects instead of claiming completeness.
14. **Timing/recovery:** measure transfer/restore/WAL replay/reconciliation/check duration, peak CPU/RAM/disk and observed final RPO. Owner must set RTO. Rehearse missing/interrupted WAL, old DB/Redis, authority rollback/loss, secure image replacement and failed release using independent custody. Record zero lost acknowledged security receipts under supported failures; never infer that from a recent base backup.
15. **Cleanup:** redact aggregate receipts, revoke scoped credentials, remove only target-owned resources and perform approved encrypted-storage/key-disposal/retention actions. Container deletion is not secure-erasure proof. Custodian signs access and cleanup record; retain only authorized evidence.

## WAL and recovery release

PG16 PITR requires a suitable base backup and continuous WAL history; a logical dump or daily VM snapshot is not a substitute. [PostgreSQL16 continuous archiving](https://www.postgresql.org/docs/16/continuous-archiving.html). Current read-only production observation still shows archive_mode off and no synchronous standby/WAL sender. Future WAL configuration/provisioning is not authorized. Independently retained security history may force quarantine even when ordinary data meets15 minute RPO.

If a new password/account/admin state is absent from available WAL/data, a digest cannot reconstruct it. Keep affected authentication disabled or quarantined until trusted state is restored or an explicitly reviewed reconciliation policy replaces it; do not claim fully recovered state. Release requires independent control-role approval binding actual restored DB, history/epoch, secure image and validation receipts. Interrupted publication, conflicting/missing history or total trusted-reference loss cannot be overridden by the restored application's own administrator.

No safe protected target, artifact authority or current continuity receipts were supplied. This gate stays **BLOCKED**, even though the approval request and runbook are complete.
