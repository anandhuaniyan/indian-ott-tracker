# Phase 9 — migration provenance

24 October 2026, Asia/Singapore. **Production NO-GO. Read-only production inspection and isolated QA only; no production execution authorization. All existing holds preserved.**

Evidence directory: `ops/tv-series-phase9-20261024/`. PASS is scoped evidence, not permission. BLOCKED requires a missing dependency/approval; NOT TESTED is not a pass.

## Current revision and graph

**PASS for current read-only observation:** production is c13a2026dream at both bounded samples. The 49-revision local graph has one base 18ee4436bfb5 and one head s01a2026series; no conflicting heads. `migration-provenance.json` binds this observation to the exact pending order. Local head is not production state.

Pending operations:

- c14a2026auth creates auth_sessions and its expiry index; no Redis-session import/account reset is performed by the migration. Downgrade explicitly refuses destruction of the security ledger.
- c15a2026auth creates auth_recovery_checkpoint and four validation checks; it creates no trusted checkpoint row or independent authority. Downgrade explicitly refuses destruction.
- s01a2026series creates 25 additive series tables with constraints/indexes/FKs; no existing movie/TV/user/game/donation table ALTER or DML. Nonempty series downgrade refuses destructive loss.

Together these create 27 tables, not an independent series-only release. **BLOCKED:** held security prerequisites and production migration approval. No stamp/reparent/merge/source rewrite was used to remove them.

## Repaired historical ancestor

e95e039d8930 is already behind current production c13 and is NOT pending; normal forward migration from this state will not rerun its archive drop or f1's concurrent-index operations. Current production metadata shows movie_credit_dedup_archive absent. Its amended file differs from production's retained historical bytes; record the approved one-line historical compatibility amendment and audit any external checksum policy before release. Alembic revision IDs alone do not prove file-byte provenance.

Retained compatibility qualification: archive present/absent, original failure control, fresh/populated full history, repeated target, populated normalized TV data and transaction/rollback limits PASS within the synthetic scope (`ops/tv-series-migration-compatibility-20261024/VALIDATION-REPORT.md`). No additional historical source changes were made in Phase 9. e95's present-archive deletion and lossy downgrade remain; a separate verified archive export is required before any future path that actually reaches it.

## Fresh actual-schema rehearsal

**PASS_SCHEMA_ONLY:** production pg_dump --schema-only and the data of alembic_version only were read using default_transaction_read_only=on and lock/statement timeouts. No application data rows copied. Restored those actual schema/version dumps into UUID-owned disposable PostgreSQL 16, preserving the actual c13 revision row without a stamp. Added synthetic movie/legacy-TV sentinels in QA, then applied the pending chain there.

Result: s01a2026series installed; 88 original tables retained, 27 new tables created; all preexisting fixture row snapshots unchanged (`schema-restore-results.json`, production-schema-qa-migration.log). PostgreSQL production major-version compatibility is covered by this PG16 schema rehearsal; earlier full-history fixture tests used PG17. Snapshot fingerprints are in the result file. No production migration was executed.

**BLOCKED:** a current full production-data backup restore, representative populated constraints/security history, approved release source chain and trusted recovery continuity. Empty tables plus two synthetic records do not establish preservation of millions of real records or authentication durability. Production has about 2.03GB of database data and must receive a separately protected full-data rehearsal before release; do not infer it from this schema test.

## Execution boundary

Existing root Dockerfile runs alembic upgrade head before Uvicorn. Do not deploy/build through that automatic path as a TV-only operation: it would apply held auth migrations. The review image's CMD deliberately runs Uvicorn without automatic migrations, but production Dockerfile/Compose are unchanged and no deployment-control qualification is claimed. A separately reviewed explicit migration/launch process is mandatory.

No production Alembic command is authorized or supplied for immediate execution. Stop on schema/revision/source drift; never stamp, downgrade through security revisions or assume a fresh replay proves a real-data recovery.
