# Reconciled Chess baseline — final worker release preparation, 18 October 2026

## Recommendation

**NO-GO for release until concurrent frontend deployment is coordinated. Technical qualification passed.** No worker deployment, restart, production build, database write/migration, task dispatch/cancellation, discovery activation, queue/schedule or Cloudflare modification occurred. Only local preparation and isolated synthetic QA ran.

Fresh closing assessment: **2026-10-18T18:11:57.151831+08:00**. The original 16:27 assessment was refreshed after the pause; its key evidence is preserved under `first-assessment-1627/`. Earlier deployment attempts remain closed. No deployment window is authorized by this report.

## Accepted local baseline and drift checks

The user-authorized reconciled baseline is now `ops/reconciled-worker-preparation-20261018/runtime-baseline.json`. Fresh full fingerprints match it for all eight tracked containers. The approved Chess frontend remains unchanged. Container IDs, starts, restarts, environment/configuration, mount and network fingerprints matched opening/closing snapshots. Seven production Compose services remain on project `indian-ott-tracker`; the eighth tracked container is separate Discord. All health-checked services are healthy, other tracked services are running, restart counts zero.

- indian_ott_api: `sha256:168e63d6de2c9a927c5ce66610ed2202acc9f5e64fa64bf58c9615588d534562`
- indian-ott-tracker-frontend-1: `sha256:4d0f1a4309190c1526e13360c8e27b3ec484bd0fc420e55ffd18a586ab0dc094`
- indian-ott-tracker-worker-1: `sha256:13cf410886a3c8a2eb4a253aec699e0f3abd8c7ebfafd29704090bc0ee2d97d7`
- indian-ott-tracker-beat-1: `sha256:662f023d5bf5f04dc2625b8900d1411f7c1f973a06ef7c3f7beccd3109f76192`
- indian_ott_postgres: `sha256:33f923b05f64ca54ac4401c01126a6b92afe839a0aa0a52bc5aeb5cc958e5f20`
- indian_ott_redis: `sha256:e7723ff73d963f5cc6d9c4643ea3d989527a402a319239054e9472a7fb9219a2`
- indian_ott_cloudflared: `sha256:51c9cefcb4569df44e1ad403ab1d3d8065aa8e84339bcfc6aee75502e1140339`
- discord-bot: `sha256:332f522caa92c8d3d7f54c74c531674d31e396d04ad38db61775994def31ccea`

The local copied `preflight.py` changes only its expected-baseline path to the accepted local file. The shared qualified host-source manifest was verified before preparation; baseline acceptance and prepared file hashes are retained. Full drift comparison remains mandatory; nothing ignores frontend changes. No `deploy.py` was copied or executed, no closed attempt markers were cleared and no deployment pass was armed. The read-only qualification exercised the image/config/queue/availability checks; it is not an immediately-before-replacement authorization.

The corrected mount guard normalizes only ordering of bind strings and complete structured mount objects. It preserves duplicates and all reported source/destination/type/mode/RW/driver/propagation attributes; unrelated HostConfig security settings remain compared. Genuine differences still fail. Docker process checks use `-eo pid,args`, paired with live Celery consumer evidence rather than absent Redis lists alone.

## Candidate, rollback and compatibility

Candidate `sha256:80a60d48ec71610c4ee2bfa266b9759638a3a4efaff4309dc5968a4af979ca96` and rollback/current `sha256:13cf410886a3c8a2eb4a253aec699e0f3abd8c7ebfafd29704090bc0ee2d97d7` exist by exact immutable image ID. Candidate base layers and runtime image configuration match the current worker. Fresh complete `/app` hashes differ only by the approved additions `app/workers/manual_discovery_pilot.py` and `app/services/manual_discovery_pilot.py`; no original file, dependency or migration changed. No rebuild, retag or candidate replacement occurred. This retains Reader's Corner, Dream Cast, Games, Instagram and OTT worker functionality.

Both worker-only Compose overrides rendered successfully. Unrelated service specifications are identical; worker command, environment/credentials, user, read-only root, restart policy, volumes and networks match production. Credentials were compared in memory and not exported. Rollback is prepared as `docker compose -p indian-ott-tracker -f docker-compose.yml -f ops/reconciled-worker-preparation-20261018/rollback-worker.override.yml up -d --no-deps --no-build --pull never worker`. This command was **rendered/verified, not executed**. It preserves the Celery command rather than invoking the image's default API/migration entry path.

The current API/frontend/database remain compatible: the accepted frontend contains only the previously reconciled Chess presentation changes, while API and worker base are unchanged. Complete Git provenance of production remains unknown; local Git/source edits are not treated as its source release.

## Complete fresh test results

- **387 application regression tests passed**, 24 warnings, against the exact approved candidate with network disabled, synthetic SQLite/fake providers. Includes manual targeting, identity/duplicates, undated discovery, reconciliation, homepage, Dream Cast, Reader's Corner, Games, Instagram, Chess and v1 coverage.
- **8 PostgreSQL safety checks passed** in isolated `discovery_qa`, synthetic records only: undated commit/date preservation, UUID replay, conflict rollback, advisory-lock exclusion, metadata drift, NOWAIT row lock, external-ID writer lock, process-death rollback/lock release. Disposable QA network/container/storage were cleaned up. No production database access by these tests.
- **152 guard/capture/monitoring tests passed**: 42 diagnostic/configuration/window/legacy capture tests, 56 availability capture tests, 54 actual monitor/policy integration tests. Retained log: `pytest-checkers-and-monitor.txt`.

Coverage retains immediate rollback for critical worker crash/registration/restart/protected-state failures, repeated origin-failure rollback, bounded paired retries for transient public failures, 403/1010 separation from origin health, conservative rollback on persistent public failure/uncertain evidence, one-time rollback markers and unrelated-service/database protections. HTTP/rollback mutations are mocked in these tests. No live candidate monitoring or rollback is claimed.

## Fresh worker, database and health evidence

Live node `celery@e787345e072b` had **0 active / 0 reserved / 0 ETA-scheduled** tasks; normal/manual queue lengths **0/0** across Redis priorities; unacknowledged hash/index **0/0**. These are snapshot counts, not reservations. The only consumed queue was `celery`; no manual consumer. Normal registrations total 57 (48 application plus nine built-ins). Both discovery flags were false, manual task absent, identity correction unscheduled, optional reconciliation disabled. Schedule hash `3d4fab1097816242c06da011cfe6f28f0f557a8b7db5013da7fe6791a7a94aaf` is unchanged. Celery read-only inspection exchanges transient broker control/reply messages; no application task was dispatched.

Recent two-hour worker logs recorded 0 captured error signals, successful notification jobs, enrichment and data-health jobs, and normal OTT audit/research activity. Hourly audit duration was up to 170.66s; the :36 burst is excluded from proposed replacement slots.

Database `ott_tracker`, schema `c13a2026dream`, verified under `REPEATABLE READ READ ONLY` with statement timeout and explicit rollback. Protected table fingerprints were captured; no discovery/manual audit state existed. Tamil SELECT-only Texla search still returned 47999; OTT count 37286. Normal scheduled background writes continue; no claim of an entire frozen/unchanged database is made. The search limiter was disabled only in the short-lived diagnostic child, leaving running API behavior untouched.

Cloudflare-aware integrated preflight passed: public `/` and `/api/v1/home?language=ta`, direct API homepage and Nginx static/proxied homepage checks all succeeded. Sanitized statuses, timestamps, redirects, headers/Ray IDs, timings, process exits and independent origin results are retained in `availability-readiness.jsonl`. Latest round needed zero retries. This is preflight availability only, not ten-minute post-install monitoring.

Automatic approval review initially blocked homepage probes because their write safety was unproven. Before retry, deployed homepage/recursive helpers, imported release/language/platform helpers, middleware and DB dependency were read directly from production source. They perform SELECT/serialization without a limiter/cache/task/commit path; autoflush is disabled and the dependency closes without commit. The narrowed evidence-backed run was approved. One database approval review timed out and was retried once successfully. No rejection was bypassed or unsafe route opened.

## Upcoming jobs and conditional quiet windows

Projection generated **2026-10-18T18:12:05.535724+08:00** from live Beat definitions and retained dispatch phase. Next expected jobs:

- request-discord-recovery: 2026-10-18T18:16:27.029762+08:00
- request-email-recovery: 2026-10-18T18:16:27.031666+08:00
- metadata-enrichment: 2026-10-18T18:21:16.906005+08:00
- data-health: 2026-10-18T18:21:16.907562+08:00
- image-recovery: 2026-10-18T18:36:16.899731+08:00
- ott-catalogue-audit: 2026-10-18T18:36:16.900751+08:00
- movie-request-maintenance: 2026-10-18T18:36:16.901611+08:00
- ott-research: 2026-10-18T18:36:16.904628+08:00
- imdb-id-recovery: 2026-10-18T19:36:16.890120+08:00
- imdb-rating-refresh: 2026-10-18T19:36:16.895198+08:00
- image-health: 2026-10-18T19:36:16.896653+08:00
- ott-queue: 2026-10-18T19:36:16.897701+08:00
- tmdb-catalogue-weekly-reconciliation: 2026-10-18T19:36:16.898253+08:00
- movie-discovery-morning-evening: 2026-10-18T19:59:59.999612+08:00
- ott-research-daily: 2026-10-19T02:59:59.999445+08:00
- content-safety: 2026-10-19T04:14:59.999473+08:00
- ott-verification: 2026-10-19T07:36:16.889732+08:00
- justwatch-source-refresh: 2026-10-19T07:36:16.891005+08:00
- notifications: 2026-10-19T07:36:16.891237+08:00
- ottplay-source-sync: 2026-10-19T07:36:16.892161+08:00
- ott-web-research: 2026-10-19T07:36:16.892682+08:00
- ott-intelligence-daily: 2026-10-19T07:36:16.893370+08:00
- release-status: 2026-10-19T07:36:16.894319+08:00
- trailer-backfill: 2026-10-19T16:14:59.999504+08:00
- movie-discovery-weekly-reconciliation: 2026-10-25T03:29:59.999542+08:00
- ott-research-weekly: 2026-10-25T03:59:59.999419+08:00

Unknown interval phases: **ott-intelligence-weekly, ott-gold-set-evaluation, cleanup**. Missing history, ad-hoc tasks, retries and scheduler drift mean no guaranteed quiet reservation.

Conditional proposals for 18 October, Singapore time:

- 2026-10-18T19:12:00+08:00 through 2026-10-18T19:15:15+08:00; latest replacement start 2026-10-18T19:12:45+08:00; next predicted dispatch 2026-10-18T19:16:27.029762+08:00; 72.0s margin.
- 2026-10-18T19:27:00+08:00 through 2026-10-18T19:30:15+08:00; latest replacement start 2026-10-18T19:27:45+08:00; next predicted dispatch 2026-10-18T19:31:27.029762+08:00; 72.0s margin.

These are **not scheduled or authorized**, and are not recommended for execution until the competing release is resolved. The 150-second startup allowance and at least 60-second margin precede the next projected dispatch. They are replacement/initial verification slots, not ten task-free minutes: normal five-minute jobs must continue, followed by at least ten continuous healthy monitoring minutes and scheduled enrichment success. Repeat every live idle/backlog/drift/health gate immediately before any separately authorized replacement. Expired windows must not be reused.

## Concurrent session and remaining release blocker

Read-only app inspection found **“Add OTTTracker Games section”** active in the same workspace, with explicit separate approval to deploy Chess premium graphics/move history. Its latest turn was preparing/retesting a frontend candidate after a missing-test-input gate; it had not changed the observed production frontend as of this assessment. This is a genuine competing release, not merely an idle editor. No message was sent to that chat and no work there was interrupted.

**Require explicit coordination before release**: serialize the frontend and worker attempts; if frontend changes, reconcile its exact immutable image/configuration and refresh the accepted baseline rather than ignoring drift. If it stays unchanged, confirm the other release is held/completed before a fresh worker attempt. This preparation cannot establish an exclusive production deployment lock or authorize another chat's actions.

The worker tests and technical preflight are green, but the concurrent release gate remains unresolved. Preserve all newer functionality and the immutable worker candidate. Obtain separate worker deployment authorization only after coordination, a valid window and fresh complete gates. Stop here; no automatic retry or deployment.
