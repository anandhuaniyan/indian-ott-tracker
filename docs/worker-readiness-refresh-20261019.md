# Refreshed worker readiness — October 19, 2026

## Decision

**NO-GO for release admission: technical qualification passed, but an exclusive production release hold is not established. No deployment was performed or authorized.**

Fresh observation: 2026-10-19T01:16:01.576070+08:00. The clock reads October 19 around 01:15 SGT, contrary to the request describing 01:55–03:25 as expired. That previous period is retired for this assessment; its authorization/hold is not reused.

## Exact observed production baseline

- /indian_ott_api: `sha256:168e63d6de2c9a927c5ce66610ed2202acc9f5e64fa64bf58c9615588d534562`; healthy; restart count 0.
- /indian-ott-tracker-frontend-1: `sha256:472460cf10d1cc8cd4a3ac4a59ee7245ec08f0bc7a2a2b547b997d101e08bbc5`; healthy; restart count 0.
- /indian-ott-tracker-worker-1: `sha256:13cf410886a3c8a2eb4a253aec699e0f3abd8c7ebfafd29704090bc0ee2d97d7`; healthy; restart count 0.
- /indian-ott-tracker-beat-1: `sha256:662f023d5bf5f04dc2625b8900d1411f7c1f973a06ef7c3f7beccd3109f76192`; healthy; restart count 0.
- /indian_ott_postgres: `sha256:33f923b05f64ca54ac4401c01126a6b92afe839a0aa0a52bc5aeb5cc958e5f20`; healthy; restart count 0.
- /indian_ott_redis: `sha256:e7723ff73d963f5cc6d9c4643ea3d989527a402a319239054e9472a7fb9219a2`; healthy; restart count 0.
- /indian_ott_cloudflared: `sha256:51c9cefcb4569df44e1ad403ab1d3d8065aa8e84339bcfc6aee75502e1140339`; running; restart count 0.
- /discord-bot: `sha256:332f522caa92c8d3d7f54c74c531674d31e396d04ad38db61775994def31ccea`; running; restart count 0.

Approved candidate: `sha256:80a60d48ec71610c4ee2bfa266b9759638a3a4efaff4309dc5968a4af979ca96`. Production worker is also the rollback image. Both are present and exact immutable IDs were verified. All eight tracked IDs, images, starts, configuration/mount/network fingerprints match the accepted Chess baseline. Completed Chess frontend remains 472460cf…; its container and configuration are unchanged. Nginx is within frontend. No new browser gameplay or write-triggering feature requests were made.

## Compatibility and safety

Full candidate /app hashes match the approved two-module-only addition; prior source and runtime image settings/base layers are preserved. No migration, dependency change or production database modification is required. Rendered deploy and rollback configurations preserve command, environment, credentials, user, root filesystem policy, mounts, networks and unrelated services. Commands were rendered only, never executed. Future rollback remains worker-only using the exact 13cf… image and --no-deps --no-build --pull never.

Fresh qualifications:
- 387 exact-candidate regressions passed (24 deprecation warnings); network disabled, synthetic SQLite/fake providers.
- 8 PostgreSQL safety checks passed in disposable isolated synthetic QA; productionAccess=false. QA resources removed.
- 197 existing safety tests passed: 42 corrected diagnostic/configuration/window/HTTP tests + 56 availability/capture tests + 54 monitor integration tests + 14 final phase/schedule gates + 31 maintenance coordination tests.
- 32 ninety-minute maintenance-window tests passed.
- An additional overlapping 141-test run passed. It is not added to the 197 count.
- One initial candidate-wrapper collection attempt lacked Docker pipe access under the sandbox. Its failure is retained; the permitted elevated isolated-candidate rerun passed. No safety assertion was bypassed. The historical wrapper rewrote its own local test-output log; no production or application source was modified.

Mount comparison remains order-independent without dropping security attributes. Process inspection uses -eo pid,args and live Celery corroboration. Cloudflare policy retains immediate critical-worker rollback, repeated-origin rollback, bounded public-only retries, independent treatment of 403/1010, conservative persistent/uncertain-failure rollback, durable sanitized evidence and no automatic deployment retry.

## Live tasks, features and health

Active 0; reserved 0; ETA-scheduled 0; queued {'celery': 0, 'ott.manual-discovery-pilot': 0}; unacknowledged hash 0; unacknowledged index 0. Counts are snapshots, not future guarantees.

Registry, routing and schedules match the qualified baseline: 57 registered tasks, normal celery queue only; no manual consumer. OTT_IDENTITY_REPAIR_ENABLED and OTT_MANUAL_DISCOVERY_PILOT_ENABLED remain off; manual task is absent and identity repair unscheduled. Existing legacy discovery, enrichment and reconciliation remain operational and enabled. Recent two-hour task logs show successful normal background work and no captured ERROR/CRITICAL/traceback/unregistered signals.

Paired public homepage/Tamil homepage API and internal Nginx/static, Nginx/API and direct FastAPI checks passed HTTP 200. Sanitized full evidence is retained in availability-readiness.jsonl. This is current-worker readiness, not candidate installation monitoring. PostgreSQL container is healthy; this assessment initiated no production SQL writes or migrations. Normal scheduled background writes were not stopped.

## New proposed maintenance period

**2026-10-19T02:10:00+08:00 through 2026-10-19T03:40:00+08:00 (90 minutes, SGT). Planning only, not scheduled or authorized.**
- Latest whole-operation start: 2026-10-19T02:15:00+08:00.
- Preflight deadline: 2026-10-19T02:25:00+08:00 (10-minute budget).
- Final gates then replacement admission: 2026-10-19T02:27:00+08:00–2026-10-19T02:27:45+08:00.
- Startup deadline: 2026-10-19T02:30:15+08:00; next predicted notification: 2026-10-19T02:31:27.031803+08:00 (about 72 seconds margin).
- At least 10 continuous healthy monitoring minutes; reserve up to 30 minutes and 20 minutes for rollback.
- Worst budgeted completion about 03:20:15, leaving 19 minutes 45 seconds before 03:40.
- Expected ordinary preflight including tests: 2–4 minutes; hard budget 10 minutes. Approval or diagnostic delays cannot extend deadlines.
- Full maintenance hold is not a task-free period. Beat schedules remain enabled; every relevant queue/task count must be zero immediately before replacement. Never interrupt running work or manufacture idleness.

## Upcoming jobs

- request-discord-recovery: 2026-10-19T01:16:27.031803+08:00.
- request-email-recovery: 2026-10-19T01:16:27.033325+08:00.
- metadata-enrichment: 2026-10-19T01:21:16.906624+08:00.
- data-health: 2026-10-19T01:21:16.908250+08:00.
- imdb-rating-refresh: 2026-10-19T01:36:16.895227+08:00.
- image-health: 2026-10-19T01:36:16.896613+08:00.
- ott-queue: 2026-10-19T01:36:16.897541+08:00.
- tmdb-catalogue-weekly-reconciliation: 2026-10-19T01:36:16.898275+08:00.
- image-recovery: 2026-10-19T01:36:16.899789+08:00.
- ott-catalogue-audit: 2026-10-19T01:36:16.901280+08:00.
- movie-request-maintenance: 2026-10-19T01:36:16.902270+08:00.
- ott-research: 2026-10-19T01:36:16.903709+08:00.
- ott-research-daily: 2026-10-19T02:59:59.999529+08:00.

Unknown schedule phases: ott-intelligence-weekly, ott-gold-set-evaluation and cleanup. Unscheduled jobs, retries and long reconciliation can invalidate the forecast. Daily OTT research is expected around 03:00 during the proposed broad hold and must remain enabled.

## Coordination blockers

Two other project chats were active. Add OTTTracker Games section was preparing a frontend-only Farmstead default-view release; no replacement had occurred at the latest confirmed runtime snapshot. Reconcile September 2026 OTT Movies was preparing catalogue evidence/previews. Active development is not itself drift, but an imminent frontend release must finish and be reconciled before worker admission if it changes production.

The user instructed obtaining CONFIRMED/CONFLICT from relevant release owners. A coordination message for 02:10–03:40 was delivered to Add OTTTracker Games section; confirmation is pending. Automatic approval review rejected messaging Reconcile September 2026 OTT Movies because explicit permission for that specific destination was not established. That message was not sent and no workaround was attempted. Human/Antigravity and other-host owner confirmation is also not established. The prior hold does not cover this new period.

Recommendation: obtain all relevant owner confirmations, reconcile any finished release without disabling drift guards, then obtain separate explicit worker deployment authorization. Rerun live drift, idle inventory and paired availability at that time. No automatic fallback or retry is armed.

## Evidence and restrictions

Fresh evidence: ops/worker-readiness-refresh-20261019/. No production deployment, restart, rebuild, migration, SQL write, task dispatch/cancellation, discovery activation, queue/schedule modification or Cloudflare change was initiated. Ephemeral Celery inspection control/replies are not task dispatch. Only isolated QA wrote synthetic test records. Stop after reporting.
