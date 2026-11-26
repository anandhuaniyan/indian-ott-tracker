# Phase 14 — protected backup, rollback and migration runbook

25 October 2026, Asia/Singapore. **Prepared for review; protected backup/secure rollback/migration execution remain BLOCKED.** No protected content was accessed, copied, hashed or restored. No production backup was created.

## Protected restore authorization and executable procedure

`ops/tv-series-phase14/runbooks/restore-approved-target.sh` is a future custodian-run command sequence, **not executed**. It exits 78without explicit authorization marker, a mounted QA root, named service/DB and approved artifact/checksum/service/password-file references. It checks the QA database name, verifies the approved artifact checksum, records timestamps and restores a logical custom archive transactionally without original ownership/privileges. Original roles/extensions must be mapped/approved first. It never starts an app, seeds trust, activates TV or releases quarantine.

The approval marker is a manual custody prerequisite, not a cryptographic approval verifier or protection against host root. Custodian must independently authenticate signed approval and actual target DB/system/host identity before invocation; a matching database name alone is insufficient. The script refuses a direct symlink but does not certify ancestry/mount/transport integrity; approved artifact transfer and directory custody are mandatory. This is not a generally safe auto-restore tool for arbitrary targets.

Separate C approval must identify exact immutable backup/version, source system/PG version, consistent timestamp, trusted checksum/provenance, complete table/count/constraint/sequence manifest and independent security/WAL/media references. Name data/recovery/security operators, encrypted no-egress target, restricted access/key custody, secure transfer, retention/disposal and permission to read/restore personal data. No such artifact/handling authority or designated safe host exists. A synthetic QA host is not automatically approved for personal records.

After approval, operator verifies source/destination/access and encrypted transport; restores only on the isolated no-production-network target with integrations/jobs/mail/ingestion disabled; compares all user/admin/movie/ratings/requests/game/Chess/multiplayer/Dream Cast/Reader's Corner/donation/Instagram/TV/schema manifests, constraints and sequences. Record transfer/restore/replay/reconciliation durations and peak resource use. General RPO <=15 minutes/preferred 5and owner-approved RTO do not permit losing any acknowledged security change.

The executable script covers a logical archive only. It is **not PITR**. A separately authorized physical base/WAL recovery job must verify complete continuity/target and the independent authority's current epoch, sealed history and exact database digest. Missing WAL, lost/newer/conflicting receipts, authority outage or uncertain publication keeps authentication closed. Resetting sessions cannot make superseded passwords, reenabled/deleted accounts or restored admin access safe. No automatic recovery release is included.

Media checks require the custodian-approved read-only manifest and authorized target copy; no production media mount or hashing was performed here. Record unresolved inaccessible objects rather than claim preservation from mount identity alone. Cleanup requires access revocation, target-only resource identity checks, authorized encrypted key/storage disposal and custody sign-off. Removing a Docker volume is not secure-erasure proof; compliance-retained objects cannot be casually deleted for cleanup.

## Secure rollback proposal

`runbooks/rollback-migration.md` specifies immutable registry/platform mapping, signed full spec, minimum security floor, current schema/epoch/history and independent explicit one-use rollback authorization. Candidate local IDs remain:

- Forward `sha256:80d9b79d987c0b1a67037a034b825ef71a54e043fdae4ffa8505b38659d685fd`.
- Fixed rollback review `sha256:449c47b4d153ad181a7d6c547d5ac1e2a695683d1721a3aa4710331fcb8bcb2c`.

They are not registry manifest identities or newly approved remote releases. Current production API168e… is ineligible for secure rollback. Keep current PG/Redis/security history/session revocations/account state/media on code undo. No old database restore or destructive ledger downgrade accompanies image rollback. Controller intent and atomic nonce consumption precede execution; independent health/completion follows. Unknown outcome stays held and consumes the grant; no false success or insecure fallback.

The new20-check admission suite uses injected adapters; actual previous148-check lifecycle evidence stays conditional/same-host. No independently enforced route/executor, protected full restore or new two-API rollback run exists here. Host-root bypass and all-reference rollback remain unresolved outside proposed custody boundaries.

## Held migration launch

Preserve exact c13a2026dream→c14a2026auth→c15a2026auth→s01a2026series. c14/c15 security tables/checkpoint are prerequisites, not skippable TV-only details. Exact commands inside a later separately admitted one-shot job:

```text
python -m alembic current
python -m alembic upgrade c14a2026auth
python -m alembic upgrade c15a2026auth
python -m alembic upgrade s01a2026series
python -m alembic current
```

No production execution is authorized. D approval must bind current c13/full schema, graph hash `d72d21983e0f23fbd0ba6644dda46c646f5a60822c1a6cb3ee286c2059f41100`, signed retained image/config spec, successful protected restore/zero-loss history, exclusive lease, migration role, named owners/window and before/after audit. Reject unexpected schema or lost lease; inspect committed catalog/journal on failure before any retry. Do not stamp/reparent/skip historical revisions. c14/c15 downgrade refuses security-state removal; retain used s01 tables on image rollback. Startup remains read-only exact-head guard, exit 78on mismatch/unavailability.

Verify27 additive tables and unrelated-data integrity before starting admitted APIs. Immediate stops: accepted revoked/superseded credential, auth during unknown recovery, wrong image/spec/schema, missing trusted history, unexpected unrelated changes or lost migration ownership. Numerical error/latency/WS/pool/resource thresholds, monitoring duration, communication and SGT window need owner approval. No release hold was removed.
