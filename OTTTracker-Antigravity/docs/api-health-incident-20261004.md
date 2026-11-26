# API health incident — 4 October 2026

**Production API health is restored and confirmed.** An independent operation replaced the failed API before this investigation could repair it. This task performed read-only production verification and no production replacement, restart, migration, reminder delivery or frontend deployment.

INCIDENT STATUS: **NEEDS ATTENTION** for deployment/storage and migration-scope review; the startup/restart failure itself is resolved. The current API stayed healthy with restart count zero across checks, from its 11:03:28 UTC startup through approximately 11:10:57 UTC (19:03:28–19:10:57 SGT).

## Required report

- CURRENT API CONTAINER: `f0643ea07bcbec18b321ff128b0e7c4c4c5c326ff35abfd0bd1145f8a6936ff2`; name `/5b634c4f60e8_indian_ott_api`.
- CURRENT API IMAGE: `sha256:b0b16ce36c7985bc7427a4b4d45d6107564b36c3737ffda6149bc248245d8c1f`.
- RESTART COUNT: **0**; running/healthy; exit code 0; started `2026-10-04T11:03:28.889412322Z`.
- ROOT CAUSE: failed image startup ran Alembic migration `e95e039d8930`, whose upgrade attempted `movies.tmdb_id nullable=False` despite six existing NULL values. PostgreSQL rejected the NOT NULL operation before application startup could complete. Classification **E, schema/migration mismatch**, caused by a defective migration definition.
- EXACT STARTUP ERROR: retained PostgreSQL log: `ERROR: column "tmdb_id" of relation "movies" contains null values`. This is a NOT NULL violation. The original failing API container was removed independently; its Python traceback/exception wrapper and restart count are no longer available. No exact Python wrapper class is claimed from unavailable logs.
- EXTERNAL API REPLACEMENT CONFIRMED: **YES**; removed failing container and independently running replacement observed. Actor/authorization attribution is **UNKNOWN**.
- CURRENT DB: **ott_tracker**, reached at PostgreSQL server `172.21.0.3`; this matches the running production PostgreSQL container IP.
- DB VOLUME PRESERVED: **YES**, `indian-ott-tracker_ott_postgres_data` still mounted at `/var/lib/postgresql/data`; PostgreSQL healthy.
- CURRENT ALEMBIC REVISION: **e95e039d8930**.
- API EXPECTED REVISION: **e95e039d8930**, the current image's sole Alembic head.
- MIGRATION REQUIRED: **NO now**; current head is already applied by the independent replacement. **No migration was run by this task.** The earlier failed startup did require resolving its migration defect; this task did not authorize or execute that external migration.
- ENVIRONMENT: **PASS against current established worker runtime**, decoded runtime values compared in memory. Historical failing-container values are unavailable and cannot be claimed identical.
- MISSING DEPENDENCY: **NO evidence**; retained failed image imported `app.main` successfully in a network-disabled isolated test; current image starts successfully; failed/current requirements are byte-identical.
- APPLICATION DEFECT: **YES in the failed migration**, not a proven Python import/Instagram registration failure.
- API REPAIR PERFORMED BY THIS TASK: **NO**.
- REPAIR OBSERVED EXTERNALLY: current image changes `app/models/movie.py` to optional/nullable TMDB ID and changes the migration's upgrade to nullable=True (downgrade to nullable=False). Current logs show the migration completed and Uvicorn started.
- API HEALTH AFTER: **PASS**; healthy, restart count 0, direct `/health` successful, DB query and Redis PING successful, no current startup traceback found.
- OTHER SERVICES CHANGED BY THIS TASK: **NO**.
- WORKER HEALTH: **PASS**.
- EVENT 84: **SENT / attempts 7**, sent_at `2026-10-04 05:23:17.730715+00:00`.
- EVENT 84 CHANGED: **NO**.
- NEW REMINDER / NEW EMAIL FROM THIS TASK: **NO / NO**. One total reminder and one donation-reminder delivery remain; original request and dedupe-event counts each one. No SMTP/delivery/retry function or reminder endpoint was called by this task.
- FRONTEND UI FIX DEPLOYED: **NO**.
- SAFE TO RESUME FRONTEND-ONLY RELEASE: **NO until the independent API deployment's changed media/upload mounts and migration scope are reviewed**. API availability is no longer the blocker, and no frontend patch rework is indicated. Any later frontend release must freshly verify its unchanged baseline and current API health/contract; it remains a separate task.
- NEXT ACTION: have the independent API deployment operator confirm the intended Compose project, media/private-upload storage, and the broad migration effects listed below. Do not blindly roll back the API or database, copy volumes, or run another migration to address an unproven data issue.

## Incident snapshot and timeline

The previously observed failed API was container `bea3e94ea02b905600ed0aa0691775569a9c8a3b701eb0f843d581ba7f328cfd`, image `sha256:6d580980a5ef6da43ba5d5dc53bd05df012091504ccd9399a4570ccde299c4d8`, restarting/unhealthy in the preceding frontend release preflight. Those are historical observations, not a newly captured live failed-container snapshot.

At this task's first read-only inspection, `indian_ott_api` no longer existed. A focused container inventory found the replacement `f0643ea07bcb…`, Compose project **project**, service **api**, listening on existing `127.0.0.1:8000`, on `indian_ott_network`. It progressed from health starting to healthy without an action by this task. Its logs contain server-process start, application-startup complete and Uvicorn listening messages.

Retained PostgreSQL logs show the first bounded relevant failure at **10:56:42.256 UTC / 18:56:42.256 SGT**, recurring through **11:00:34.943 UTC**. The startup image command is:

```text
alembic upgrade head && uvicorn app.main:app --host 0.0.0.0 --port 8000 --proxy-headers --forwarded-allow-ips=*
```

The failed migration's `upgrade()` specified `nullable=False`. That aligns with the repeated database error and prevents the chained Uvicorn command from running after migration failure. Current startup logs show `Running upgrade d06ccd035314 -> e95e039d8930`, followed by completed application startup. The current migration specifies nullable=True; database metadata confirms movies.tmdb_id is nullable, with six NULL rows remaining. No movie values were corrected/deleted by this investigation.

## Source, dependency and Instagram investigation

Application, migration and requirements files were extracted from retained failed and current images. The exact immediately preceding healthy image `sha256:dff6bb8afa13752ea3cb29b8337f23a58d77874d2a711183ff8ab8322a4b9edc` was no longer retained, so its complete exact-image source comparison could not be performed. A preserved earlier healthy API source checkpoint was used and explicitly labeled as such; it is not claimed to be the missing image's exact contents.

Earlier healthy source checkpoint → failed image application changes:

- api/v1/instagram.py
- api/v1/pinterest.py
- config/settings.py
- main.py
- models/pinterest.py
- services/instagram/client.py
- services/instagram/publishing.py
- services/ott/ai_research.py
- services/pinterest/client.py
- services/pinterest/publishing.py
- services/pinterest/token_manager.py
- workers/tasks.py

This checkpoint comparison found no changes in app/database, models/__init__.py or Instagram model declarations. It does not establish the precise history of every intervening deployment. Failed → current image changes are exactly **app/models/movie.py** and **alembic/versions/e95e039d8930_make_tmdb_id_nullable_and_add_pinterest_.py** among the extracted source/dependency/migration files. Requirements are unchanged between those two images. The model/migration differences are limited to TMDB-ID nullability.

The failed image's import test used `--network none`, test configuration and no production mounts/credentials; `import app.main` passed. It emitted an optional OMDb-not-configured warning, not an import failure. No interactive dependency installation was performed. Current Instagram route registration and model imports work; existing `instagram_oauth_tokens` and `instagram_posts` tables were found. Evidence does not implicate a missing Instagram dependency/model relationship/configuration requirement as the startup failure.

## Runtime configuration and database checks

Database, PostgreSQL, Redis, ADMIN_PASSWORD_HASH, SECRET_KEY, ADMIN_SESSION_SECRET, SMTP, Discord endpoint/shared-secret settings, frontend origins, environment mode and public SITE_URL values matched between current API and current healthy worker runtime. Secret values were never printed or saved; only MATCH/DIFFERENT/MISSING results were saved. This compares actual decoded runtime environments, not Compose's dollar-escaped rendering. It does not reconstruct the removed failing API's environment.

Read-only SQL verified DB name, applied revision, current migration head, nullable TMDB-ID column, Pinterest refresh-token-expiry column, Instagram tables and original reminder/event state. Redis PING succeeded. No DDL or DML was executed by this task.

### Independent deployment differences requiring review

The replacement API's `/app/media` and `/app/private_uploads` mounts are **project_ott_media_data** and **project_ott_private_uploads**. The established production volumes **indian-ott-tracker_ott_media_data** and **indian-ott-tracker_ott_private_uploads** still exist, and the worker still uses those established volumes. These names differ. This audit did not compare private file contents, prove file loss, copy data, switch mounts or assume empty volumes. API/worker storage consistency must be confirmed by the independent deployment operator.

Although titled as TMDB-nullability/Pinterest-expiry work, applied migration e95e039d8930 also contains numerous index/constraint changes and `drop_table('movie_credit_dedup_archive')`. These are broader than the two-line nullability correction. The existing log confirms migration execution; this audit did not establish the before/after contents of every affected object or authorization for that external schema work. Do not downgrade or restore data speculatively. No additional migration is currently required for API startup.

## Health and read-only smoke results

- Direct API `http://127.0.0.1:8000/health`: healthy.
- Live homepage, /login, /admin/login, /donate, /games, /search, /request-movie: HTTP 200.
- `/api/v1/support/config`: HTTP 200, PayNow configured.
- PayNow asset: HTTP 200 and verified unchanged SHA256 `9fc9e8e1b7241b153bbc9af1f2fc8add6b1e70cf2b76ab55dbf0247d3805b0ba`.
- `/api/v1/search?q=Drishyam`: successful JSON response.
- Admin Donations list API: HTTP **401** without credentials, expected authentication protection; no authenticated write/form submission was tested.
- Current reminder endpoint remains registered. No reminder button was pressed.
- Current startup logs inspected: no traceback, application startup complete.

These are bounded read-only smoke checks, not a claim of complete feature/data equivalence or proof that external migration/storage changes are harmless. OpenAPI inspection emitted the existing duplicate-operation-ID warning for the crawler renderer; it did not prevent startup or health checks.

## Unchanged services and audit boundaries

Final observed identities (all unchanged by this task):

- Frontend `295bdefc27ca27d2a3ecc74705927473e10ab3d16bd7e84b3b71d4769b06c2dc`, image `sha256:8e2f368d7e2c815456059562d0adeaef54e984aad72d7617a7bbbf5f0d9e03f9`, healthy, restarts 0.
- Worker `5361191405c886ae9215532fbe3aa4241fda411efec00bfd86c670c87b6074dc`, image `sha256:7b6e55850cbc0579aa7a701633780ad9621b8f4cdd985736bf54f112e7e2aba6`, healthy, restarts 0.
- Beat `6ba688bd9423269efc0c1a6a1bc70ce1577d3704ad40d13e71a2440f1d5f58f7`, image `sha256:fdd7a302e335d09a19ac484dff7d3fd568715e1b155004e66067f58b9256ee03`, healthy, restarts 0.
- PostgreSQL `b354b8449e76bf33729127b416aa84d19b846d1d585b4871d3104883dc0be440`, image `sha256:33f923b05f64ca54ac4401c01126a6b92afe839a0aa0a52bc5aeb5cc958e5f20`, healthy, restarts 0; original DB volume preserved.
- Redis `be1376c7080966851786f1552980c442251e2190ed0e44a7b489ef0bd2272750`, image `sha256:e7723ff73d963f5cc6d9c4643ea3d989527a402a319239054e9472a7fb9219a2`, healthy, restarts 0.
- Cloudflared `4f7cea3fb0cb32d41a728cae018521df8594380a7c6cbf1ffb80a2664ad6b1ea`, image `sha256:51c9cefcb4569df44e1ad403ab1d3d8065aa8e84339bcfc6aee75502e1140339`, running, restarts 0.

Production operations by this task were read-only inspect/log/code copies, SELECT transactions, HTTP GETs and Redis PING. Temporary diagnostic containers were isolated; the never-started failed-image extraction container was removed. No production API/worker/frontend/beat/container/volume/configuration change, .env edit, migration, Git reconciliation, reminder or email send was performed. Existing unrelated work was preserved.

Evidence: `tmp/api-health-incident-20261004/snapshot.json`, `current-api-snapshot.json`, `final-snapshot.json`, `postgres-startup-errors.txt`, `current-startup-log.txt`, `source-differences.json`, `environment-comparison.json`, `database-verification.json`, `http-smoke.json` and extracted source directories. Original failing API log history and exact previous healthy image are unavailable; conclusions explicitly reflect those limits.
