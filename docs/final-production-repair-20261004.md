# Final production repair and release — 4 October 2026 baseline

MASTER RESULT: PASS.
PRODUCTION MODIFIED: YES.

Execution crossed into 5 October Singapore time; evidence timestamps use UTC on 4 October. This report follows the current authorization, not obsolete historical release prompts.

## Preflight

INITIAL ALEMBIC: `4301165dabd9`.
INITIAL API IMAGE: `sha256:35f021291d797a66a707211428f621ecb0ad59bb0785c4a4f860e5177b94c72c`.
INITIAL FRONTEND IMAGE: `sha256:8e2f368d7e2c815456059562d0adeaef54e984aad72d7617a7bbbf5f0d9e03f9`.
INITIAL WORKER IMAGE: `sha256:f85bd65c9201d167176c5d2ee519515b6161104585e75edefa52040129d61f95`.
INITIAL BEAT IMAGE: `sha256:183733abe5a9feb3d93dd2f14ac8f4f90ae0bc78517574110f5f0d93733f7574`.
RUNNING WORKERS: 1 canonical. RUNNING BEATS: 1 canonical. Running project duplicates: 0.
All six healthchecked services were healthy; cloudflared was running. Original database `ott_tracker` and original PostgreSQL volume were preserved. Event 84 was SENT, attempts 7, with no additional reminder events.

Full identity, command, mount, Compose path, start-time and restart evidence: `tmp/final-production-repair-20261004/stage0-services.json` and `stage0-runtime.json`.

## Media preservation

PROJECT MEDIA BEFORE: 504 files, 196,680,791 bytes.
A IDENTICAL: 14. B CONFLICT: 1. C PROJECT ONLY: 489. D UNKNOWN: 0.
PROJECT PRIVATE: 0 files before and after.
FILES COPIED TO CANONICAL: 489. COPY HASH VERIFIED: YES, every copied source/destination SHA256 matched.
FILES OVERWRITTEN: 0. ALL PROJECT FILES ACCOUNTED FOR: YES.
PROJECT VOLUME RETAINED: YES; all source files retained.
Final comparison: 503 identical, 1 preserved same-path conflict, 0 remaining project-only files.

CONFLICT 1 DECISION, `pinterest/pin-40125-now_streaming.png`: fresh comparison found identical content in both volumes, unlike the older reconciliation. No overwrite or conflict replacement was performed. The existing canonical published reference remained intact.

CONFLICT 2 DECISION, `profiles/tmdb/person-22447.jpg`: the DB references this canonical profile path. Both versions are valid 400×600 JPEGs; neither evidence nor a current source established that the project version should replace canonical. Canonical wins by the authorized default. Both copies were preserved outside public storage in `backups/final-production-repair-20261004-conflicts/`; originals remain in their respective volumes.

Project hash: `421bd052d6a2578e660a002f9413d4ba32b00d9392b5e7b45bc45ee6dda8a601` (41,899 bytes).
Canonical hash: `cd49d83743b7c78c46e9154a398e3603bec9eb3a9fdc7436a1c3c07d4b0fbd31` (34,393 bytes).
Preserved copies match these hashes. No DB reference was changed.

CANONICAL MEDIA HTTP: PASS, representative poster/backdrop/logo/profile returned 200, including `/media/posters/movie-27156-632817.jpg`.
PRIVATE REFERENCES: PASS, all three existing references were readable in canonical private storage. Private images and paths were not exposed publicly.

Evidence: project inventories before/after, `media-preservation.tsv`, `conflict-db.json`, and `stage1-storage.json` in the task evidence directory.

## API startup

PRE API: `c08ef76263b6a8325762059d6efc33e975b3593f93497f7209f550a686b4003c`.
POST API: `8299586d7f94a3a9db122c6fbf7c355270f33e9ff13f57c516b0c63a1d0a270d`.
API IMAGE: unchanged exact initial image.
API COMMAND: `uvicorn app.main:app --host 0.0.0.0 --port 8000 --proxy-headers --forwarded-allow-ips=*`.
AUTOMATIC ALEMBIC: NO.
CANONICAL MEDIA MOUNT: YES. CANONICAL PRIVATE MOUNT: YES.
NON-API SERVICES CHANGED during this stage: NO.

The explicit canonical Compose API-only operation used `--no-deps --no-build --pull never`. Health and representative media passed afterwards; no Alembic startup appeared in logs. Durable immutable-image/direct-command override and rollback counterpart are in `ops/final-production-repair-20261004/`.

## Database correction

BACKUP: PASS. PostgreSQL custom-format dump completed before DDL at `2026-10-04T16:23:02.3015294Z`.
Path: `backups/final-repair-pre-ddl-20261004T162253Z.dump`.
Size: 146,609,402 bytes. SHA256: `985f499d09845468536784daf2cbb01a4f27ff29c80edfb048b193ba4cf11a13`.
`pg_dump` exited 0; `pg_restore --list` succeeded with 852 TOC lines. No production restore was performed.

REVISION BEFORE: `4301165dabd9`.
NEW CORRECTIVE REVISION / REVISION AFTER: `f1a4c8d20501`.
Source: `alembic/versions/f1a4c8d20501_restore_runtime_integrity_and_query_indexes.py`.
TMDB_ID NULLABLE: YES. TMDB_ID NULL COUNT: 6, unchanged.
MOVIE CREDIT UNIQUE: RESTORED, valid unique constraint `(movie_id, tmdb_credit_id)`.
MOVIE REQUEST UNIQUE: RESTORED, valid partial unique index on `(lower(email), external_movie_id)` for non-null external IDs and active PENDING/REVIEWING/FOUND requests.
Immediate pre-DDL and final duplicate groups: 0 for both protections.

RESTORED INDEXES, all definitions matched disposable verification and all are valid:

- `ix_alternative_titles_title_trgm`: lower-title fuzzy alternative-title search.
- `ix_movie_comments_movie_status_created`: movie/status filtering with chronological comment retrieval.
- `ix_movie_credits_movie_role`: movie credit/type/job filtering and maintenance.
- `ix_movie_ratings_source_status_due`: source/status/due refresh selection.
- `ix_movie_requests_status_created_at`: status/created ordering in request maintenance.
- `ix_movies_created_at`: recent movie selection.
- `ix_movies_original_language_release`: language/release filtering.
- `ix_movies_original_title_trgm`: lower-original-title fuzzy search.
- `ix_movies_popularity`: popularity ordering.
- `ix_movies_title_trgm`: lower-title fuzzy search.
- `ix_movies_vote_average`: rating ordering used by the movie repository.
- `ix_ott_availability_provider_date`: provider/date OTT selection.
- `ix_ott_availability_status_date`: status/date calendar selection.
- `ix_people_name_trgm`: lower-name fuzzy people search.

DEFERRED INDEXES: `ix_keywords_name_trgm` because its historical lower(name) expression does not match current plain-name ILIKE predicates; `ix_movie_trailers_movie_available` and `ix_movie_trailers_movie_primary` because current retrieval filters availability/primary in Python after indexed movie-ID retrieval. No demonstrated current SQL benefit justified restoring them blindly.

GAME INDEX DECISION: retain current `(game_key, best_score ASC)` definition. Current per-game descending leaderboard can use reverse B-tree traversal; the tiny current table's EXPLAIN chose sequential scan/sort. No established performance requirement justified cosmetic historical rebuilding.

ARCHIVE TABLE: DEFERRED. Current runtime does not require `movie_credit_dedup_archive`. Existing `backups/ott_tracker_deploy_backup.sql` retains its CREATE and complete four-row COPY section; no fabrication/restoration occurred.

Disposable database tests passed upgrade, exact schema assertions, new-revision-only downgrade, reupgrade, nullable TMDB IDs, one migration head, API imports and worker imports. Focused backend tests: 45 passed, 11 existing deprecation warnings. Production application was not restarted to trigger DDL. The intentionally mounted one-shot migration completed successfully. No unrelated schema changes were requested or applied. Five-minute schema observation passed before frontend release.

Important graph delivery detail: immutable running images retain the old migration graph; the corrective file was delivered to the one-shot migration container and local source. Direct API startup prevents automatic migration. Future intentional migrations must use the reviewed current graph; future application builds should include this migration file. This additive correction is compatible with current API/worker models.

## Frontend release and verification

PRE FRONTEND: `295bdefc27ca27d2a3ecc74705927473e10ab3d16bd7e84b3b71d4769b06c2dc`, initial frontend image above.
POST FRONTEND: `9fd2c728cae5884dadb748bfba6234c84d574f5fcdc3202f16ee7392e9937540`.
RELEASED IMAGE: `sha256:d15584f11e697595c38b4a99d5c12ff1eb42622a01ad5405ee0ecf8b72456642`.
CANDIDATE: EXACT, not rebuilt or modified by this task. Fresh live-baseline comparison matched all 43 generated baseline files; the additional file was default nginx `50x.html`. The previously reviewed difference is reminder-feedback placement and narrowly scoped confirmation-checkbox styling. Other generated feature chunks and QR hash remained equivalent.

TESTS: fresh focused frontend tests 24/24 passed. Existing candidate evidence records full frontend suite 385 passed and successful production build; no candidate source changed after that validation. Initial sandbox/esbuild access failure was corrected by rerunning with workspace access. An initial disposable Python harness path issue and ambiguous local-browser checkbox locator were corrected; product tests then passed.
BUILD: existing verified candidate production build PASS; immutable artifact deployed without a rebuild from unrelated dirty source.
RESPONSIVE: 65 live GET-only browser page checks across 320, 375, 390, 430 and 1280 pixels passed HTTP 200, without horizontal overflow or page runtime exceptions. Routes: home, login, admin login, Donate, Games, Search, Deep Search, Request Movie, representative movie/person, Discover, OTT and the actual calendar navigation route `/calendar/this-week`. The initial `/calendar/upcoming` test URL was unsupported (API 404); the corrected navigation route was retested at every width. Deep Search redirects correctly to unified Search. Existing donation-report UI/code is retained; no live report was submitted.
Live collection checks: 14 expansion/collapse cases passed across all five widths; Comments stayed below the Cast/Crew/Pictures containers with no horizontal overflow. A representative mobile full-page screenshot was inspected.

Console/resource inspection: no JavaScript page exceptions. Expected logged-out auth GETs returned 401. The externally injected Cloudflare analytics beacon is blocked by the current CSP; this noncritical existing warning remains unchanged. The browser safety guard also blocked mutation/telemetry requests. No Cloudflare/CSP change was made.

PayNow QR loaded at every width, natural size 365×365 and displayed square without distortion. Verified asset was not altered or decoded. Donate navigation and public donation page remained available.

REMINDER UI: PASS by current source, 24 focused tests and local mock browser verification. Loading, queued, cooldown, eligibility, session and failure feedback are covered by tests. Local mock browser checks at all five widths confirmed loading then cooldown feedback inside the control section, in view after scrolling to that section, and a normal 13px checkbox. Production POSTs were blocked; no authenticated live reminder was submitted. Authenticated administrative action verification is therefore deliberately limited to source/tests/local mock, as permitted by this task.

Rollback: immediate pre-release frontend image remains retained and is pinned by `ops/reminder-ui-20261004/rollback.override.yml`; it includes the current admin-login fix. Target frontend only using canonical project/no-dependency options. Do not downgrade database or undo media preservation for frontend rollback.

## Donation safety and topology

EVENT 84: SENT / attempts 7, same original sent timestamp.
ADDITIONAL REMINDER EVENTS: 0.
REMINDER EMAIL SENT BY TASK: NO. No SMTP invocation, retry, fake recipient/event or cooldown bypass occurred.
FINAL WORKERS: 1 canonical. FINAL BEATS: 1 canonical. PROJECT DUPLICATES: 0 running.
POSTGRES RECREATED: NO. REDIS RECREATED: NO. CLOUDFLARED RECREATED: NO.
Worker/beat were not recreated. API and frontend were the only production services recreated, in separate gated stages.

## Durability, rollback and preserved work

EXPLICIT CANONICAL PROJECT: YES.
API NO-MIGRATION STARTUP: YES.
CANONICAL STORAGE: YES.
EXTERNAL DEPLOYMENT SOURCE CONTROLLED: NO. Its invoking mechanism remains unidentified. The reviewed durable composition is documented in `ops/final-production-repair-20261004/README.md`; it pins API/frontend/background images and canonical storage. This does not prove that an unknown external deployer will honor it.

Git branch remains `codex/otttracker-production-domain`, HEAD `aa13a7c57ac6a12cb4c4b8bb0d9ea2c782cbc6c1`. No commit/push/reset/rebase/clean was performed. The large existing dirty working tree, including Donation/Games/MovieCollection/Pinterest/backend/frontend work and research artifacts, was retained. New task files are the forward migration, narrow operations documentation/overrides, this report, and local backups/evidence. Production release uses immutable reviewed images; it does not represent deployment of all dirty source.

Evidence directory: `tmp/final-production-repair-20261004/`. Screenshots and JSON reports are local; no private screenshot contents or PayNow payload are included in this report.

## Final stability result

OBSERVATION: 645.9 seconds, from 10/04/2026 16:33:21 to 10/04/2026 16:44:07, with 9 successful snapshots after all production mutations completed.
EXTERNAL DRIFT: NO during the authorized operation and observation. ALL SERVICES HEALTHY: YES; cloudflared running. Restart counts remained zero; identities and start times remained stable. API remained direct Uvicorn; API/worker canonical mounts remained intact. Database revision and event 84 remained unchanged, with no new reminder events. Final schema error scans for API/worker found no matching errors. Disposable test resources were removed without touching production volumes/services.

STORAGE COMPLETE: YES. API STARTUP FIXED: YES. SCHEMA CORRECTED: YES. REMINDER UI LIVE: YES. SAFE FOR NORMAL OPERATION: YES.

REMAINING ATTENTION: the unknown external deployment source remains uncontrolled; future application builds must include the new migration graph. Optional four-row archive recovery and three deferred indexes require separate justified review. The existing blocked analytics-beacon CSP warning remains. No private data, PayNow payload, credentials or reminder emails were exposed/generated by this task.


