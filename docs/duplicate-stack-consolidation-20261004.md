# Duplicate background stack consolidation — 4 October 2026

CONSOLIDATION RESULT: PASS for authorized duplicate retirement and ten-minute stability criterion. Overall production still NEEDS ATTENTION for storage/schema and durable external-deployment control.

PRODUCTION TOPOLOGY CHANGED BEFORE PREFLIGHT: NO compared with the completed duplicate-stack audit's final identities. Exactly one canonical and one project worker/beat were running. Canonical survivors healthy, restart counts 0. All five runtime checks confirmed the same production PostgreSQL (ott_tracker, 172.21.0.3:5432) and Redis broker/result backend (172.21.0.2:6379, Redis DB 0), queue celery. Credentials excluded.

## Exact affected services

CANONICAL WORKER: `5361191405c886ae9215532fbe3aa4241fda411efec00bfd86c670c87b6074dc`, image `sha256:7b6e55850cbc0579aa7a701633780ad9621b8f4cdd985736bf54f112e7e2aba6`, project indian-ott-tracker. Retained running unchanged.

CANONICAL BEAT: `6ba688bd9423269efc0c1a6a1bc70ce1577d3704ad40d13e71a2440f1d5f58f7`, image `sha256:fdd7a302e335d09a19ac484dff7d3fd568715e1b155004e66067f58b9256ee03`, project indian-ott-tracker. Retained running unchanged; 29 configured schedules verified from live configuration before retirement.

PROJECT BEAT PRE_CONTAINER: `17f963ea411ca550e37c5dd94f74cf3b9c2cd40ceefed8e4208ebf4291246383`, PRE_IMAGE `sha256:f9be52c5a2bc643101c84b19cdbe31a0b6c6c5da373d9f9fd1dedb17feb48220`.

PROJECT WORKER PRE_CONTAINER: `3505202c56ccf6e6fb5a131192b7482ec355d92549a79ec7b2e050afe63e1e90`, PRE_IMAGE `sha256:b771d51cfad702428d457847f57eb747f6cad2365bad84c8349f2b32b0f9ae5c`.

Both duplicate containers and their images remain retained. No container/image deletion or restart-policy modification was performed.

## Graceful retirement evidence

PROJECT BEAT ACTIVE TASKS BEFORE STOP: not applicable; beat schedules tasks rather than executing application tasks. Both worker active/reserved/scheduled lists were empty at pre-change inspect.

PROJECT BEAT STOP: PASS. Explicit SIGTERM to verified full container ID, Docker timeout -1 (no SIGKILL escalation). Requested 2026-10-04 14:04:11.0180851 UTC; exited 14:04:11.35416883 UTC, exit code 0, OOM false. Canonical beat remained running/healthy with unchanged restart count 0.

Project worker was inspected again after beat retirement. ACTIVE TASKS BEFORE STOP: 0; RESERVED: 0; SCHEDULED: 0. Both worker responses present. An idle inspection cannot eliminate a new-arrival race; SIGTERM warm-shutdown semantics and unlimited Docker stop timeout ensure any race does not trigger forced killing.

PROJECT WORKER GRACEFUL STOP: PASS. Explicit SIGTERM to verified full container ID, timeout -1. Requested 2026-10-04 14:04:54.9319764 UTC; exited 14:04:57.762382202 UTC, exit code 0, OOM false.

TASKS REVOKED: 0. QUEUE PURGED: NO. ACTIVE TASKS KILLED: 0. No SIGKILL, task terminate, broker purge, or synthetic test task was issued.

Post-stop Celery inspection shows only canonical worker responding, consuming queue celery / exchange celery / routing key celery. Broker control connectivity succeeded. Normal processing and beat logs will be verified during the observation period.

## Non-target protections

API CHANGED: NO. FRONTEND CHANGED: NO. POSTGRES SERVICE CHANGED: NO. REDIS CHANGED: NO. CLOUDFLARED CHANGED: NO. Canonical worker/beat changed: NO. No API restart/recreation/default startup execution occurred.

MEDIA COPIED/MODIFIED: NO by this task; normal background writes may occur independently. Both volume sets retained unchanged by this task. No storage repair, mount/config modification or file merge occurred.

SCHEMA MIGRATION: NO. No database/schema mutation initiated by this task. Normal background application writes are not claimed absent globally.

ALEMBIC BEFORE: e95e039d8930. ALEMBIC AFTER: e95e039d8930, confirmed again after observation completion. Before event 84: SENT, attempts 7; only one donation-reminder delivery event. No reminder/email/event retry was initiated.

## Prevention and rollback

EXTERNAL DEPLOYMENT SOURCE IDENTIFIED: directory/Compose provenance YES; invoking process/automation/operator UNKNOWN. The project path is a junction to the canonical Development repository, and implicit project naming created the duplicate stack. No unidentified automation was modified or junction deleted.

Prepared safe prevention guidance: `ops/duplicate-stack-consolidation-20261004/README.md`. Every future authorized production Compose command must explicitly set canonical --project-directory and `-p indian-ott-tracker`, plus its separately reviewed overrides. Existing recovery script already sets the project name but starts all services; it was not executed and is not suitable for pending API-only no-migration storage repair without review.

DUPLICATE RECREATION PREVENTED: NEEDS ATTENTION for durable external-source prevention. Manual graceful stop suppresses ordinary restart-policy behavior while stopped, but does not block a future external Compose up/start/replacement or all daemon-restart scenarios. Ten-minute observation can establish stability only over that interval.

Rollback concept, not executed: retained exact duplicates can be narrowly restarted only if canonical survivors demonstrably cannot provide required service. Their shared task registrations match. Lower throughput alone is not a rollback reason. A separately justified narrow `docker start <retained worker ID>` and/or `docker start <retained beat ID>` would restore that container; restarting beat restores duplicate scheduling risk, so never perform it speculatively. No rollback was needed at this stage.

Evidence: `tmp/duplicate-stack-consolidation-20261004/` contains sanitized full preflight identities/labels/networks/mounts, all five before runtime target checks, both Celery activity inspections, exact stop timestamps/statuses, survivor queue inspection, and observation snapshots. Sensitive task arguments were excluded. No Git reconciliation or unrelated feature changes were made.


## Final observation and acceptance

OBSERVATION WINDOW: 2026-10-04 14:04:58.1554923 UTC through 14:15:29.1257825 UTC (22:04:58–22:15:29 SGT); 630.97 seconds, 10 minutes 30.97 seconds. Repeated timestamped identity/health snapshots were taken throughout. No observed recreation; this is bounded observation, not a permanent guarantee.

RUNNING WORKER COUNT AFTER: 1, canonical indian-ott-tracker worker.

RUNNING BEAT COUNT AFTER: 1, canonical indian-ott-tracker beat.

CANONICAL WORKER HEALTH: running/healthy, restart count 0 unchanged. Canonical worker-only inspect response confirms queue celery and broker connectivity. Normal recovery tasks completed successfully after duplicate retirement.

CANONICAL BEAT HEALTH: running/healthy, restart count 0 unchanged. Normal due-task entries continued at 14:06:42 and 14:11:42 UTC. Later batch included operations.data_health, tmdb.metadata_enrichment, and both recovery tasks. No task was manually triggered for verification.

DUPLICATE SCHEDULING REMOVED: YES, only canonical beat remains running. This does not claim globally exactly-once task execution or eliminate already queued messages/normal retries.

PROJECT SERVICES REAPPEARED: NO during the observed window. Both exact duplicate IDs remain exited with exit code 0 and retained images. Celery log records `worker: Warm shutdown (MainProcess)`; no forced shutdown.

API/frontend/Postgres/Redis remain running/healthy with unchanged IDs, images, start times and restart counts 0. Cloudflared remains running with its unchanged ID/image/start time and restart count 0; it has no Docker healthcheck. Canonical worker/beat likewise retain identical IDs/images/start times. Machine comparison found no non-target identity/start/restart drift.

ALEMBIC AFTER: e95e039d8930, from final SELECT-only API snapshot. EVENT 84: SENT / attempts 7; sent_at remains 2026-10-04 05:23:17.730715+00. NEW REMINDER: NO in final notification-type query; only event 84 exists. No reminder/email was sent or retried by this task. Normal background writes may continue.

DUPLICATE RECREATION PREVENTED: NEEDS ATTENTION beyond this observation window. No reappearance occurred, but exact external automation/invocation remains unidentified. Prepared explicit-project guidance improves future command safety without claiming unknown automation was disabled.

SAFE TO BEGIN REVISED STORAGE REPAIR: YES to preparation/fresh preflight under the intended next authorization, since one canonical background stack remains stable. This is not execution of storage repair and does not waive image/topology/source drift, private-volume-empty, all-file preservation, same-path conflict, and no-migration startup gates. External deployment coordination remains necessary before any API recreation.

SAFE TO RESUME FRONTEND RELEASE: NO.

NEXT ACTION: coordinate external deployments, obtain the revised storage-repair authorization, freshly account for all project media files and private uploads, and plan API-only canonical remount using the existing validated image with explicit no-Alembic uvicorn command. Then separately address schema review. No additional feature/release changes were made in consolidation.

Rollback was not required. Retained project beat/worker containers provide narrow recovery options if a proven service gap arises, subject to the documented safeguards; neither should be routinely restarted.
