# Fresh quiet-window deployment readiness — 18 October 2026

**GO_FOR_SEPARATELY_AUTHORIZED_QUIET_WINDOW_PREFLIGHT. No deployment authorized or performed by this assessment.** The17October windows are expired and must not be reused. All proposed times below are **Singapore time,18October2026 (SGT, UTC+08)**.

## Current time and production state

Initial worker evidence: **01:58:40SGT**. Closing snapshot: **01:59:59SGT**; report clock checked at02:00:12SGT. Celery RPC replies are collected over several seconds, not an atomic promise of future idleness.

Compose project `indian-ott-tracker`; current worker container `bb904dc08c2d94f0a4370ef59389c9bd3ba32e0e2e7f7f16868d709eb277de2e` remains on **`sha256:13cf410886a3c8a2eb4a253aec699e0f3abd8c7ebfafd29704090bc0ee2d97d7`**. Approved candidate verified available and unchanged: **`sha256:80a60d48ec71610c4ee2bfa266b9759638a3a4efaff4309dc5968a4af979ca96`**. Current image is also the rollback image.

All8 tracked runtime snapshots match the documented post-rollback baseline, including images, IDs, starts/restarts and configuration/mount/network fingerprints. Closing snapshots remained identical. Worker/API/frontend/beat/PostgreSQL/Redis healthy; cloudflared and Discord running without configured health checks. Restart counts0. No unexpected production drift or competing container replacement was observed. Historical production Git provenance remains unknown; local Git is not substituted for image identity.

## Fresh queue and task counts

Both inspected snapshots reported **active0 / reserved0 / worker ETA-scheduled0**. Closing normal backlog0, manual backlog0 and unacknowledged hash/index0, including Redis priority buckets0/3/6/9. Only expected worker `celery@bb904dc08c2d` responded, consuming only queue/routing `celery`. No worker consumes `ott.manual-discovery-pilot`. Missing Redis queue lists were corroborated with live active_queues/stats/registration inspection, not treated alone as proof of no consumer. Worker ETA-scheduled0 is distinct from future Beat schedules, which remain enabled.

Normal registry remains57 total entries:48 application tasks plus9 Celery built-ins. Schedule and registration hashes match the prior baseline. New manual task `movies.manual_discovery_pilot` is absent from the normal worker. Both `OTT_IDENTITY_REPAIR_ENABLED` and `OTT_MANUAL_DISCOVERY_PILOT_ENABLED` remain absent/off; broader optional reconciliation flag remains false. The new paths are inactive. **Legacy scheduled catalogue/date-based discovery jobs still run normally**; this report does not claim all pre-existing automatic imports are globally disabled.

## Recent operational evidence

The inspected two-hour log interval ends01:58:40SGT. Eight metadata-enrichment and eight data-health runs succeeded; both notification-recovery jobs succeeded24 times each. Four movie-request and four OTT-research runs, two image-recovery/catalogue-audit runs and the six-hour job group also completed. **No failed/raised task, ERROR/CRITICAL log or unregistered-task message was found in that interval.**

Most recent catalogue reconciliation (`07ad7050-008c-4f02-93d9-7c551b129c89`) received01:36:16.898SGT and succeeded01:38:07.602SGT in110.708seconds; result processed218, inserted90, existing62, filtered66, duplicate_imdb0, errors0. These are normal existing automation results, not work started by this investigation. The earlier blocked task701cf… completed naturally the previous evening as documented. Provider latency and data volume mean past durations are not guaranteed maxima.

All existing registrations are retained and sampled scheduled work is operational; every task was **not** manually invoked or tested live, because dispatch was prohibited. Full browser/authenticated workflows were not exercised. No claim of comprehensive live execution of all48 application tasks is made.

## Upcoming jobs and timing basis

Predictions use the actual running app's Beat configuration plus latest dispatch logs, not the expired17October recommendations. Expected times may move with scheduler drift, restart, network/provider work or ad-hoc jobs. Persisted Beat state was not modified.

- Notification recovery: **02:01:22**, then02:06:22,02:11:22,02:16:22 and every5minutes.
- Metadata enrichment and data health: **02:06:16**, then02:21:16 and every15minutes.
- OTT research/movie-request maintenance: **02:06:16**, then02:36:16, every30minutes.
- Image recovery/OTT catalogue audit: **02:36:16**, hourly; avoid that combined burst.
- Daily OTT research: **03:00**; weekly discovery: **03:30** Sunday; weekly OTT research: **04:00**; content-safety scan: **04:15**. These cron times follow Asia/Singapore.
- IMDb-ID backfill: **04:36:16** (five-hour interval).
- Catalogue reconciliation, image-health, OTT-queue and IMDb refresh: **07:36:16** (six-hour interval). The entry name containing "weekly" does not change its actual21600-second frequency. Daily operations sharing that time may add load.
- Regular date-based movie discovery: **08:00**, then20:00. Trailer backfill:16:15.

Unknown exact due times for weekly entries without retained dispatch history, ad-hoc tasks and retry/backoff traffic remain risks. Complete interval projections are in `expected-jobs.json`; cron schedules remain in `worker-state.json`.

## New recommended window and margins

**Primary replacement slot:02:12:00–02:15:30SGT on18October.** This is after the expected02:11:22 notification pair and before02:16:22's next pair. Only proceed after the earlier02:06 enrichment/research batch has completed and fresh inspections confirm no active/reserved/ETA/backlog work. Ending replacement by02:15:30 leaves at least52seconds before the next predicted scheduled dispatch.

**Fallback replacement slot:02:27:00–02:30:30SGT**, after02:26:22 notifications and before02:31:22. It likewise requires fresh gates and a52-second cutoff margin. If a window has expired or work is present, stop; do not automatically roll to a later window, pause schedules or revoke work.

Complete lengthy image/test/configuration checks ahead of the short replacement slot; leave only fresh live drift/idle/broker checks and worker replacement/initial health verification inside it. The3m30s slot is for replacement and initial checks, **not** the entire post-deployment observation. Notifications run every5minutes, so there is no schedule-guaranteed10-minute task-free period. Once the new worker is healthy, at least10minutes of monitoring must preserve and observe normal jobs. For the primary slot, allow verification through02:25:30 or later, including the02:21 enrichment cycle. A slow startup needs a longer interval; a missed cutoff is not permission to rush.

Neither slot is reserved, scheduled or approved for execution. Future asynchronous/user-triggered work can invalidate the estimates immediately. No automatic retry, reminder or deployment has been arranged.

## Safety, corrected checker and rollback

**31 corrected guard/checker tests passed again.** Binds and structured Mounts comparisons normalize list ordering only. Full source, destination, type, driver, mode, read-only status, propagation, duplicate mappings and all other host/security fields remain significant. Genuine changes, missing/malformed process tables, unexpected live workers/queues, missing replies and registration differences still fail closed. No drift check was weakened to create a quiet window.

Current/approved/rollback image IDs verified by Docker image inspection. Rendering the existing worker-only rollback override confirmed the current13cf… image and preserved `celery -A app.workers.celery_app.celery_app worker --loglevel=INFO` command; `--no-deps --no-build --pull never` remains the prepared worker-only plan, **not executed**. The image's default API/migration command must not be used.

The immutable approved candidate remains the previously qualified two-file manual-only addition. It requires **no migration, table change, data correction or production configuration change** merely to install on the normal worker with the original disabled environment. The387 regression tests and8 isolated PostgreSQL safety checks are prior release-qualification evidence; this strictly read-only assessment reran only the31 local checker tests, not production write tests or application jobs. A later authorized deployment still needs whatever fresh qualification and final gates its authorization requires.

## Readiness and stop point

**GO for a separately authorized fresh worker-only preflight and conditional quiet-window replacement; NO automatic deployment under this request.** There are no current observed image/configuration/health/queue blockers. Point-in-time idleness is not future authorization or an assurance that the slot remains free. Any future positive active/reserved/backlog result must stop deployment without task interruption.

No production deploy/service replacement, restart, rebuild/pull, SQL write/migration, application-task dispatch, revoke/cancel/retry, schedule/consumer change or discovery activation occurred. Standard read-only Celery inspection uses transient control/reply traffic; it did not dispatch application tasks or create manual consumers. No production SQL was required for this assessment. Existing background database/media changes were neither frozen nor attributed to this investigation. No global unchanged-data claim is made.

Evidence directory `ops/quiet-window-readiness-20261018/`: runtime/drift and image verification, worker-state.json, closing-state.json, registry.json, recent-task-summary.json, Beat/worker logs, expected-jobs.json, rollback-readiness.json, pytest-checkers.txt, readiness.json and redacted command records. **Stop after this report and await explicit deployment authorization.**
