# Phase 12 — controlled migration launch

25 October 2026, Asia/Singapore. **MIGRATION LAUNCH BLOCKED. No production migration executed or authorized.**

## Bound plan

Observed installed revision c13a2026dream,88tables. Preserve graph:

`c13a2026dream → c14a2026auth → c15a2026auth → s01a2026series`

The current49-revision source/parent/hash manifest is `ops/tv-series-phase12-20261025/migration-graph.json`; its hash is recorded in final-verification.json. Compare the entire manifest to the separately approved artifact, not merely head strings. Do not stamp, reparent, skip security revisions or rewrite e95/f1. Both are already ancestors of current production.

c14 creates auth_sessions and expiry index; c15 creates constrained singleton auth_recovery_checkpoint without seeding trusted state. s01 creates25normalized series tables. The27-table plan is additive; previous11 real-PG scenario records and4 real-service startup records remain retained in C14-C15-S01-MIGRATION-QUALIFICATION.md. No new DDL rehearsal was needed or claimed here. Protected full-data preservation and production-size timings are still unqualified.

The Docker default remains `python scripts/backend_entrypoint.py`: bounded read-only primary/exact-head verification, exit78 on mismatch or unavailability, then server start. No auto-migration or trust-release flag was introduced. A stamped head is not proof of schema integrity. Explicit command overrides/worker starts require the external deployment boundary.

## Launch manifest and fail-closed planning test

New `migration_preflight.py` is an **offline plan validator only**. It neither executes Docker/Alembic nor verifies external receipts, credentials, signatures or locks. Test-only verified-receipt sets are substitutes. It validates expected source/target sequence, immutable-shaped image IDs, graph identity, named operators, window, nonce/lease, recovery age, zero acknowledged security loss and TV OFF scope. Real receipts must come from independently verified services, not editable JSON booleans.

**20/20 planning checks PASS:** complete synthetic manifest; ten invalid manifest fields denied; eight missing verified receipts denied; actual release with no verified receipt set denied. Immutable string-shape validation is not registry provenance or approved-image verification; those remain external verified receipts.

Require an explicit signed authorization binding source DB identity, installed c13/schema fingerprint, target s01, exact graph/config/image manifests, protected successful restore receipt, independently durable history/admission readiness, migration role, accountable operators, SGT start/end and single-use exclusive migration lease. Neither authorization, protected restore nor lease presently exists. This prototype is not a production launcher.

## Future exact job sequence — NOT FOR EXECUTION NOW

1. Freeze signed scope and image/config/registry manifests. Refresh DB primary/revision/catalog and seven-service identities read-only. Reject unexpected schema, security state, competing operation, lost lease, expired approval or unqualified backup. Check full restore success and<=15min recovery point plus zero lost acknowledged security changes. Hold all competing schema operations for the whole job.
2. External admission authorizes one fixed migration command in a retained immutable image with a dedicated bounded migration role and approved secrets injection. Ordinary APIs keep read-only schema guards and must not race the job. Keep authentication quarantined until independently reconciled; capture the pre-migration schema/aggregate integrity manifest and durable journal intent before starting.
3. Inside that admitted one-shot environment, execute sequentially, checking each nonzero/unknown outcome before proceeding:

   ```text
   python -m alembic current
   python -m alembic upgrade c14a2026auth
   python -m alembic upgrade c15a2026auth
   python -m alembic upgrade s01a2026series
   python -m alembic current
   ```

   These are command arguments for the future authorized job, not an instruction to run from this dirty workspace or current production container. No executable production Docker/Compose wrapper is supplied while admission/credential/lease/backup controls are unqualified.
4. Record image/graph/DB identity, approval and lease IDs, timestamps, step/revision before/after, exit status, catalog constraints/indexes and aggregate unrelated-data comparisons. Require the exact27-table delta and no unrelated mutation; compare actual schema to the approved manifest. Unknown result is not success. Reinspect before any retry; never stamp or bypass a failed revision.
5. Only after all job/schema receipts pass may externally admitted API instances start through their read-only guards. Verify secure sessions/rollback/WS and existing movie/game/community/donation/media behavior against approved acceptance evidence. Release auth quarantine only after independent trusted reconciliation. TV flags stay OFF absent separate approval.

## Failure and rollback

Abort on lock/statement timeout, lease loss, failed history/backup check, unexpected revision or partial outcome. Keep authentication closed and retain records. Investigate committed state using catalog and journal receipts before retry. c14/c15 downgrade intentionally refuses removal; preserve them and security history on image rollback. s01 is empty-only downgrade and is not a routine rollback after use. Do not restore an old DB to undo a code change; follow the independently verified recovery procedure if data restoration is actually required.

Separate approvals still needed: security infrastructure qualification, protected restore, migration/job role and external launcher implementation/review, exact image retention/config manifests, operators/maintenance acknowledgements and explicit later production execution authorization. No hold has been cleared by this plan.
