# Current production reconciliation — 4 October 2026

RECONCILIATION RESULT: NEEDS ATTENTION.

PRODUCTION MODIFIED: NO. No deployment, migration, service start/stop/recreation, volume mount/copy/deletion, restore, schema repair, notification POST, task invocation, or external automation change was performed. Only inspection, SELECT/read-only transactions, filesystem/hash reads, small public HEAD requests, and local evidence/report writes were used. This task did not resume the obsolete master release.

## Current authoritative snapshot

Current API: container `c08ef76263b6a8325762059d6efc33e975b3593f93497f7209f550a686b4003c`, image `sha256:35f021291d797a66a707211428f621ecb0ad59bb0785c4a4f860e5177b94c72c`.

Current frontend: container `295bdefc27ca27d2a3ecc74705927473e10ab3d16bd7e84b3b71d4769b06c2dc`, image `sha256:8e2f368d7e2c815456059562d0adeaef54e984aad72d7617a7bbbf5f0d9e03f9`.

Current worker: container `ff580650876dbada6af4eb0c89a539018a957996fdcd85788af58c75f263c3c7`, image `sha256:f85bd65c9201d167176c5d2ee519515b6161104585e75edefa52040129d61f95`.

Current beat: container `a260cf5da975fc4b31428d7795ae8e2c2cfe44bf08be977a06e44d49bf7cf93b`, image `sha256:183733abe5a9feb3d93dd2f14ac8f4f90ae0bc78517574110f5f0d93733f7574`.

RUNNING WORKERS: 1. RUNNING BEATS: 1. Both belong to indian-ott-tracker. No running project worker/beat was found; no service was stopped here. API/worker/beat changed externally again since the prior master precheck. All six healthchecked production services were running/healthy with restart counts 0; cloudflared was running with restart 0 and no healthcheck. Exact full runtime/labels/commands/networks/mounts/start times are preserved in `tmp/current-production-reconciliation-20261004/runtime.json`; final identities and health are in final-runtime.json. Reads were point-in-time, not an ongoing freeze of external changes.

Original PostgreSQL container `b354b8449e76bf33729127b416aa84d19b846d1d585b4871d3104883dc0be440`, image `sha256:33f923b05f64ca54ac4401c01126a6b92afe839a0aa0a52bc5aeb5cc958e5f20`, retains indian-ott-tracker_ott_postgres_data. Database identity remains ott_tracker at 172.21.0.3:5432. Original Redis be1376c7080966851786f1552980c442251e2190ed0e44a7b489ef0bd2272750 and tunnel 4f7cea3fb0cb32d41a728cae018521df8594380a7c6cbf1ffb80a2664ad6b1ea remain running. No credentials were printed.

## Migration chain and actual schema

CURRENT ALEMBIC: 4301165dabd9, including final SELECT check. API/worker/beat image heads all equal that revision.

MIGRATION CHAIN FROM e95e039d8930: **e95e039d8930 → 4301165dabd9**, exactly one migration. Chain resolved from each live image's migration graph, not inferred from filenames.

4301165dabd9 revision: 4301165dabd9; down_revision: e95e039d8930; branch_labels/depends_on: None.

4301165dabd9 PURPOSE: title/docstring says “Add api_environment to pinterest_pins”; exact live upgrade and downgrade bodies each contain only `pass`. The title is misleading as an operation description.

Every source operation category in this migration: CREATE TABLE 0; DROP TABLE 0; ALTER COLUMN 0; ADD COLUMN 0; DROP COLUMN 0; CREATE/DROP INDEX 0; CREATE/DROP UNIQUE constraint/index 0; UPDATE/DELETE/INSERT/backfill 0; other DDL/DML 0. Alembic bookkeeping advanced the revision, but this script executes no schema/data operation. Its downgrade likewise performs no application-schema operation; no direction was run, and downgrading beyond its parent would involve the unsafe historical migration.

4301165dabd9 DESTRUCTIVE: NO from inspected source. It depends on e95 being its parent, not on an additional intermediate migration. Exact local and live source inspected; source/migration hashes agree across all three current backend images.

Actual `pinterest_pins.api_environment` exists as character varying, NOT NULL, default 'production'. All current models include/use the mapped column and are structurally compatible with it. The no-op script cannot explain how that actual column was created, or prove absence of independent manual DDL. Do not attribute the column addition to this migration's title. Its origin needs deployment/backup/schema provenance review if material. No full audit of every independent DDL action is claimed.

TMDB_ID NULLABLE: YES; integer, no default; unique btree ix_movies_tmdb_id retained. TMDB_ID NULL COUNT: 6. Snapshot total movies: 44,465; non-NULL TMDB: 44,459. NULL rows remain valid; no backfill or NOT NULL change was performed.

MOVIE CREDIT UNIQUE GUARD: MISSING. No equivalent `(movie_id, tmdb_credit_id)` unique protection found. Retained `uq_movie_credit(movie_id, person_id, credit_type, job, character)` is not equivalent. Historical a8b9c0d1e2f3 creates an ordinary UNIQUE constraint on `(movie_id, tmdb_credit_id)`, treating NULL TMDB-credit values as distinct.

MOVIE REQUEST UNIQUE GUARD: MISSING. Historical f3b4c5d6e7f8 defines UNIQUE index on `(lower(email), external_movie_id)` with predicate `external_movie_id IS NOT NULL AND status IN ('PENDING','REVIEWING','FOUND')`. No current equivalent was found.

UNIQUENESS DATA CONFLICT: NO in the fresh duplicate-group SELECTs. Both exact historical non-NULL/active-key group counts are 0. SAFE TO RESTORE with respect to current data only; recheck immediately before any separately authorized DDL and review locking/runtime impact. Zero present duplicates does not compensate for missing future integrity enforcement.

All 17 requested removed search/composite indexes remain MISSING; individual classification list appears below. Current standalone/other unique indexes are not equivalent to the lost expression/composite/predicate definitions. ix_game_scores_game_best is CHANGED: current `(game_key, best_score)` ascending versus historical `(game_key, best_score DESC)`. No performance test was run; PostgreSQL can scan a btree backwards for a fixed game_key, so definition difference alone does not justify a cosmetic replacement. Review actual leaderboard ordering/tie-breakers before selecting a correction.

## Archive recovery evidence

ARCHIVE TABLE: MISSING; to_regclass check returns no table. No empty table or fake rows were created.

Historical evidence recorded four rows before e95 dropped the table. A newly reviewed existing local backup `backups/ott_tracker_deploy_backup.sql` (1,666,244,732 bytes, pre-incident file timestamp 3 October 2026 16:46:41 UTC) contains its CREATE TABLE and a complete COPY section for `(original_id, canonical_id, original_record, archived_at)` with **exactly four rows**. Row COPY-line SHA256s and completeness metadata were saved without displaying/copying the row contents. Exact archived records are available in that existing backup, making selective recovery technically plausible. This is stronger than aggregate-only evidence, but restored runtime correctness and identity with the last pre-DROP snapshot have not been tested. The per-line hashes are not the older DB aggregate fingerprint. Full backup restore integrity/authenticity remains to be verified in a separately authorized recovery plan. Other existing custom/physical backups were identified; none was restored. Archive recovery need not block restoration of runtime unique guards, and no runtime requirement for an empty archive was established.

## Storage existence, preservation and access

All four original Docker local volumes exist at separate roots:

- canonical media: indian-ott-tracker_ott_media_data, /var/lib/docker/volumes/indian-ott-tracker_ott_media_data/_data;
- canonical private: indian-ott-tracker_ott_private_uploads, /var/lib/docker/volumes/indian-ott-tracker_ott_private_uploads/_data;
- project media: project_ott_media_data, /var/lib/docker/volumes/project_ott_media_data/_data;
- project private: project_ott_private_uploads, /var/lib/docker/volumes/project_ott_private_uploads/_data.

PROJECT MEDIA VOLUME EXISTS: YES. PROJECT PRIVATE VOLUME EXISTS: YES. No volume was mounted/recreated/deleted. Existing Docker Desktop WSL filesystem access permitted read-only inspection of unmounted project roots without creating a helper container.

CANONICAL MEDIA: 146,985 regular files; 70,983,989,085 bytes at enumeration. CANONICAL PRIVATE: 3 files; 42,885 bytes. API and canonical worker both mount canonical media/private roots read/write. Beat has no media/private mount. Storage metadata is point-in-time; background writes can continue.

Project media exhaustive current path/size/content-SHA256 inventory: **504 files; 196,680,791 bytes**. Same-path comparison classifications: **A 13** canonical identical; **B 2** canonical conflicting; **C 489** project-only; **D 0** unreadable/unclassified in the successfully enumerated set. No alternative-path identical-content global search was performed; C means absent at the same relative path, not proof that identical bytes exist nowhere else. Symlinks excluded, names assumed ordinary public paths. No media was copied or overwritten.

Two B conflicts require manual review before any merge:

- `pinterest/pin-40125-now_streaming.png`: project 19,900 bytes, SHA256 5257631a7b5987e5e6fdf9dee11819e304d47a3caf48abf7091438bdc74c4ce9; canonical SHA256 0114c9c1e7d073ba7943cde7a5c5a30fa5f1795245e5fd4ec7d49e1630296559.
- `profiles/tmdb/person-22447.jpg`: project 41,899 bytes, SHA256 421bd052d6a2578e660a002f9413d4ba32b00d9392b5e7b45bc45ee6dda8a601; canonical SHA256 cd49d83743b7c78c46e9154a398e3603bec9eb3a9fdc7436a1c3c07d4b0fbd31.

PROJECT MEDIA PRESERVATION: PARTIAL in canonical storage, NOT PROVEN for complete preservation. All original 22 audited path tokens still exist in project storage and all 22 remain absent from canonical same paths. The 20 historical representative source content hashes match current project contents; two lacked old full content hashes. Project originals remain retained, so missing canonical paths do not establish physical deletion. The 13 current identical canonical files show only partial merging/overlap, not preservation of the complete source set. Project file growth from 23 to 504 also invalidates the old 22-file merge plan.

PROJECT PRIVATE PRESERVATION: PROVEN for the observed empty source set only. Fresh project-private count/hash enumeration found 0 files; previous empty-source evidence is consistent. This cannot reconstruct files that an external actor might have created and deleted between snapshots. No private data contents or unnecessary filenames were printed.

CANONICAL MEDIA HTTP: PASS. Small public HEAD requests all returned 200: posters/movie-27156-632817.jpg, backdrops/movie-13630-161403.jpg, logos/movie-34418-849160.png, profiles/tmdb/person-49365.jpg. This reverses the known poster 404 symptom without proving availability of every file.

PRIVATE REFERENCES: PASS at filesystem/root/source level. All three existing referenced screenshots are readable with matching nonzero sizes under the API's canonical private root (76, 76 and 42,733 bytes). Actual current request types include WEBSITE_ISSUE and INCORRECT_OTT; no DONATION_REPORT screenshot reference was found. Existing admin screenshot route's validated-basename/existence/private-response behavior is unchanged by exact source comparison. No authenticated private-image request was made or image displayed; authenticated route verification remains limited.

## Backend/source/startup compatibility

API/WORKER/BEAT COMPATIBILITY: PASS for inspected source/model/contracts, with runtime-path limitations. All **242 Python app/migration files** have identical SHA256s across the three current live images, with no missing/extra paths. Models/notification implementations, task names, Donation Report/Reminder, Pinterest/Instagram mappings and migration graph therefore agree at source level. Each live model/schema inspection reported no missing tables/columns, declared unique keys or nullability differences. This does not certify the missing migration-only unique guards, every dependency version, every task execution, or performance under load.

SAFE_NO_MIGRATION_COMMAND_AVAILABLE: YES, derived from exact current Config.Cmd and absent entrypoint:

`uvicorn app.main:app --host 0.0.0.0 --port 8000 --proxy-headers --forwarded-allow-ips=*`

Use future exec-form command array, pinned same validated image, after fresh compatibility review; no shell/Alembic chain. It was not run here. Inspected app.main startup connects/listens to Redis; it contains no migration/create_all/startup database DDL. Module import ensures the existing media directory exists; that is filesystem setup, not schema migration. No claim about uninspected future code or provider-side startup behavior.

CURRENT DURABLE STARTUP RUNS ALEMBIC: YES. Config.Cmd still contains sh -c `alembic upgrade head && uvicorn ...`; base Compose specifies build context, no immutable API image and no API command override. A future build/recreate can use different dirty sources and automatically execute Alembic. With explicit canonical project naming, volume names resolve correctly; implicit junction-based naming remains hazardous. Project-wide up/build can replace API/frontend/worker/beat; targeted --no-deps reviewed image-only operations are required for future work.

## Reminder contract and frontend candidate

DONATION REMINDER CONTRACT: PASS from exact source/OpenAPI; POST was not invoked. Same-origin/admin authorization, active registered recipient and verified-email guards remain; email configuration guard precedes 7-day database cooldown. Cooldown returns HTTP 429 with dated Singapore detail before rate-limit calls, db.add/commit/enqueue. Success response remains request_id/delivery_status. Worker uses notifications.contact_request_email and CONTACT_EMAIL_DONATION_REMINDER notification type; identical service source preserves handling. Admin support overview/contributions/donation-reports and public support config routes remain present.

OpenAPI generation emitted a duplicate operation-ID warning for render_for_crawler at /_render, an additional existing warning to review separately. It did not prevent inspected routes from appearing; no feature fix was made.

EVENT 84: SENT / attempts 7, sent_at 2026-10-04 05:23:17.730715+00. ADDITIONAL REMINDER EVENTS: 0 at initial and final SELECT checks. No send/retry/enqueue method invoked.

FRONTEND CANDIDATE: SAFE / EXACT CANDIDATE SAFE against current frontend baseline and inspected API contracts; not globally safe to deploy now. Retained candidate image ID matches sha256:d15584f11e697595c38b4a99d5c12ff1eb42622a01ad5405ee0ecf8b72456642. All 43 previously reproduced live build/static assets have identical current hashes, with only default Nginx 50x.html outside the build manifest; total served files 44. Live frontend container/image unchanged. Previous surgical candidate evidence preserves unaffected chunks/admin-login/Donation-PayNow/Donation Report/Games/Search/Deep Search/Request Movie/movie collection previews; current baseline source includes MovieCollection View More and DonationReport/DeepSearch. No newer generated functionality was detected in live asset comparison. Existing candidate test/build/QA evidence remains historical and was not rerun or used to deploy in this read-only task. Candidate changes only reminder feedback/CSS, with route/error shape still compatible.

## Deployment provenance and decisions

LATEST DEPLOYMENT PROVENANCE: PARTIAL. API/worker/beat creation times cluster at 2026-10-04 14:43:45 UTC, starts at 14:43:55 UTC; labels specify project indian-ott-tracker but the junction directory C:\Users\YOUR_USER\indian-ott-tracker\project and its base docker-compose.yml. This identifies Compose material/project/path, not the invoking process/operator, exact migration execution or a deployment freeze. No person is attributed.

The local scripts/safe-production-deploy.ps1 is visibly malformed (missing variable names/invalid expressions), and its intended tail builds/updates api/frontend/worker/beat without an explicit -p. Do not assume it was executed successfully or use it as a safe release mechanism. Existing recovery script explicitly sets canonical project but starts many services and retains old image overrides; it is not a validated current API-only no-migration recipe. No script was edited/executed. Unknown external automation remains uncontrolled.

STORAGE: NEEDS REPAIR/review for unresolved project-file preservation and conflicts; canonical API access itself works.

SCHEMA: NEEDS FORWARD CORRECTION for missing proven unique protections and reviewed missing indexes; archive recovery separately feasible from existing backup.

API STARTUP: NEEDS DURABLE NO-MIGRATION OVERRIDE.

BACKGROUND TOPOLOGY: SAFE at snapshot, one canonical pair/no live duplicates.

FRONTEND CANDIDATE: SAFE against inspected current baseline, pending production prerequisites.

EXTERNAL DEPLOYMENT CONTROL: NEEDS ATTENTION.

SAFE_TO_PREPARE_FINAL_REPAIR: YES, using this revision/source baseline and explicit conflict/external-drift gates; preparation is not execution authorization. Resolve two hash conflicts and account for all 504 current files before any non-destructive merge. Recheck counts immediately before future action.

SAFE_TO_DEPLOY_FRONTEND_NOW: NO. Missing integrity guards, unresolved file preservation, automatic-migration startup and uncontrolled external deployment remain.

NEXT AUTHORIZED ACTION: obtain separate updated repair authorization; coordinate/freeze external deployment source, prepare a conflict-reviewed media preservation plan, durable exact-image no-migration API override, and tested narrowly scoped forward correction from 4301165dabd9 with pre-DDL backup. Selective archive recovery should be separately proven against the existing backup, not invented. Only after those production gates pass should the unchanged compatible frontend candidate be released. No such action was performed here.

Evidence directory: tmp/current-production-reconciliation-20261004. It contains exact runtime/source graph/hashes, schema/model assertions, full public project-file path/size/SHA256 classification, private counts/tokens, archive backup metadata, public HTTP results, sanitized effective Compose, candidate/live manifests, and final donation/runtime snapshots. Unrelated working-tree changes were preserved.

## Every requested index classification

- ix_alternative_titles_title_trgm: **MISSING**. 
- ix_keywords_name_trgm: **MISSING**. 
- ix_movie_comments_movie_status_created: **MISSING**. 
- ix_movie_credits_movie_role: **MISSING**. 
- ix_movie_ratings_source_status_due: **MISSING**. 
- ix_movie_requests_status_created_at: **MISSING**. 
- ix_movie_trailers_movie_available: **MISSING**. 
- ix_movie_trailers_movie_primary: **MISSING**. 
- ix_movies_created_at: **MISSING**. 
- ix_movies_original_language_release: **MISSING**. 
- ix_movies_original_title_trgm: **MISSING**. 
- ix_movies_popularity: **MISSING**. 
- ix_movies_title_trgm: **MISSING**. 
- ix_movies_vote_average: **MISSING**. 
- ix_ott_availability_provider_date: **MISSING**. 
- ix_ott_availability_status_date: **MISSING**. 
- ix_people_name_trgm: **MISSING**. 
- ix_game_scores_game_best: **CHANGED**. CREATE INDEX ix_game_scores_game_best ON public.game_scores USING btree (game_key, best_score)

## Exact per-service runtime details


### /indian_ott_api

Project indian-ott-tracker; source directory C:\Users\YOUR_USER\indian-ott-tracker\project; config C:\Users\YOUR_USER\indian-ott-tracker\project\docker-compose.yml. Created 2026-10-04T14:43:45.12106678Z; started 2026-10-04T14:43:55.57067596Z. Status running/healthy, restarts 0. Command: sh -c alembic upgrade head && uvicorn app.main:app --host 0.0.0.0 --port 8000 --proxy-headers --forwarded-allow-ips=*. Networks: indian_ott_network.

- Mount volume: /var/lib/docker/volumes/indian-ott-tracker_ott_media_data/_data → /app/media, RW=True, volume indian-ott-tracker_ott_media_data.
- Mount volume: /var/lib/docker/volumes/indian-ott-tracker_ott_private_uploads/_data → /app/private_uploads, RW=True, volume indian-ott-tracker_ott_private_uploads.

### /indian-ott-tracker-worker-1

Project indian-ott-tracker; source directory C:\Users\YOUR_USER\indian-ott-tracker\project; config C:\Users\YOUR_USER\indian-ott-tracker\project\docker-compose.yml. Created 2026-10-04T14:43:45.120966516Z; started 2026-10-04T14:43:55.567313659Z. Status running/healthy, restarts 0. Command: celery -A app.workers.celery_app.celery_app worker --loglevel=INFO. Networks: indian_ott_network.

- Mount volume: /var/lib/docker/volumes/indian-ott-tracker_ott_media_data/_data → /app/media, RW=True, volume indian-ott-tracker_ott_media_data.
- Mount volume: /var/lib/docker/volumes/indian-ott-tracker_ott_private_uploads/_data → /app/private_uploads, RW=True, volume indian-ott-tracker_ott_private_uploads.

### /indian-ott-tracker-beat-1

Project indian-ott-tracker; source directory C:\Users\YOUR_USER\indian-ott-tracker\project; config C:\Users\YOUR_USER\indian-ott-tracker\project\docker-compose.yml. Created 2026-10-04T14:43:45.090381742Z; started 2026-10-04T14:43:55.564134642Z. Status running/healthy, restarts 0. Command: celery -A app.workers.celery_app.celery_app beat --loglevel=INFO --schedule=/tmp/celerybeat-schedule. Networks: indian_ott_network.


### /indian_ott_postgres

Project indian-ott-tracker; source directory C:\Users\YOUR_USER\Development\indian-ott-tracker; config C:\Users\YOUR_USER\Development\indian-ott-tracker\docker-compose.yml. Created 2026-10-04T10:53:12.330449855Z; started 2026-10-04T10:53:23.296260947Z. Status running/healthy, restarts 0. Command: postgres. Networks: indian_ott_network.

- Mount volume: /var/lib/docker/volumes/indian-ott-tracker_ott_postgres_data/_data → /var/lib/postgresql/data, RW=True, volume indian-ott-tracker_ott_postgres_data.

### /indian_ott_redis

Project indian-ott-tracker; source directory C:\Users\YOUR_USER\Development\indian-ott-tracker; config C:\Users\YOUR_USER\Development\indian-ott-tracker\docker-compose.yml. Created 2026-10-04T10:53:12.326868784Z; started 2026-10-04T10:53:23.294855685Z. Status running/healthy, restarts 0. Command: redis-server. Networks: indian_ott_network.

- Mount volume: /var/lib/docker/volumes/15b98648ea4df261b525740a3fdb3f4341c6f97a40a3dad1697f2241ac7c3416/_data → /data, RW=True, volume 15b98648ea4df261b525740a3fdb3f4341c6f97a40a3dad1697f2241ac7c3416.

### /indian-ott-tracker-frontend-1

Project indian-ott-tracker; source directory C:\Users\YOUR_USER\Development\indian-ott-tracker; config C:\Users\YOUR_USER\Development\indian-ott-tracker\docker-compose.yml. Created 2026-10-03T18:16:36.005287203Z; started 2026-10-03T18:16:36.475311879Z. Status running/healthy, restarts 0. Command: nginx -g daemon off;. Networks: indian_ott_network.


### /indian_ott_cloudflared

Project indian-ott-tracker; source directory C:\Users\YOUR_USER\Development\indian-ott-tracker; config C:\Users\YOUR_USER\Development\indian-ott-tracker\docker-compose.yml,C:\Users\YOUR_USER\Development\indian-ott-tracker\ops\recovery-20261004\images.override.yml. Created 2026-10-03T16:15:58.082387931Z; started 2026-10-03T16:15:59.72194321Z. Status running/, restarts 0. Command: tunnel --no-autoupdate --config /etc/cloudflared/config.yml run. Networks: indian_ott_network.

- Mount bind: C:/Users/anadh/.cloudflared → /etc/cloudflared, RW=False, volume .
