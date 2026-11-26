# Historical migration failure recovery

24 October 2026, Asia/Singapore. **Isolated mechanics qualified at the scopes below; production recovery authorization absent.** Evidence: `ops/tv-series-technical-resolution-20261024/`. No historical migration or application code changed in this task.

## Test boundary and exact results

Unique labelled disposable PostgreSQL16 container, random127.0.0.1 port, tmpfs, no production mounts/Compose/network, synthetic accounts/content only. Application defaults point to an inert never-connect database; migration children use only verified owned QA databases. Wrapper `run_isolated.py` checks ownership and removes its container in finally. Cleanup receipt says removed=true, namedVolumesCreated=0; final label inventory is empty.

New `results.json`: **5 PASS + 1 PASS_SYNTHETIC, zero skipped records**:

1. Genuine historical replay through4301165dabd9 and clean successful f1 reference.
2. Expected f1 failure after partial concurrent commits, unchanged version and rows.
3. Exact reviewed QA index cleanup, complete baseline catalog/row/sequence/version equality.
4. Unchanged f1 resume, equality with clean successful reference.
5. Invalid unique-index cleanup without deleting duplicate data; resumption explicitly BLOCKED.
6. Pre-e95 full synthetic backup restoration after committed archive deletion and later f1 failure; archive row and exact pre-migration row values recovered.

The first restore comparison failed on PostgreSQL predicate rendering. It was investigated, not discarded: initial logs/results remain under `initial-restore-comparison/`. Final comparison uses verified restored-backup catalogs and exact original row values. Only the already documented varchar-array-cast/element-cast partial-index deparse pair is normalized; its NULL-aware12-case truth-table equivalence receipt and raw catalogs are retained. No general schema-difference exclusion or application change was introduced.

## e95: committed archive deletion

Approved source remains `aee70d7863aae8e2e3587bb152ffa18373fcd934b29a2be3ee7df8583d3b27d3`; exact prior amendment is `op.drop_table('movie_credit_dedup_archive', if_exists=True)`. All other operations and revision parents remain unchanged. No predecessor creates that archive; it was a historical unrecorded precondition. Present archives are still deleted. Downgrade can recreate an empty table but cannot recover deleted records, and reversing tmdb nullability can fail after NULL values are admitted.

New drill: genuine d06ccd035314 baseline → synthetic movie/legacy-TV/provider/archive row → full fixture backup and verified independent restoration → apply e95 (archive absent after commit) → inject later f1 failure → restore pre-e95 backup into another owned database. **PASS_SYNTHETIC:** archive1row restored; rows equal the pre-migration values and verified backup-restoration catalog/sequence/version state matches. No Alembic downgrade or row fabrication used as recovery.

Production-qualified e95 recovery remains **BLOCKED** pending the protected full backup/handling qualification. The earlier Phase8.5 archive-present/absent/replay/transaction tests remain valid and were not repeated. e95 and f1 are already ancestors of current production c13; neither should run on its pending forward path.

## f1: transaction boundaries and exact affected indexes

Revision `f1a4c8d20501`, parent4301165dabd9, runs CREATE INDEX CONCURRENTLY in an Alembic autocommit block. Earlier statements can commit while a later failure leaves `alembic_version` at430. It sets lock_timeout5s and statement_timeout15minutes. After builds it attaches `uq_movie_credit_tmdb_credit` as a UNIQUE constraint, then resets timeouts. A constraint-owned index is a different recovery case from a failed unattached build.

Two unique indexes:

- `uq_movie_credit_tmdb_credit`: movie_credits(movie_id,tmdb_credit_id).
- `uq_movie_requests_active_email_external_id`: movie_requests(lower(email),external_movie_id), partial non-null ID and active PENDING/REVIEWING statuses. Use exact source predicate, not a reconstructed approximation.

Fourteen other indexes:

- `ix_alternative_titles_title_trgm`: alternative_titles, lower(title), GIN/trigram.
- `ix_movie_comments_movie_status_created`: movie_comments(movie_id,status,created_at).
- `ix_movie_credits_movie_role`: movie_credits(movie_id,credit_type,job).
- `ix_movie_ratings_source_status_due`: movie_ratings(source,status,next_check_at).
- `ix_movie_requests_status_created_at`: movie_requests(status,created_at).
- `ix_movies_created_at`: movies(created_at).
- `ix_movies_original_language_release`: movies(original_language,release_date).
- `ix_movies_original_title_trgm`: movies, lower(original_title), GIN/trigram.
- `ix_movies_popularity`: movies(popularity).
- `ix_movies_title_trgm`: movies, lower(title), GIN/trigram.
- `ix_movies_vote_average`: movies(vote_average).
- `ix_ott_availability_provider_date`: ott_availability(provider,ott_release_date).
- `ix_ott_availability_status_date`: ott_availability(status,ott_release_date).
- `ix_people_name_trgm`: people, lower(name), GIN/trigram.

Fault drill pre-created the ratings index to cause DuplicateTable later in f1. Six indexes differed from pre-f1 baseline: two unique indexes, alternative-title/comment/credit indexes created before failure, and the deliberately injected ratings conflict. Do not describe all six as created by the failed migration. Detailed definitions, readiness/validity and constraint ownership are in f1-partial-catalog.json. Rows and installed430 revision stayed unchanged.

## Exact tested cleanup — QA only, not a blanket production recipe

Preconditions: owned writer-free disposable fixture; installed revision exactly430; backup/baseline captured; every name belongs to the f1 allowlist and actual catalog delta; every target exists and is not constraint-owned. A separate production procedure would additionally require approved writer quiescence, current protected backup, schema/usage review and security continuity. CONCURRENTLY alone does not establish writer safety, and dropping a valid unique index temporarily removes its enforcement.

```sql
-- QA autocommit connection, not inside a transaction block.
SET lock_timeout = '5s';
SET statement_timeout = '30s';
DROP INDEX CONCURRENTLY public."ix_alternative_titles_title_trgm";
DROP INDEX CONCURRENTLY public."ix_movie_comments_movie_status_created";
DROP INDEX CONCURRENTLY public."ix_movie_credits_movie_role";
DROP INDEX CONCURRENTLY public."ix_movie_ratings_source_status_due";
DROP INDEX CONCURRENTLY public."uq_movie_credit_tmdb_credit";
DROP INDEX CONCURRENTLY public."uq_movie_requests_active_email_external_id";
```

One index per statement, no CASCADE, no IF EXISTS, no revision stamping, no DML. QA cleanup produced exact pre-f1 state; rerunning the unchanged migration produced the clean-success reference. If installed revision is f1, an index is attached to a constraint, baseline differs, names/definitions differ, duplicates exist or writers are uncontrolled: **STOP**. Do not execute these six statements mechanically or drop a constraint to make the guard pass.

Separate duplicate-credit drill: CREATE UNIQUE INDEX CONCURRENTLY fails UniqueViolation and leaves `uq_movie_credit_tmdb_credit` invalid. Catalog confirms indisvalid=false/not constraint-owned. QA removed only that failed index with the same guarded concurrent command. Exact rows remained unchanged, including one duplicate group. **Resume BLOCKED:** data-owner disposition and separate approval required; no automatic deduplication or row deletion.

## Locks, impact and safety limits

Concurrent builds avoid blocking ordinary writes but can wait on transactions; failed builds may leave invalid indexes. [PostgreSQL16 CREATE INDEX](https://www.postgresql.org/docs/16/sql-createindex.html). Concurrent drop also waits for conflicting transactions, cannot run in a transaction block or remove a constraint-backed index, and has restrictions including no CASCADE. Ordinary DROP INDEX takes a stronger table lock. [PostgreSQL16 DROP INDEX](https://www.postgresql.org/docs/16/sql-dropindex.html).

Index builds consume CPU/I/O/storage and interact with schema maintenance/vacuum; inspect actual pg_locks and progress/transaction age before any future operation. [PostgreSQL16 locking](https://www.postgresql.org/docs/16/explicit-locking.html). These fixtures do not qualify production-sized lock duration, query impact, disk headroom or a recovery-time objective. Timeout is a stop condition, not permission to increase deadlines. Interrupted cleanup requires a fresh catalog comparison, not blind retry. Failed uniqueness must be resolved through reviewed data policy; existing records remain preserved.

## Application rollback scenarios A–G

All operator assignments below are **NOT DESIGNATED**. Expected downtime is **NOT MEASURED**; do not promise a duration. No procedure below is execution authorization. All require an approved maintenance hold, exact artifact/configuration receipts, protected backup and security-fixed rollback controls. Preserve schema and live data where possible; restoring an older database is not a routine application rollback.

### A — Backend replacement fails

Detect failed startup/health, wrong digest, unexpected restart or existing API contract failure. Stop on any mandatory startup/health failure before traffic acceptance; no automatic repeated replacement. Release operator decides with rollback operator/security owner, all unassigned. Require exact qualified secure prior API digest, retained image, launch/config receipt and durable recovery journal. Revert only the API to a **security-fixed** admitted image with schema/authority retained, then verify health, movie reads, user/admin/WS revocation and other container identities. Current older production API cannot be assumed safe after security cutover. Downtime unknown; DB untouched by image rollback, but security validation/data compatibility remain mandatory.

### B — Frontend replacement fails

Detect wrong image/assets, missing old/new chunks, route/deep-link failure or broken critical movie/game flow. Any critical route/asset/consent regression blocks acceptance. Frontend/rollback operator unassigned. Require immutable baseline image and old-asset retention, Nginx/routing/cache fingerprints and privacy review. Restore only the approved pinned frontend/config, retain compatible assets, verify apex/www, cold/warm browsers, mobile, movie routes and Chess. No cache purge is authorized. Old frontend may restore older consent/tracking behavior; privacy acceptance is required. No DB loss expected from image-only change; downtime/cache recovery duration unmeasured.

### C — Migration succeeds, application fails

Detect schema at approved new revision but application gate failure. Any existing-feature/auth regression blocks traffic acceptance. Migration/security/rollback operators unassigned. Require proven old-image/new-schema compatibility and secure rollback image plus backup. Roll back application only, retain additive27tables/security history, keep TV flags OFF; verify old feature contracts and durable revocation. Do not downgrade c14/c15 (explicitly refuse) or drop populated s01. No automatic full DB restore; unrelated writes must be preserved. Downtime unknown; backup restoration could lose intervening data/security history and remains BLOCKED.

### D — TV activation fails

Detect catalogue/details/calendar failure, availability error, accessibility failure or unsafe private route exposure. Any critical contract/privacy/authorization failure requires disabling affected TV flags under separately approved operator action. Operator unassigned. Require qualified OFF configuration, images, flag receipt and review of frontend/backend flag alignment. Keep account/ingestion/schedules/publication/indexing OFF, restore last approved OFF application configuration and verify movies/games/auth plus private denial and no background imports. Retain series data for diagnosis. Downtime of TV may continue; existing-feature impact must be checked, not assumed absent. No data deletion required.

### E — Authentication regresses

Detect revoked/expired cookie acceptance, cross-user access, unauthenticated protected access, failed legitimate login/admin or WS revocation/reconnect defect. **One security invariant failure is an immediate NO-GO**; fail-closed denial remains in place while investigated. Security/rollback operators unassigned. Require independently trusted current history and an exact security-fixed rollback enforcing the same gate. Quarantine admission, retain authority/ledger, use admitted secure rollback only; verify logout/password/admin invalidation and HTTP/WS lifecycle. No downgrade to an ungated image, session reset or signing-key change is authorized. Service interruption/reauthentication may be required; no time guarantee. An older backup must not silently revive credentials.

### F — Existing movie functionality regresses

Detect critical homepage/search/detail/OTT/calendar/request/rating/SEO failure against retained contracts. One critical failure blocks release acceptance; noncritical thresholds need owner approval. Movie/release/rollback operators unassigned. Require exact compatible prior code and current schema/config snapshots. Disable new TV exposure and revert only reviewed affected application components using a secure pair; verify movie endpoints/data sentinels, community/admin/game behavior, jobs, media references and health. Do not reverse unrelated OTT corrections or restore whole DB for a code defect. Downtime unknown; image-only rollback preserves records but compatibility must be proved.

### G — Migration partially fails

Detect nonzero migration exit, revision/catalog mismatch, invalid indexes, interrupted journal or unknown outcome. Any such state blocks subsequent launch and retries until classified. DB recovery/security/release operators unassigned. Require before/after schema, installed revision, exact migration hashes, trusted security continuity and protected backup. Transactional failure: verify rollback from catalog, do not assume it. f1 autocommit: inspect every index/constraint and use separately approved guarded recovery; no blind re-execution. e95 committed archive loss: only verified pre-operation backup can recover rows; preserve intervening records/security history through approved reconciliation. Never stamp, force promotion or downgrade security tables. Full production restore remains BLOCKED; downtime/data loss cannot be bounded without a qualified backup/WAL/security history.

## Decision

**f1 RECOVERY PASS at isolated synthetic mechanics scope; duplicate-data resumption remains explicitly blocked. e95 RECOVERY BLOCKED for production qualification, with synthetic archive recovery PASS.** No new application change justified rerunning unrelated Phase9 tests. All actual production deployment/recovery and security-clearance gates remain in force.
