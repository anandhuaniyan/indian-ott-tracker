# Manual discovery safeguards deployment — ROLLED BACK, 17 October 2026

**ROLLED BACK. The approved candidate was briefly installed, then the prepared worker-only rollback restored the previous production image. No second deployment was attempted. The trigger was a false-positive configuration comparison, not a confirmed application regression.**

## Exact release outcome

- Previous and currently running worker image: `sha256:13cf410886a3c8a2eb4a253aec699e0f3abd8c7ebfafd29704090bc0ee2d97d7`.
- Candidate briefly installed, **not currently deployed**: `sha256:80a60d48ec71610c4ee2bfa266b9759638a3a4efaff4309dc5968a4af979ca96`.
- Original worker container: `31f35fcc3b2440a57ff64bce7000342dc0fc713c1cac4bae7ccca1583dcb49eb`.
- Candidate worker container: `adb6f663ca257b20f327f816bd57ac466d06370ef812ba90094c93fe71780945`.
- Restored/current worker container: `bb904dc08c2d94f0a4370ef59389c9bd3ba32e0e2e7f7f16868d709eb277de2e`.
- Rollback completed: `2026-10-17T11:14:49.020809+00:00`. Only worker service was replaced, once to candidate and once back. The restored container's Docker RestartCount0 is not a claim that no worker replacements happened.
- Production historical Git provenance remains unknown. Immutable image identity, full source/layer comparison and runtime configuration are the release evidence; no local commit is falsely asserted as production.

## Fresh preflight and qualification

Correct Compose project `indian-ott-tracker`, current baseline13cf… and exact approved80a60… candidate/rollback IDs verified. Corrected PID-preserving `docker top -eo pid,args`, complete Docker process inventory and live Celery queues/registrations/stats passed. Normal worker registration57 total (48 application plus9 Celery built-ins), only queue `celery`; no manual task or dedicated consumer. Both new discovery/manual flags absent/off, broader reconciliation false, schedules unchanged.

Effective worker command/environment/user/mounts/network/read-only/restart settings matched. Candidate full file/layer comparison confirmed only the approved two added manual modules, no modified/deleted existing functionality, dependencies, migration files or frontend assets. API/frontend/beat/Redis/PostgreSQL/cloudflared/Discord baseline identities matched. Database `ott_tracker`, revision `c13a2026dream`; no migration needed. Public homepage/API health passed. Both rendered worker-only deploy/rollback overrides preserved unrelated services and existing worker command; no image default API/migration CMD was used. Final fresh active/reserved inspection and queued/unacknowledged counts were zero immediately before Compose replacement. Normal schedules were not paused.

All **387 exact-image regressions passed**,24 existing warnings,29.14seconds. All **8 PostgreSQL safety checks passed again** in disposable internal-only synthetic QA; those temporary database/network resources were removed. No rebuild or pull occurred. No test, migration, import or new repair task ran against production.

## Why rollback occurred

Post-install verification compared `HostConfig` dictionaries exactly. Docker Compose returned the same two bind entries in reversed list order:

- Previous: `indian-ott-tracker_ott_media_data:/app/media:rw`, then `indian-ott-tracker_ott_private_uploads:/app/private_uploads:rw`.
- Candidate: the private-upload mapping first, then the media mapping.

This caused `CRITICAL host configuration changed` and executed the prepared worker rollback immediately. Retained inspect evidence established that **Binds list ordering was the only HostConfig difference**. Source volume, destination, read/write mode, actual structured Mounts and environment were identical for both candidate and restored worker. No volume/file/configuration change was made to address the false positive. The initial exact-list guard was too strict and caused an unnecessary worker rollback; this is acknowledged as a deployment-checker error.

Local-only `configuration.py` now sorts only the Binds list before comparing HostConfig; structured mount comparisons and every other field remain strict. **4 additional local regression tests passed**, proving order equivalence while still rejecting source/destination/mode/duplicate and other host-setting changes. `deploy.py` was updated locally for future review only. Its existing attempted-deployment marker prevents blind reuse; the corrected guard was **not** used for another production replacement. Candidate image/source was not rebuilt or changed.

## Restored-worker monitoring and service verification

The restored worker was monitored for **602.9 healthy seconds**, 20 samples. First retained sample `2026-10-17T11:16:00.720649+00:00`; last retained sample `2026-10-17T11:25:41.258962+00:00`. Healthy duration uses the monotonic clock started when health was first observed, before the initial queue/HTTP probe completed. Completion `2026-10-17T11:26:10.286837+00:00`. This is post-rollback monitoring of13cf…, not qualification of80a60… in production.

Worker healthy and ready; zero unexpected restarts, ERROR/CRITICAL logs, unregistered tasks or tracebacks during monitoring. Every sampled homepage and `/api/v1/home?language=ta` request returned HTTP200. Live inspections throughout and at completion verified only the normal celery consumer, unchanged normal registry/beat schedule and no manual task registration. No discovery/manual task invocation or operation-state row appeared. Both flags remained disabled. Existing scheduled metadata enrichment success observed: **True**. Recorded normal task events: `{"notifications.request_discord_recovery:received": 2, "notifications.request_discord_recovery:succeeded": 2, "notifications.request_email_recovery:received": 2, "notifications.request_email_recovery:succeeded": 2, "operations.data_health:received": 1, "operations.data_health:succeeded": 1, "tmdb.metadata_enrichment:received": 1, "tmdb.metadata_enrichment:succeeded": 1}`.

All seven unrelated service IDs/images/start times/restart counts/configuration/mount/network fingerprints remained unchanged. API, frontend, beat, PostgreSQL and Redis healthy; cloudflared and Discord running with no configured health checks. Existing Reader's Corner, Dream Cast, Games, Instagram and OTT source/configuration remain on the original production baseline. Full browser/authenticated feature flows were not retested against production; only safe public HTTP/data checks were used. No movie detail or rate-limited search route triggering Dream Cast/Redis application writes was opened.

## Database preservation and evidence limits

No deployment/rollback/monitor script issued production INSERT/UPDATE/DELETE or migration. Both discovery paths remained disabled and no new task was dispatched. Database revision, complete Texla movie row/IMDb mapping and Tamil SELECT-only search result stayed unchanged; new repair/pilot state count0. The deployment changed no data schema or existing media files/relationships.

Complete ordered fingerprints unchanged for: external_ids, movie_release_dates, users, admin_audit_logs.

Tracked fingerprints that changed while unchanged normal background workflows ran: movies, movie_credits, movie_images, movie_ratings, ott_availability. Detailed before/after counts/hashes are in `database-before.json`, `database-after.json` and `rollback-monitor-result.json`. These changes are not represented as a global database freeze or attributed field-by-field to one job. Existing scheduled enrichment was deliberately preserved; no new catalogue-wide work was launched by this release. No whole-database restore or automatic data rollback occurred.

Candidate-worker full application monitoring did not complete because the guard rolled it back immediately. Candidate startup logs were not retained before Compose removed that container, so its brief lifetime is not asserted to have full browser/task-flow qualification. The verified facts are no task dispatch by this attempt, unchanged disabled environment/normal command, and subsequent zero new repair states plus healthy restored-worker monitoring.

## Remaining work and stop point

Manual safeguards are **not deployed**; the previous discovery correction remains installed and disabled. The corrected local guard needs a fresh review and baseline reconciliation to the restored worker container before any newly authorized attempt. Candidate80a60… remains unchanged/available; no repeated rebuild, bypass or production retry was made. A future fresh preflight must use the observed restored worker baseline and repeat exact image/configuration/idle/queue safety checks; old container-ID snapshots must not be treated as current. No pilot or manual consumer may run without separate explicit authorization.

Evidence: `ops/manual-pilot-final-deployment-20261017/` deployment-command.json, deployment-failure.json, rollback-intent.json, rollback.json, host-config-difference.json, semantic-configuration-proof.json, pytest-exact-image.txt, postgres-safety.json, pytest-configuration.txt, rollback-monitor-samples.json, rollback-monitor-result.json, queue-after-monitoring.json, database before/after files and final-report.json. Captured command stdout/stderr/exit evidence is retained with credential redaction.

**Stop after restored-worker verification. No further deployment, automatic discovery activation or pilot execution is authorized by this completed attempt.**
