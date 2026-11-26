# Worker idle state and deployment timing — 17 October 2026

**GO for a separately authorized fresh quiet-window preflight. No deployment is authorized or performed by this investigation. The worker was idle in both observed snapshots, with no backlog. These are point-in-time findings, not a reservation of the worker or permission to resume the previous attempt.**

## Identified reconciliation task

Task `tmdb.catalogue_reconciliation`, ID `701cf29d-3e41-4fe1-ba47-5ae1101e37af`, **SUCCESS**. Worker log received/start approximately **11:36:16.9UTC** (19:36:16.9SGT); completion **11:39:01.3UTC** (19:39:01.3SGT). Recorded execution duration **164.4037seconds**, approximately2minutes44seconds. Redis result backend independently reports SUCCESS, date_done19:39:01.293351+08:00, no traceback, and matching result totals. The catalogue Redis lock is absent (TTL-2), consistent with normal lock release; it was not cleared by this investigation.

The previous preflight correctly stopped at11:37:50 while this task really was running. It completed naturally; no revoke, termination, retry or resubmission was issued. Only one completed catalogue execution is retained in the current worker's logs, so164.4seconds is an observed duration, **not an established typical duration, median history or upper bound**. Removed prior worker containers' task logs were not reconstructed. Provider latency, new-record counts and retries can make future runs longer.

This run reports processed318, inserted90, existing85, filtered143, duplicate_imdb0, errors0. The four segments were current year2026 (30 inserts),2027/2028 (0) and history (60). Some nested importer checkpoint details are cumulative across older runs and contain historical errors; those must not be confused with this run's top-level error count0.

## Normal production metadata effects

SELECT-only repeatable-read checks corroborate exactly **90 movie records created during the task window**, IDs49035–49124, between11:36:26.092843 and11:39:00.026478UTC. Languages:English20, Spanish20, French20, Japanese10, Korean10, Chinese10. This matches the task-reported90 inserts and demonstrates that its pre-existing catalogue importer performed real normal production writes. No Tamil/other-language assignment was invented by this investigation.

Related rows created during the same interval: external IDs51, images275, ratings128, credits863, release-date rows113 and OTT rows0. Existing metadata enrichment also ran concurrently, so these interval counts are **not** attributed individually/exclusively to the catalogue task. No per-row transaction audit exists tying every relationship to this Celery UUID. Importer operation-state checkpoints and last-success values were read, not modified.

Database `ott_tracker`, revision `c13a2026dream`, movie count **49,044** at12:05:31UTC, compared with48,951 at the earlier stopped attempt. The catalogue accounts for90 inserts; the retained normal `movies.discovery` log shows another pre-existing automatic date-based run at12:00–12:01UTC. The remaining count difference was not assigned field-by-field solely from aggregate counts. All these background workflows were left enabled as previously configured; **no imports or metadata writes were initiated by this read-only investigation**. No new identity-repair or manual-pilot operation-state rows exist.

## Current worker and queue observations

Initial live inspection completed at12:04:22UTC; closing inspection began12:07:06UTC and its RPC replies were collected over the following seconds. Both reported:

- Active0, reserved0, worker ETA-scheduled0.
- Exactly expected worker `celery@bb904dc08c2d`, consuming only queue/routing `celery`.
- Normal48 application registrations; process-local registry57 including9 Celery built-ins. Existing schedule/registration hash equals the baseline.
- New manual task `movies.manual_discovery_pilot` absent from the normal worker. No dedicated manual-queue consumer.

Final Redis read at **12:07:54.598290UTC**: normal and manual queue backlogs0 across all default Redis priority buckets0/3/6/9; unacknowledged hash0 (the initial snapshot also showed index0); catalogue lock absent. A missing Redis list is reported literally, not used alone as proof that there is no consumer. Live active_queues/stats/registered inspection supplied consumer evidence. Worker ETA-scheduled0 describes tasks already held by the worker, **not** the existence of future Celery Beat schedules.

Normal scheduled enrichment at12:06 also completed successfully according to the closing worker logs. Three earlier metadata runs took15.92–16.48seconds; three data-health runs8.06–9.49seconds. Ten observed runs of each notification recovery task took under0.17seconds. These are small observed samples, not guaranteed maximum durations. Ordinary administrative/user-triggered work may arrive at any time.

Celery inspection uses supported read-only control queries and transient broker reply traffic, not application-task dispatch. No add_consumer/cancel_consumer, purge, queue mutation, task submission or task-state modification was requested. Readiness is limited to the responding OTT worker and this Docker inventory; it does not establish absence of arbitrary nonresponding external clients.

## Beat schedule and next expected jobs

Timezone is **Asia/Singapore (UTC+08)**. Worker log clock is UTC; Redis task completion explicitly carries+08 and was converted accordingly. Predictions use the actual running app's schedule plus latest retained Beat dispatch logs, including the12:06 cycle. They are estimates subject to scheduler drift, clock changes, restart and ad-hoc work; persisted Beat database was not edited or opened for writing.

- Notification recovery pair: **12:11:22UTC /20:11:22SGT**, then every5minutes.
- Metadata enrichment and data health: **12:21:16UTC /20:21:16SGT**, then every15minutes.
- OTT research and movie-request maintenance: **12:36:16UTC /20:36:16SGT**, every30minutes.
- Image recovery and OTT catalogue audit: **12:36:16UTC /20:36:16SGT**, hourly; avoid this combined burst.
- IMDb-ID recovery: **15:36:16UTC /23:36:16SGT**, every5hours.
- Catalogue reconciliation, image-health, OTT-queue and IMDb refresh: **17:36:16UTC /01:36:16SGT on18October**, every6hours. The entry named `tmdb-catalogue-weekly-reconciliation` is misleading: its actual interval is21,600seconds (**six hours**, not weekly).
- Existing date-based movie discovery: next **00:00UTC on18October /08:00SGT**, following the20:00SGT run already observed today. Weekly discovery03:30SGT Sunday corresponds to19:30UTC Saturday; daily OTT research03:00SGT corresponds to19:00UTC.

Other daily/weekly jobs remain present. Exact future due times for weekly entries without a retained prior dispatch are unknown from these logs, so no all-schedules-clear guarantee is made. Complete interval projections and source evidence are in `next-expected-jobs.json` and `latest-beat-dispatches.json`.

## Recommended safe replacement windows

Primary proposed replacement window **17October12:12:00–12:15:30UTC /20:12:00–20:15:30SGT**, after the12:11:22 notification batch has completed and before12:16:22's next batch. Fallback **12:27:00–12:30:30UTC /20:27:00–20:30:30SGT**, after12:26 notifications and before12:31. Neither window is reserved, scheduled or approved for execution. If the proposed time has passed when authorization arrives, do not act on a stale recommendation.

The worker can become genuinely idle between existing jobs, as both observed snapshots show. Complete most image/test/configuration verification ahead of the short replacement slot; immediately before replacement require fresh live active/reserved/ETA inspections, broker backlog/unacknowledged counts and unchanged runtime/configuration. If any work is present, **stop** rather than kill it or automatically retry until green. Allow margin before the next scheduled batch and preserve normal warm shutdown semantics. Do not pause schedules, revoke tasks, purge queues, change flags or add consumers to create a maintenance window. Keep the actual replacement short; the subsequent health-monitoring period may overlap normal scheduled work and should observe, not suppress, it.

## Release and checker readiness

Current worker/rollback image `sha256:13cf410886a3c8a2eb4a253aec699e0f3abd8c7ebfafd29704090bc0ee2d97d7`, container `bb904dc08c2d94f0a4370ef59389c9bd3ba32e0e2e7f7f16868d709eb277de2e`. Approved candidate `sha256:80a60d48ec71610c4ee2bfa266b9759638a3a4efaff4309dc5968a4af979ca96` exists unchanged. The exact current/candidate IDs were verified by image inspect. Known candidate identity pins the previously qualified two-file overlay; no rebuild or production-source modification occurred.

All8 production runtime snapshots match the documented post-rollback baseline and remained unchanged through this investigation. Project `indian-ott-tracker`; worker/API/frontend/beat/PostgreSQL/Redis healthy, cloudflared/Discord running without configured health checks, all restart counts0. No competing container replacement or unexpected source/configuration drift was detected. Historical Git provenance remains unknown, not inferred from workspace Git.

Rollback image available; worker-only rollback override renders the expected image and existing normal worker command. Command flags `--no-deps --no-build --pull never` preserve unrelated services. No rollback or deployment command was executed. No migration is needed.

**31 corrected checker/configuration tests passed again** during this read-only investigation. Only Binds/Mounts list ordering is normalized; volume source, destination, type, driver, mode, RW, propagation, duplicates and other host/security fields stay significant. Genuine differences and missing/malformed Celery responses fail closed. The previous active-task refusal demonstrates that the idle gate also remains effective. The387 candidate regressions and8 PostgreSQL safety checks passed in the last authorized preparation; they were **not rerun in this strictly read-only investigation**, and this is not represented as a new full deployment preflight pass. No candidate-code changes occurred.

## Disabled-feature boundary and remaining risks

`OTT_IDENTITY_REPAIR_ENABLED` and `OTT_MANUAL_DISCOVERY_PILOT_ENABLED` remain absent/off; broader optional `MOVIE_RECONCILIATION_ENABLED` remains false. Thus the **new undated identity correction/manual pilot remains disabled**. However, **global automatic catalogue/discovery is not entirely disabled**: existing scheduled `tmdb.catalogue_reconciliation` and date-based `movies.discovery` continue, as their logs and normal writes confirm. They were already present in the approved baseline. A gate asserting that *all* automatic imports are off would be false; do not conceal this distinction or disable these workflows without separate authorization.

Decision: **GO for a fresh, separately authorized worker-only inactive-code preflight during a verified quiet window; NO-GO for an automatic/immediate deployment under this read-only request.** Fresh drift/idle checks and required deployment qualification are still mandatory at execution time. No ten-minute post-deployment monitoring was performed because no deployment happened. No guarantee of future idleness, typical catalogue duration, exact per-row attribution of all background changes or all unknown weekly due times is made.

No production deploy/restart/build, database write/migration, task dispatch/revoke/retry, queue activation or scheduling change occurred. Only local reports/diagnostic evidence and31 local checker tests were produced. Nothing was scheduled to resume automatically.

Evidence: `ops/worker-idle-readiness-20261017/` worker-state.json, closing-worker-state.json, closing-broker.json, catalogue-log-events.json, database-evidence.json, observed-duration-summary.json, Beat/worker logs, next-expected-jobs.json, registry.json, runtime snapshots/drift.json, release-readiness.json, rollback-readiness.json, pytest-checkers.txt and readiness.json. Commands retain redacted stdout/stderr/exit evidence. **Stop here and await explicit authorization.**
