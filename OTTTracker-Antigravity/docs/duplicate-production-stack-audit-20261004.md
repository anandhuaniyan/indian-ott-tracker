# Duplicate production Compose stack audit — 4 October 2026

AUDIT RESULT: NEEDS ATTENTION.

PRODUCTION MODIFIED: NO. No service lifecycle command, task invocation, revoke/purge, volume copy, upload, migration, schema/config change, frontend release, reminder POST, event retry, or Git reconciliation was performed. Local evidence/report files only were written. Celery inspect queries were read-only control requests; they did not execute application tasks.

## Ownership and provenance

CANONICAL COMPOSE PROJECT: `indian-ott-tracker`.

ADDITIONAL COMPOSE PROJECT: `project`.

INTENDED PRODUCTION STACK: A — indian-ott-tracker, confidence MEDIUM from explicit recovery scripts, historical services, canonical persistent data and original DB ownership. CURRENT RUNNING TOPOLOGY is C — hybrid: canonical frontend/tunnel/database/Redis plus project API and both background stacks. Historical intent does not independently identify which external release is currently authorized; no operator attribution is established.

The purported second checkout `C:\Users\YOUR_USER\indian-ott-tracker\project` is a Windows junction to `C:\Users\YOUR_USER\Development\indian-ott-tracker`, created 19 September 2026 at 08:37:09 UTC. Both paths therefore reach the same Git working tree, HEAD `aa13a7c57ac6a12cb4c4b8bb0d9ea2c782cbc6c1` (30 September release-hardening commit), with extensive uncommitted work preserved. Both Compose files have identical SHA256 `132D8480B7D293A1F54406DA5AC7D3D9E87D39E93ECB238051D5D2C0A6EB215B`. File creation metadata is 26 July and modification metadata 25 September; neither proves the date of a deployment invocation.

Compose labels identify execution through the junction directory under project `project`; default directory-based project naming explains the separate project-scoped volumes and worker/beat names. Compose declares one shared explicit network `indian_ott_network`, ordinary project-scoped volumes, fixed API/Postgres/Redis container names, and unnamed worker/beat services. This permits duplicate worker/beat services on the shared network and creates collisions for fixed container names. The exact invoking command/process/operator cannot be established from labels. Recovery `ops/recovery-20261004/start-production.ps1` explicitly uses `-p indian-ott-tracker` and the canonical directory; no script was executed in this audit.

External deployment drift: the API and project worker/beat were replaced again after the previous repair preflight. This audit's observed current API is container `d1e5f92e2f756f809620e0a2df6ca6f7870937192f6bdce543bf4de9b6a81a97`, image `sha256:4367f80621df8044128a17caa67fb5315574beffd4aa0e88ee54c049f9387446`. Current project worker is `3505202c56ccf6e6fb5a131192b7482ec355d92549a79ec7b2e050afe63e1e90`, image `sha256:b771d51cfad702428d457847f57eb747f6cad2365bad84c8349f2b32b0f9ae5c`; project beat is `17f963ea411ca550e37c5dd94f74cf3b9c2cd40ceefed8e4208ebf4291246383`, image `sha256:f9be52c5a2bc643101c84b19cdbe31a0b6c6c5da373d9f9fd1dedb17feb48220`. All started around 11:45:12 UTC, healthy, restart counts 0. Point-in-time results must be refreshed before any future mutation.

## Database, broker and queues

SAME DATABASE — API: YES; CANONICAL WORKER: YES; PROJECT WORKER: YES; CANONICAL BEAT: YES; PROJECT BEAT: YES.

All five runtime configuration/DNS/SELECT checks resolve host postgres:5432, database ott_tracker, to `172.21.0.3`; database `inet_server_addr()` confirms that same server. The running original PostgreSQL container retains `indian-ott-tracker_ott_postgres_data`. Credentials were excluded.

SAME REDIS/BROKER: YES for both workers and both beats (and API). Host redis:6379, Redis database 0, address `172.21.0.2`; result backend is the same Redis endpoint/database. Both workers report active queue `celery`, exchange `celery`, routing key `celery`; configuration has no custom task_routes. The shared queue distributes a message among competing workers; two workers alone do not imply both execute every message. Two beats can create separate messages for the same scheduled job.

BOTH WORKERS CONSUME SAME QUEUES: YES.

BOTH BEATS PUBLISH SAME TASKS: YES in configured task/queue capability; actual publication from both beats is now observed in the final log check.

DUPLICATE SCHEDULING RISK: YES. Both independently running beat processes have all 29 matching schedules, same broker/queue and local `/tmp/celerybeat-schedule` files. There is no shared leader-election mechanism in the inspected beat configuration. Restart-relative interval schedules can be staggered; matching definitions do not prove simultaneous execution.

## Activity and safe retirement observations

CANONICAL WORKER ACTIVE: YES. Example: `notifications.request_email_recovery`, 11:46:42.525995606 UTC, succeeded. Available sanitized log sample contained 42 task lifecycle entries.

PROJECT WORKER ACTIVE: YES. Example: `notifications.request_discord_recovery`, received 11:46:42.514151060 UTC and succeeded 11:46:42.682360123 UTC, task ID `fb15b9ac-66ad-4b7b-a279-2c165c57bca9`. This is evidence both workers processed tasks after the latest project startup, not evidence that the same message was executed twice.

CANONICAL BEAT ACTIVE: YES. Example: scheduled Discord recovery 11:01:42.507113953 UTC and email recovery 11:46:42.512972685 UTC; sampled log contained 28 due-task entries.

PROJECT BEAT ACTIVE: YES. The final log check recorded Discord recovery at 11:50:13.493164748 UTC and email recovery at 11:50:13.499401242 UTC. The initial sample was taken before its first five-minute interval elapsed; later evidence establishes actual publication. Removed predecessor beat activity remains unproven.

BOTH WORKERS ACTIVELY PROCESSING: YES. BOTH BEATS ACTIVELY SCHEDULING: YES. Both published the same recovery task names at independently timed intervals. Duplicate scheduling risk is observed, while duplicate notification sends/movie writes are not established.

Celery inspect received responses from `celery@5361191405c8` and `celery@3505202c56cc`. At the snapshot, both active, reserved and scheduled task lists were empty; registered task sets and active queues matched. This is a transient drain observation, not permission or a guarantee of later idleness. No message payloads/arguments were dumped. Read-only control messages may appear in broker diagnostics; no application task was sent.

SAFE TO STOP DUPLICATE BEAT: NEEDS REVIEW/authorization and coordinated deployment freeze; project beat is the proposed duplicate if canonical ownership is confirmed.

SAFE TO DRAIN/STOP DUPLICATE WORKER: NEEDS REVIEW/authorization. Repeat inspection immediately before a controlled warm shutdown; do not terminate/revoke active tasks or purge queue contents. Newly arriving tasks can invalidate the empty snapshot.

## Singleton/idempotency findings

No general singleton protects all schedules. Exact live worker task and research/contact service sources were captured. Schedule-by-schedule classifications below distinguish wrapper-level evidence from unknown service-level concurrency guarantees.

- Catalogue reconciliation: PARTIALLY PROTECTED by shared Redis SET NX token lock, with expiry and token-checked release. Prevents overlapping holders, not sequential duplicate runs or all expiry failure modes.
- IMDb-ID and trailer backfills: PARTIALLY PROTECTED by shared `backfill-lock:<operation>` SET NX, 3600-second expiry, token-checked release. Other registered backfills use this wrapper too. Sequential duplicate runs remain possible.
- Discovery and OTT research: PARTIALLY PROTECTED by database ResearchRun active_key uniqueness and IntegrityError recovery. Locks are released on completion; separately queued runs can execute sequentially. No guarantee against every downstream duplicate side effect is inferred.
- Notification recovery/donation delivery: PARTIALLY PROTECTED. Unique dedupe records and SENT checks avoid ordinary repeats; inspected contact/Discord send paths read status then send before marking SENT and do not show a row/advisory lock around the complete send. Record uniqueness alone is not an atomic external-send claim. Concurrent duplicate enqueue/delivery risk cannot be ruled out. Event 84 was not invoked.
- Metadata enrichment: UNPROTECTED at inspected task-wrapper level. It reads shared cursor/state and movie batch without a task-wide singleton/row lock before enrichment. Concurrent runs could select overlapping records. This is a potential write/API-call race, not proof it occurred.
- Remaining schedules: UNKNOWN unless noted individually; no task-wide lock was apparent in their wrappers, but full downstream service idempotency was not established. Ordinary unique rows, status flags and notification fingerprints are not sufficient to certify whole-job exactly-once execution.

## Movie-write correlation

MOVIE UPDATE CORRELATION: INSUFFICIENT EVIDENCE.

Existing WAL evidence establishes transaction 2066921 committed six movie updates at 05:22:10.509215 UTC / 13:22:10.509215 SGT. All currently inspected worker/beat containers started hours later, so their current logs cannot directly explain that transaction. Preserved original-window logs show an earlier replacement worker ready at 05:21:24 with no movie task recorded before commit; earlier beat only scheduled Discord/email recovery at 05:20:59. No task/client attribution was recovered. Existing independent October workflow source is associated with the six titles but does not prove execution, columns changed, or actor. Current duplicate-stack capability and later storage growth cannot retroactively establish causation for those six writes. See `docs/movie-fingerprint-audit-20261004.md`; no WAL/database mutation was performed here.

## Traffic and storage ownership

PRODUCTION TRAFFIC API: project API. Tunnel configuration routes otttracker.in/www/origin to `http://frontend:80`. The live canonical frontend Nginx dynamically resolves `http://api:8000` for API/media/SSR. Its DNS lookup returns `172.21.0.8`, matching the current project API's shared-network address and api alias. Frontend resolves to canonical frontend at `172.21.0.5`. Only one running API was found; an old schema-check API container is exited, not serving traffic. Project frontend is exited; extra project Postgres/Redis containers are merely created/not started. No routing was changed.

Storage mapping (service → media / private):

- Project API → project_ott_media_data / project_ott_private_uploads.
- Project worker → project_ott_media_data / project_ott_private_uploads.
- Canonical worker → indian-ott-tracker_ott_media_data / indian-ott-tracker_ott_private_uploads.
- Both beats, canonical frontend, Redis, PostgreSQL, and cloudflared → no media/private mount. Other mounts/networks are recorded in container evidence.

CURRENT PROJECT MEDIA FILES: 23; 8,124,620 bytes. CURRENT PROJECT PRIVATE FILES: 0; 0 bytes.

Current canonical media: 146,604 files; 70,812,482,416 bytes. Canonical private: 3 files; 42,885 bytes.

PROJECT STORAGE CHANGED SINCE AUDIT: YES, net +1 media file / +19,900 bytes against 22 / 8,104,720 baseline; private counts unchanged. Canonical media also grew by 26 files / 5,503,209 bytes. Enumeration is point-in-time and excludes symlinks. Files were neither moved nor copied. New writes into both roots are evident, but metadata alone cannot identify the writer. No attribution to duplicate workers is asserted. Private contents/filenames were not displayed.

## Startup, revision, and donation safeguards

CURRENT ALEMBIC REVISION: e95e039d8930 in all five SELECT-only checks.

API DEFAULT STARTUP RUNS MIGRATIONS: YES. No entrypoint; command is sh -c with `alembic upgrade head && uvicorn ...`.

NO-MIGRATION API START COMMAND, prepared only: exec-form Compose command `["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000", "--proxy-headers", "--forwarded-allow-ips=*"]`, against the freshly validated same image. It omits Alembic and shell chaining. This command was not run and no override file deployed. Before future use, pin/revalidate exact image, revision/head compatibility, Compose effective command and all mounts; do not build unrelated dirty sources or let the default image command run.

EVENT 84: SENT / attempts 7; sent_at 2026-10-04 05:23:17.730715+00.

NEW DONATION REMINDER: NO in the read-only snapshot. The donation-reminder notification-type query returned only event 84 across all checked services. No email/reminder was initiated by this audit; unrelated external activity is not broadly asserted absent.

## Proposed consolidation — not executed

1. Coordinate/freeze the external deployment mechanism and confirm canonical project ownership; identify intended release artifacts without attributing an operator from labels alone.
2. Preserve all volume sets, exact live service identities/images/configuration and rollback references. Refresh DB/broker targets and source drift before changes.
3. Under separate authorization, retire the project beat first to stop future duplicate scheduling while retaining canonical beat. Recheck both actual schedules and task compatibility before selecting a survivor.
4. Under separate authorization, inspect project worker active/reserved/scheduled work, allow safe warm drain/shutdown, and retain canonical worker. Do not revoke/purge/kill tasks. Account for stale/queued tasks and tasks received while draining. No shutdown command was executed here.
5. Freshly inventory/hash/classify all current project media files (now at least 23), verify database references/content conflicts, and reconfirm project private storage empty. Preserve new files with a separately authorized non-overwriting merge and hash verification. Stop for any private file or same-path different-content conflict.
6. Correct durable canonical release configuration with explicit project/volume ownership. Recreate only API using the validated existing API image, canonical mounts, and explicit no-migration startup command; targeted --no-deps only after effective Compose review. Retain project volumes for rollback; do not touch frontend/database/Redis/tunnel.
7. Verify API health/restart count, unchanged revision/reminder state, media HTTP recovery, private reference existence and canonical-worker shared root. Retain both storage sets and rollback information.
8. Separately review/authorize forward schema correction for the archive/index/integrity concerns already documented. Do not use blind downgrade.
9. Reassess production safety, then separately resume the focused frontend release only after preceding issues are resolved.

SAFE TO REPAIR STORAGE: NO under the stale prior plan; requires controlled topology/consolidation and fresh preservation gates.

SAFE TO RESUME FRONTEND RELEASE: NO.

Evidence directory: `tmp/duplicate-stack-audit-20261004/`. Inventory below records every relevant container, including non-running collision artifacts. Runtime JSON excludes URL credentials; task-inspection output excludes arguments; activity evidence contains task names/IDs/outcomes only. No changes to existing feature code or unrelated dirty work were made.
## Complete container inventory

### /indian-ott-tracker-worker-1

ID: 5361191405c886ae9215532fbe3aa4241fda411efec00bfd86c670c87b6074dc. Image: sha256:7b6e55850cbc0579aa7a701633780ad9621b8f4cdd985736bf54f112e7e2aba6. Project/service: indian-ott-tracker/worker. State: running; health: healthy; restarts: 0. Created: 2026-10-04T10:56:30.435946348Z; started: 2026-10-04T10:56:41.444762552Z.

Compose directory: C:\Users\YOUR_USER\Development\indian-ott-tracker. Configuration: C:\Users\YOUR_USER\Development\indian-ott-tracker\docker-compose.yml.

Networks: indian_ott_network.

### /indian-ott-tracker-beat-1

ID: 6ba688bd9423269efc0c1a6a1bc70ce1577d3704ad40d13e71a2440f1d5f58f7. Image: sha256:fdd7a302e335d09a19ac484dff7d3fd568715e1b155004e66067f58b9256ee03. Project/service: indian-ott-tracker/beat. State: running; health: healthy; restarts: 0. Created: 2026-10-04T10:56:30.409714032Z; started: 2026-10-04T10:56:41.443229036Z.

Compose directory: C:\Users\YOUR_USER\Development\indian-ott-tracker. Configuration: C:\Users\YOUR_USER\Development\indian-ott-tracker\docker-compose.yml.

Networks: indian_ott_network.

### /indian_ott_postgres

ID: b354b8449e76bf33729127b416aa84d19b846d1d585b4871d3104883dc0be440. Image: sha256:33f923b05f64ca54ac4401c01126a6b92afe839a0aa0a52bc5aeb5cc958e5f20. Project/service: indian-ott-tracker/postgres. State: running; health: healthy; restarts: 0. Created: 2026-10-04T10:53:12.330449855Z; started: 2026-10-04T10:53:23.296260947Z.

Compose directory: C:\Users\YOUR_USER\Development\indian-ott-tracker. Configuration: C:\Users\YOUR_USER\Development\indian-ott-tracker\docker-compose.yml.

Networks: indian_ott_network.

### /indian_ott_redis

ID: be1376c7080966851786f1552980c442251e2190ed0e44a7b489ef0bd2272750. Image: sha256:e7723ff73d963f5cc6d9c4643ea3d989527a402a319239054e9472a7fb9219a2. Project/service: indian-ott-tracker/redis. State: running; health: healthy; restarts: 0. Created: 2026-10-04T10:53:12.326868784Z; started: 2026-10-04T10:53:23.294855685Z.

Compose directory: C:\Users\YOUR_USER\Development\indian-ott-tracker. Configuration: C:\Users\YOUR_USER\Development\indian-ott-tracker\docker-compose.yml.

Networks: indian_ott_network.

### /indian-ott-tracker-frontend-1

ID: 295bdefc27ca27d2a3ecc74705927473e10ab3d16bd7e84b3b71d4769b06c2dc. Image: sha256:8e2f368d7e2c815456059562d0adeaef54e984aad72d7617a7bbbf5f0d9e03f9. Project/service: indian-ott-tracker/frontend. State: running; health: healthy; restarts: 0. Created: 2026-10-03T18:16:36.005287203Z; started: 2026-10-03T18:16:36.475311879Z.

Compose directory: C:\Users\YOUR_USER\Development\indian-ott-tracker. Configuration: C:\Users\YOUR_USER\Development\indian-ott-tracker\docker-compose.yml.

Networks: indian_ott_network.

### /indian_ott_cloudflared

ID: 4f7cea3fb0cb32d41a728cae018521df8594380a7c6cbf1ffb80a2664ad6b1ea. Image: sha256:51c9cefcb4569df44e1ad403ab1d3d8065aa8e84339bcfc6aee75502e1140339. Project/service: indian-ott-tracker/cloudflared. State: running; health: ; restarts: 0. Created: 2026-10-03T16:15:58.082387931Z; started: 2026-10-03T16:15:59.72194321Z.

Compose directory: C:\Users\YOUR_USER\Development\indian-ott-tracker. Configuration: C:\Users\YOUR_USER\Development\indian-ott-tracker\docker-compose.yml,C:\Users\YOUR_USER\Development\indian-ott-tracker\ops\recovery-20261004\images.override.yml.

Networks: indian_ott_network.

### /otttracker-recovery-api-schema-check-20261004

ID: 364568818e2b74b8bb6b8c69b11c0241dcd340860af48e4b103e8d57b8fe187b. Image: sha256:011a3fa182e58f246fcf186f826478136afe513a593c89dcf59f0f535c05d5e0. Project/service: indian-ott-tracker/api. State: exited; health: ; restarts: 0. Created: 2026-10-03T16:12:29.208966684Z; started: 2026-10-03T16:12:29.254777781Z.

Compose directory: . Configuration: .

Networks: none.

### /indian_ott_pgadmin

ID: 0d9fa6647980332a732e39aa35ae1e710bd7cec0073492206c45e78083de3264. Image: sha256:40fa840c5bb7c8463957f1255b01283732c2d8c9396a956d180f8e6c296753b3. Project/service: indian-ott-tracker/pgadmin. State: exited; health: ; restarts: 0. Created: 2026-09-05T19:37:47.797427224Z; started: 2026-09-10T03:59:59.878203848Z.

Compose directory: C:\Users\YOUR_USER\Development\indian-ott-tracker. Configuration: C:\Users\YOUR_USER\Development\indian-ott-tracker\docker-compose.yml.

Networks: indian_ott_network.

### /project-worker-1

ID: 3505202c56ccf6e6fb5a131192b7482ec355d92549a79ec7b2e050afe63e1e90. Image: sha256:b771d51cfad702428d457847f57eb747f6cad2365bad84c8349f2b32b0f9ae5c. Project/service: project/worker. State: running; health: healthy; restarts: 0. Created: 2026-10-04T11:45:02.061659264Z; started: 2026-10-04T11:45:12.468096406Z.

Compose directory: C:\Users\YOUR_USER\indian-ott-tracker\project. Configuration: C:\Users\YOUR_USER\indian-ott-tracker\project\docker-compose.yml.

Networks: indian_ott_network.

### /indian_ott_api

ID: d1e5f92e2f756f809620e0a2df6ca6f7870937192f6bdce543bf4de9b6a81a97. Image: sha256:4367f80621df8044128a17caa67fb5315574beffd4aa0e88ee54c049f9387446. Project/service: project/api. State: running; health: healthy; restarts: 0. Created: 2026-10-04T11:45:02.061173307Z; started: 2026-10-04T11:45:12.47155979Z.

Compose directory: C:\Users\YOUR_USER\indian-ott-tracker\project. Configuration: C:\Users\YOUR_USER\indian-ott-tracker\project\docker-compose.yml.

Networks: indian_ott_network.

### /project-beat-1

ID: 17f963ea411ca550e37c5dd94f74cf3b9c2cd40ceefed8e4208ebf4291246383. Image: sha256:f9be52c5a2bc643101c84b19cdbe31a0b6c6c5da373d9f9fd1dedb17feb48220. Project/service: project/beat. State: running; health: healthy; restarts: 0. Created: 2026-10-04T11:45:02.025340023Z; started: 2026-10-04T11:45:12.466494676Z.

Compose directory: C:\Users\YOUR_USER\indian-ott-tracker\project. Configuration: C:\Users\YOUR_USER\indian-ott-tracker\project\docker-compose.yml.

Networks: indian_ott_network.

### /da3e2e5fb2b4_indian_ott_postgres

ID: cfa88d7d1a11bdc376956cc090de1e26436acf5abd81451ff9e1b02491f16301. Image: sha256:33f923b05f64ca54ac4401c01126a6b92afe839a0aa0a52bc5aeb5cc958e5f20. Project/service: project/postgres. State: created; health: ; restarts: 0. Created: 2026-10-04T11:27:08.533048449Z; started: 01/01/0001 00:00:00.

Compose directory: C:\Users\YOUR_USER\indian-ott-tracker\project. Configuration: C:\Users\YOUR_USER\indian-ott-tracker\project\docker-compose.yml.

Networks: indian_ott_network.

### /fec4be6491a5_indian_ott_redis

ID: 7b5a0bb5e7703b2aee8eac8932be8b1f286178b64dd303d71671a3e141bdf014. Image: sha256:e7723ff73d963f5cc6d9c4643ea3d989527a402a319239054e9472a7fb9219a2. Project/service: project/redis. State: created; health: ; restarts: 0. Created: 2026-10-04T11:27:08.523802133Z; started: 01/01/0001 00:00:00.

Compose directory: C:\Users\YOUR_USER\indian-ott-tracker\project. Configuration: C:\Users\YOUR_USER\indian-ott-tracker\project\docker-compose.yml.

Networks: indian_ott_network.

### /project-frontend-1

ID: 104ed660c18e026ea16b5e94d527bb343724b5dfe8013b2d8f66bb78e053e1c3. Image: sha256:0d128a6682778c23d77d3fd22963ae6295e3ae1e27b2366e4eac77d78f6a04dd. Project/service: project/frontend. State: exited; health: unhealthy; restarts: 0. Created: 2026-10-03T15:34:00.325493585Z; started: 2026-10-03T16:01:51.860208247Z.

Compose directory: C:\Users\YOUR_USER\indian-ott-tracker\project. Configuration: C:\Users\YOUR_USER\indian-ott-tracker\project\docker-compose.yml.

Networks: .
## Every configured beat schedule

- **movie-discovery-morning-evening**: task movies.discovery; schedule <crontab: 0 8,20 * * * (m/h/dM/MY/d)>; queue/exchange/routing key celery; enabled in both live configurations; DUPLICATED. Args empty; kwargs {}. Protection: PARTIALLY PROTECTED; see singleton findings. Source: each live image /app/app/workers/celery_app.py; timezone Asia/Singapore.

- **movie-discovery-weekly-reconciliation**: task movies.discovery_weekly; schedule <crontab: 30 3 * * sun (m/h/dM/MY/d)>; queue/exchange/routing key celery; enabled in both live configurations; DUPLICATED. Args empty; kwargs {}. Protection: PARTIALLY PROTECTED; see singleton findings. Source: each live image /app/app/workers/celery_app.py; timezone Asia/Singapore.

- **tmdb-catalogue-weekly-reconciliation**: task tmdb.catalogue_reconciliation; schedule 21600; queue/exchange/routing key celery; enabled in both live configurations; DUPLICATED. Args empty; kwargs {}. Protection: PARTIALLY PROTECTED; see singleton findings. Source: each live image /app/app/workers/celery_app.py; timezone Asia/Singapore.

- **metadata-enrichment**: task tmdb.metadata_enrichment; schedule 900; queue/exchange/routing key celery; enabled in both live configurations; DUPLICATED. Args empty; kwargs {}. Protection: UNPROTECTED at inspected wrapper level. Source: each live image /app/app/workers/celery_app.py; timezone Asia/Singapore.

- **trailer-backfill**: task tmdb.trailer_backfill; schedule <crontab: 15 16 * * * (m/h/dM/MY/d)>; queue/exchange/routing key celery; enabled in both live configurations; DUPLICATED. Args empty; kwargs {"batch_size":90,"continuous":true}. Protection: PARTIALLY PROTECTED; see singleton findings. Source: each live image /app/app/workers/celery_app.py; timezone Asia/Singapore.

- **imdb-id-recovery**: task ratings.imdb_id_backfill; schedule 18000; queue/exchange/routing key celery; enabled in both live configurations; DUPLICATED. Args empty; kwargs {}. Protection: PARTIALLY PROTECTED; see singleton findings. Source: each live image /app/app/workers/celery_app.py; timezone Asia/Singapore.

- **data-health**: task operations.data_health; schedule 900; queue/exchange/routing key celery; enabled in both live configurations; DUPLICATED. Args empty; kwargs {}. Protection: UNKNOWN (wrapper has no established task-wide singleton; downstream guarantees unproven). Source: each live image /app/app/workers/celery_app.py; timezone Asia/Singapore.

- **content-safety**: task content_safety.scan; schedule <crontab: 15 4 * * * (m/h/dM/MY/d)>; queue/exchange/routing key celery; enabled in both live configurations; DUPLICATED. Args empty; kwargs {"batch_size":500,"continuous":true}. Protection: UNKNOWN (wrapper has no established task-wide singleton; downstream guarantees unproven). Source: each live image /app/app/workers/celery_app.py; timezone Asia/Singapore.

- **image-health**: task operations.image_health; schedule 21600; queue/exchange/routing key celery; enabled in both live configurations; DUPLICATED. Args empty; kwargs {}. Protection: UNKNOWN (wrapper has no established task-wide singleton; downstream guarantees unproven). Source: each live image /app/app/workers/celery_app.py; timezone Asia/Singapore.

- **image-recovery**: task operations.image_recovery; schedule 3600; queue/exchange/routing key celery; enabled in both live configurations; DUPLICATED. Args empty; kwargs {}. Protection: UNKNOWN (wrapper has no established task-wide singleton; downstream guarantees unproven). Source: each live image /app/app/workers/celery_app.py; timezone Asia/Singapore.

- **release-status**: task operations.release_status; schedule 86400; queue/exchange/routing key celery; enabled in both live configurations; DUPLICATED. Args empty; kwargs {}. Protection: UNKNOWN (wrapper has no established task-wide singleton; downstream guarantees unproven). Source: each live image /app/app/workers/celery_app.py; timezone Asia/Singapore.

- **ott-queue**: task operations.ott_queue; schedule 21600; queue/exchange/routing key celery; enabled in both live configurations; DUPLICATED. Args empty; kwargs {}. Protection: UNKNOWN (wrapper has no established task-wide singleton; downstream guarantees unproven). Source: each live image /app/app/workers/celery_app.py; timezone Asia/Singapore.

- **ott-research**: task operations.ott_research; schedule 1800; queue/exchange/routing key celery; enabled in both live configurations; DUPLICATED. Args empty; kwargs {}. Protection: PARTIALLY PROTECTED; see singleton findings. Source: each live image /app/app/workers/celery_app.py; timezone Asia/Singapore.

- **ott-research-daily**: task operations.ott_research_scheduled; schedule <crontab: 0 3 * * * (m/h/dM/MY/d)>; queue/exchange/routing key celery; enabled in both live configurations; DUPLICATED. Args empty; kwargs {"limit":10,"run_key":"scheduled:ott_research_daily"}. Protection: PARTIALLY PROTECTED; see singleton findings. Source: each live image /app/app/workers/celery_app.py; timezone Asia/Singapore.

- **ott-research-weekly**: task operations.ott_research_scheduled; schedule <crontab: 0 4 * * sun (m/h/dM/MY/d)>; queue/exchange/routing key celery; enabled in both live configurations; DUPLICATED. Args empty; kwargs {"limit":25,"run_key":"scheduled:ott_research_weekly"}. Protection: PARTIALLY PROTECTED; see singleton findings. Source: each live image /app/app/workers/celery_app.py; timezone Asia/Singapore.

- **ott-verification**: task operations.ott_verification; schedule 86400; queue/exchange/routing key celery; enabled in both live configurations; DUPLICATED. Args empty; kwargs {}. Protection: UNKNOWN (wrapper has no established task-wide singleton; downstream guarantees unproven). Source: each live image /app/app/workers/celery_app.py; timezone Asia/Singapore.

- **ott-intelligence-daily**: task operations.ott_intelligence_daily; schedule 86400; queue/exchange/routing key celery; enabled in both live configurations; DUPLICATED. Args empty; kwargs {}. Protection: UNKNOWN (wrapper has no established task-wide singleton; downstream guarantees unproven). Source: each live image /app/app/workers/celery_app.py; timezone Asia/Singapore.

- **ott-catalogue-audit**: task operations.ott_catalogue_audit; schedule 3600; queue/exchange/routing key celery; enabled in both live configurations; DUPLICATED. Args empty; kwargs {"batch_size":100}. Protection: UNKNOWN (wrapper has no established task-wide singleton; downstream guarantees unproven). Source: each live image /app/app/workers/celery_app.py; timezone Asia/Singapore.

- **ott-intelligence-weekly**: task operations.ott_intelligence_weekly; schedule 604800; queue/exchange/routing key celery; enabled in both live configurations; DUPLICATED. Args empty; kwargs {}. Protection: UNKNOWN (wrapper has no established task-wide singleton; downstream guarantees unproven). Source: each live image /app/app/workers/celery_app.py; timezone Asia/Singapore.

- **ott-web-research**: task operations.ott_web_research; schedule 86400; queue/exchange/routing key celery; enabled in both live configurations; DUPLICATED. Args empty; kwargs {}. Protection: UNKNOWN (wrapper has no established task-wide singleton; downstream guarantees unproven). Source: each live image /app/app/workers/celery_app.py; timezone Asia/Singapore.

- **ott-gold-set-evaluation**: task operations.ott_gold_set_evaluate; schedule 604800; queue/exchange/routing key celery; enabled in both live configurations; DUPLICATED. Args empty; kwargs {}. Protection: UNKNOWN (wrapper has no established task-wide singleton; downstream guarantees unproven). Source: each live image /app/app/workers/celery_app.py; timezone Asia/Singapore.

- **ottplay-source-sync**: task sources.ottplay_sync; schedule 86400; queue/exchange/routing key celery; enabled in both live configurations; DUPLICATED. Args empty; kwargs {}. Protection: UNKNOWN (wrapper has no established task-wide singleton; downstream guarantees unproven). Source: each live image /app/app/workers/celery_app.py; timezone Asia/Singapore.

- **justwatch-source-refresh**: task sources.justwatch_refresh; schedule 86400; queue/exchange/routing key celery; enabled in both live configurations; DUPLICATED. Args empty; kwargs {}. Protection: UNKNOWN (wrapper has no established task-wide singleton; downstream guarantees unproven). Source: each live image /app/app/workers/celery_app.py; timezone Asia/Singapore.

- **movie-request-maintenance**: task operations.movie_requests; schedule 1800; queue/exchange/routing key celery; enabled in both live configurations; DUPLICATED. Args empty; kwargs {}. Protection: UNKNOWN (wrapper has no established task-wide singleton; downstream guarantees unproven). Source: each live image /app/app/workers/celery_app.py; timezone Asia/Singapore.

- **request-discord-recovery**: task notifications.request_discord_recovery; schedule 300; queue/exchange/routing key celery; enabled in both live configurations; DUPLICATED. Args empty; kwargs {}. Protection: PARTIALLY PROTECTED; see singleton findings. Source: each live image /app/app/workers/celery_app.py; timezone Asia/Singapore.

- **request-email-recovery**: task notifications.request_email_recovery; schedule 300; queue/exchange/routing key celery; enabled in both live configurations; DUPLICATED. Args empty; kwargs {}. Protection: PARTIALLY PROTECTED; see singleton findings. Source: each live image /app/app/workers/celery_app.py; timezone Asia/Singapore.

- **notifications**: task operations.notifications; schedule 86400; queue/exchange/routing key celery; enabled in both live configurations; DUPLICATED. Args empty; kwargs {}. Protection: UNKNOWN (wrapper has no established task-wide singleton; downstream guarantees unproven). Source: each live image /app/app/workers/celery_app.py; timezone Asia/Singapore.

- **cleanup**: task operations.cleanup; schedule 604800; queue/exchange/routing key celery; enabled in both live configurations; DUPLICATED. Args empty; kwargs {}. Protection: UNKNOWN (wrapper has no established task-wide singleton; downstream guarantees unproven). Source: each live image /app/app/workers/celery_app.py; timezone Asia/Singapore.

- **imdb-rating-refresh**: task ratings.imdb_refresh; schedule 21600; queue/exchange/routing key celery; enabled in both live configurations; DUPLICATED. Args empty; kwargs {}. Protection: UNKNOWN (wrapper has no established task-wide singleton; downstream guarantees unproven). Source: each live image /app/app/workers/celery_app.py; timezone Asia/Singapore.
## Registered task comparison

Canonical-only: none. Project-only: none. Common tasks (runtime registration and both live inspect responses):

- content_safety.digest_notification
- content_safety.notification
- content_safety.scan
- movies.discovery
- movies.discovery_manual
- movies.discovery_weekly
- notifications.contact_request_email
- notifications.movie_request_email
- notifications.request_discord
- notifications.request_discord_recovery
- notifications.request_email_recovery
- operations.ai_ott_research_movie
- operations.cleanup
- operations.data_health
- operations.image_backfill
- operations.image_health
- operations.image_recovery
- operations.movie_requests
- operations.notifications
- operations.ott_backfill
- operations.ott_catalogue_audit
- operations.ott_gold_set_evaluate
- operations.ott_intelligence_daily
- operations.ott_intelligence_movie
- operations.ott_intelligence_weekly
- operations.ott_queue
- operations.ott_research
- operations.ott_research_scheduled
- operations.ott_verification
- operations.ott_web_research
- operations.release_status
- operations.repair_orchestrator
- ratings.imdb_backfill
- ratings.imdb_id_backfill
- ratings.imdb_refresh
- repair.movie
- research.eligible_queue
- research.movie
- research.movie_request
- sources.justwatch_refresh
- sources.ottplay_sync
- tmdb.catalogue_reconciliation
- tmdb.metadata_backfill
- tmdb.metadata_enrichment
- tmdb.person_backfill
- tmdb.trailer_backfill

No registered Pinterest/Instagram task names were found in either live set; those integrations may use API/manual/other workflows. Donation reminders use notifications.contact_request_email rather than a dedicated reminder task. Task registration is availability, not evidence of execution.

