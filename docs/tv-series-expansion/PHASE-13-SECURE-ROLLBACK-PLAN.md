# Phase 13 — secure rollback and migration plan

25 October 2026, Asia/Singapore. **Secure rollback BLOCKED. Migration launch BLOCKED.** No production command was executed and no security/migration hold was removed.

## Eligible image pair and actual current state

Candidate forward local Docker image ID: `sha256:80d9b79d987c0b1a67037a034b825ef71a54e043fdae4ffa8505b38659d685fd`.

Candidate security-fixed previous integration review ID: `sha256:449c47b4d153ad181a7d6c547d5ac1e2a695683d1721a3aa4710331fcb8bcb2c`.

Both retain the approved validator and read-only startup guard; original conditional 148 checks include rollback/forward revocation persistence. These are local image IDs, not independently signed retained registry manifest references. No new full API run or image rebuild occurred. Their runtime/source assumptions are unchanged; promotion into a new remote platform remains unqualified.

Observed production API remains `sha256:168e63d6de2c9a927c5ce66610ed2202acc9f5e64fa64bf58c9615588d534562`; frontend `sha256:78b0b27e04e9da08c36f5cc3654a7f95e240d2ddaf9e744a42974c50372031f0`. The old API does not satisfy current recovery enforcement and is **not** an eligible rollback after the new architecture. No Chess recovery or frontend substitution is part of this plan.

## Exact eligibility requirements

A rollback target needs all of: retained immutable registry/platform mapping and trusted provenance; exact approved auth/guard/source hashes; compatibility with installed schema and session/cookie/HTTP/WS contracts; independently verified current security-policy/epoch floor; accepted external history and revocation behavior; complete signed spec/config/route identity; no command/mount/capability override; explicit one-use rollback grant naming environment/prior deployment/target/expiry/operator; tested health/data/client acceptance and an independently recorded journal. A formerly valid signature or an older version label alone is insufficient.

Keep current DB, revocation ledger/checkpoint, independent history, user/account security state and all media on application rollback. A stale PostgreSQL/Redis/fence snapshot is a disaster-recovery operation, not a code undo. Any database-version change requires a separate compatibility/restore plan; no down-level PG major-version rollback is assumed. Existing movie/user/game/community/donation data must not be discarded to regain availability.

## Authorized future rollback sequence — not executable here

1. Operator records trigger and freezes competing releases; preserve the current unknown/failed outcome and quarantine auth where security state is uncertain. Refresh current image/schema/epoch/history/route identities read-only.
2. Independent control verifies eligibility and explicit rollback grant, consumes its nonce and journals intent before replacing only the approved scope. If authority/backup/spec cannot verify, stop; do not fall back to ungated production API 168e….
3. Trusted agent replaces admitted application image/spec while retaining current data/history/volumes. Startup read-only exact-head check must pass. External ingress grants only the intended workload. No schema downgrade accompanies image replacement.
4. Verify ordinary/admin login, revoked cookie401, logout/reconnect denial, expiry, cross-instance WS invalidation, authority/PG outage denial, current checkpoint, and existing movie/game/community/donation/media contracts in the approved environment. Test actual restored security state, not invented receipt flags. Keep TV/ingestion OFF.
5. Record independent completion receipt, monitoring/latency/WS/resource observations and operator decision. Missing/failed verification means quarantine/incident response, not success. Unknown launch outcome cannot reuse the same grant. Do not release a pending recovery transition from application credentials.

Retained Phase 12 proof containers/grant tests are PROTOTYPE ONLY; local privileged bypass and all-trusted-reference rollback remain unsafe. Independent host/control and full-data restore rehearsals are not available, so secure production rollback cannot be marked ready.

## Held migration order and approval D

Current production observation: c13a2026dream/88 tables/PG16.14. Local graph hash is `d72d21983e0f23fbd0ba6644dda46c646f5a60822c1a6cb3ee286c2059f41100`. Exact pending sequence is:

`c14a2026auth → c15a2026auth → s01a2026series`

c14 adds auth_sessions/expiry index; c15 adds constrained recovery checkpoint without seeding trust; s01 adds 25 series tables. Keep all 49 revision identities/parents and the approved historical compatibility source unchanged. Do not stamp/skip/reparent security dependencies.

Approval D must bind installed DB/schema, graph/source/config and admitted image, protected full restore/WAL/security receipts, independent authority/admission clearance, dedicated migration role, exclusive lease, named release/rollback/recovery owners, SGT window and per-step journal. Approval A/B/C does not authorize D. Read-only startup remains no-auto-migrate and exit78 on mismatch; it is not a distributed schema lock.

Only inside a future authorized, independently admitted one-shot job, the intended commands are:

```text
python -m alembic current
python -m alembic upgrade c14a2026auth
python -m alembic upgrade c15a2026auth
python -m alembic upgrade s01a2026series
python -m alembic current
```

Require exact c13 precondition, single migration owner/lease and current full-schema manifest, not just a head string. Record approval/DB/image/graph/time/status/catalog/integrity before and after each step. On timeout/lease loss/failure, stop and inspect committed state; no blind retry, stamp or release. Verify exact 27-table additive delta and preservation of unrelated full-data manifests before starting APIs. c14/c15 downgrades intentionally refuse ledger/checkpoint deletion. s01 is empty-only downgrade; retain used tables on application rollback. No new DDL rehearsal is claimed; prior 11PG/4 service migration scenarios remain conditional retained evidence. Protected production-data qualification is still missing.

Triggers requiring immediate stop: any acknowledged-revocation acceptance, stale-password/admin admission, auth acceptance while recovery is unknown, wrong schema/image/spec, lost history/lease, unexpected service/data change or unexplained integrity difference. Numerical error/latency/connection thresholds, monitoring duration and decision deadline require real baseline/owner approval. Unresolved historical reset/capacity/public-edge conditions are not waived by this runbook.
