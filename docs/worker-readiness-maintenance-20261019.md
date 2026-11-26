# Fresh worker readiness and 90-minute maintenance proposal — October 19, 2026

## Recommendation

**GO for a separately authorized worker-only deployment, subject to fresh final gates. No deployment is authorized by this assessment.** All technical checks passed, no new production drift was found, and the user explicitly confirmed a **planning-only exclusive production release hold for October 19, 01:55–03:25 SGT**. The earlier October 18 hold/windows were not assumed or reused.

Initial Singapore clock: **01:01:40**. Full readiness/health observation: **2026-10-19T01:02:53.770195+08:00**. Closing runtime/configuration check: **2026-10-19T01:06:09.262705+08:00**. Final Celery/backlog count snapshot: **2026-10-19T01:06:11.851366+08:00**. Forecast/report generated around 01:07. These are observations, not promises of future idleness.

## Current exact production baseline

- indian_ott_api: `sha256:168e63d6de2c9a927c5ce66610ed2202acc9f5e64fa64bf58c9615588d534562`
- indian-ott-tracker-frontend-1: `sha256:472460cf10d1cc8cd4a3ac4a59ee7245ec08f0bc7a2a2b547b997d101e08bbc5`
- indian-ott-tracker-worker-1: `sha256:13cf410886a3c8a2eb4a253aec699e0f3abd8c7ebfafd29704090bc0ee2d97d7`
- indian-ott-tracker-beat-1: `sha256:662f023d5bf5f04dc2625b8900d1411f7c1f973a06ef7c3f7beccd3109f76192`
- indian_ott_postgres: `sha256:33f923b05f64ca54ac4401c01126a6b92afe839a0aa0a52bc5aeb5cc958e5f20`
- indian_ott_redis: `sha256:e7723ff73d963f5cc6d9c4643ea3d989527a402a319239054e9472a7fb9219a2`
- indian_ott_cloudflared: `sha256:51c9cefcb4569df44e1ad403ab1d3d8065aa8e84339bcfc6aee75502e1140339`
- discord-bot: `sha256:332f522caa92c8d3d7f54c74c531674d31e396d04ad38db61775994def31ccea`

The first seven are the existing `indian-ott-tracker` production Compose services; Discord is separately tracked. Nginx is part of frontend. Container IDs, image IDs, starts/restarts and full configuration/mount/network fingerprints match the previously approved completed-Chess baseline. Opening/readiness-closing/final records agree. **No unexpected drift.** API/frontend/worker/beat/PostgreSQL/Redis are healthy; Cloudflared and Discord are running without configured health checks. Restart counts zero.

The completed Chess frontend remains `sha256:472460cf10d1cc8cd4a3ac4a59ee7245ec08f0bc7a2a2b547b997d101e08bbc5`, container `616127c67215cfc318b031ed32fceccd5d5d9cbf6e945d4c1b82d8091343c536`. All **225 running static files** still match its approved immutable image proof. Nginx hash remains `2b0f3c484c1cf14acd249962c5f7901c9cfc3a83f4933886892da40e86a7b8c4`. Premium pieces, movement/history payload and other frontend modules were not modified or rebuilt. Source/Git provenance limits from the approved reconciliation remain: immutable artifact/frozen-source provenance is known, but no complete production Git revision label exists.

## Worker and Celery readiness

Current worker/rollback: `sha256:13cf410886a3c8a2eb4a253aec699e0f3abd8c7ebfafd29704090bc0ee2d97d7`. Approved candidate: `sha256:80a60d48ec71610c4ee2bfa266b9759638a3a4efaff4309dc5968a4af979ca96`. Both exact immutable images are available. Fresh complete `/app` comparison confirms only the two approved manual discovery module additions, with all existing source, runtime image configuration and base layers preserved. No new dependency, schema migration or production data change is required.

Rendered worker-only deploy/rollback overrides preserve worker command, environment/credentials, user/read-only root, restart policy, volumes and networks. Unrelated service specifications are unchanged. Credentials were compared in memory and not disclosed. API/frontend/beat/database/Redis/tunnel need no release. Existing candidate is compatible with the unchanged API and completed Chess frontend; no rebuild is needed.

Expected live worker `celery@e787345e072b` reported:

- Active **0**, reserved **0**, worker ETA-scheduled **0**.
- Normal queued **0**, manual queued **0**, across all Redis transport priority buckets.
- Unacknowledged hash **0**, unacknowledged index **0**.
- Only normal `celery` queue/routing consumed; **no dedicated manual queue consumer**.
- **57 registered tasks**: 48 application plus nine built-ins. Schedule hash remains `3d4fab1097816242c06da011cfe6f28f0f557a8b7db5013da7fe6791a7a94aaf`.
- `OTT_IDENTITY_REPAIR_ENABLED` and `OTT_MANUAL_DISCOVERY_PILOT_ENABLED` off; manual task absent and identity correction unscheduled. Broader optional reconciliation flag false.

These are the **new** correction/manual discovery paths. Legacy date-based discovery and normal enrichment/reconciliation schedules remain enabled; this assessment did not globally disable existing imports or jobs. Recent two-hour logs showed successful notification, enrichment, data-health, image recovery, catalogue-audit and IMDb work, with zero captured ERROR/CRITICAL/unregistered/traceback signals. Upcoming long reconciliation is listed below and must complete naturally; no task was interrupted, cancelled or dispatched by this assessment.

Celery read-only inspection exchanges transient broker control/reply messages. It is not application task dispatch, consumer activation, purge or schedule modification.

## Fresh test and integrity results

- **387 worker regression tests passed**, 24 warnings, **30.81 seconds**, against the exact approved candidate with network disabled and synthetic SQLite/fake providers.
- **8 PostgreSQL safety checks passed**, using disposable isolated internal-only `discovery_qa` and synthetic identities. Coverage includes undated preservation/commit, replay protection, conflict rollback, advisory-lock exclusion, metadata drift, NOWAIT row lock, external-ID writer race, process-death rollback/lock release. Production access false; QA container/network/storage cleaned up. Synthetic QA writes were isolated from production.
- **197 existing Docker/queue/window/capture/monitoring/coordination tests passed**.
- **32 new 90-minute-plan tests passed**. The local policy now rejects total maintenance allowance below 90 minutes, naive clocks, unsafe startup margins, insufficient monitoring/rollback budgets, missing authorization/hold, unverified baseline/health, incomplete/nonzero idle inventories, late starts and automatic fallback. The first local test run exposed validation ordering for naive datetimes; it was corrected before qualification and the failed output retained. No production gate was bypassed.

Corrected Docker guards normalize mount/bind ordering while preserving every source/destination/type/mode/read-only/driver/propagation/security attribute and duplicates. Genuine configuration differences still fail. Docker process checks use supported `-eo pid,args`, corroborated by live Celery consumers/registrations. Deployment phase tests preserve final idle/backlog/drift checks after timing alignment, actual Redis priority separators and startup grace measured from replacement rather than delayed monitor start.

Cloudflare-aware tests preserve immediate rollback for confirmed critical worker/registration/restart failures, repeated-origin-failure rollback, bounded retries for isolated public faults with healthy origins, 403/1010 separation from origin health, durable sanitized diagnostics, conservative persistent-failure rollback and one-time rollback behavior. No production rollback was executed.

## Public/origin and database checks

Actual integrated preflight observation returned **HTTP 200 on all five probes**: public homepage, public Tamil homepage API, internal Nginx static homepage, internal Nginx-proxied homepage API and direct FastAPI homepage API. One paired round; no retries/failures. Sanitized statuses, timestamps, redirects, headers/Ray IDs, durations and process exits are retained in `availability-readiness.jsonl` and `availability-summary.json`.

The approved monitoring policy still requires at least **600 continuous healthy seconds** after a future installation, with the clock reset after a recovered availability fault, successful normal enrichment observation, and up to **1800 seconds** total qualification allowance. This assessment qualifies the current restored worker and tooling; it is **not live candidate deployment monitoring**.

Production database `ott_tracker` remains at schema `c13a2026dream`. Checks used enforced `REPEATABLE READ READ ONLY`, statement timeout and rollback. New discovery/manual audit states zero; Texla/IMDb preserved and Tamil SELECT search returned 47999; OTT count 37291. Protected table fingerprints were captured. No production SQL write/migration was initiated. Normal scheduled changes continued; no entire-database freeze/immutability claim is made.

Full movie/Dream Cast snapshot, nonempty rate-limited HTTP search, Reader catalogue/authenticated Instagram and gameplay flows were not exercised because they can write production state. Homepage health endpoints were previously source-audited read-only; existing feature regression coverage and unchanged images remain the preservation basis. Physical-device/authenticated full-flow coverage was not recertified.

## New agreed maintenance period — October 19 only

**Recommended primary: 01:55–03:25 SGT, exactly 90 minutes.**

- **Begin the full operation at 01:55; latest safe whole-operation start 02:00.**
- Preflight/requalification allowance **10 minutes**; complete by **02:10**.
- Final coordination, fresh images/configuration/drift, paired health and queue checks **02:10–02:12**.
- Worker replacement admission **02:12:00–02:12:45**. This narrow mutation slot is separate from the full preparation allowance.
- Startup grace **150 seconds**; latest initial-health deadline **02:15:15**.
- Next predicted notification dispatch **02:16:27.031696**, about **72 seconds** beyond initial-health cutoff.
- Monitoring: at least **10 continuous healthy minutes**, successful scheduled enrichment, with **30 minutes** reserved for the existing bounded policy and recovery-clock resets.
- Rollback contingency: **20 minutes**, including worker-only restoration, startup and restored-service verification. Worst planned sequence completes around **03:05:15**, leaving about **19 minutes 45 seconds** of additional buffer before 03:25.

Expected technical work is about **1–2 minutes** for static/live preflight and **2–4 minutes** including required isolated test reruns; these are estimates, not a guarantee. The ten-minute preflight budget accommodates ordinary variance. Approval-review/diagnostic delays must not silently extend the 02:10 or 02:12:45 cutoffs. If a required gate/deadline fails, stop without replacement rather than weakening it.

The full 90-minute period is an **exclusive production-release hold**, not a promise of 90 minutes without Celery jobs. Normal five-minute notifications and 15-minute enrichment continue throughout monitoring. Replacement still requires every live task/backlog count zero immediately beforehand. No schedules/queues may be changed to manufacture a quiet period. Emergency safety rollback must not be delayed solely because a planning period expires; escalate/extend coordination if needed.

An alternative 02:10–03:40 period exists in the planning JSON but is **unselected, lacks a confirmed hold and is not authorized**. Never automatically use it after failure or expiry. No October 18 window is reused.

## Next expected scheduled jobs

Forecast refreshed **2026-10-19T01:07:35.819960+08:00**, from the live schedule and retained dispatch phases:

- request-discord-recovery: 2026-10-19T01:11:27.031696+08:00
- request-email-recovery: 2026-10-19T01:11:27.033375+08:00
- metadata-enrichment: 2026-10-19T01:21:16.906744+08:00
- data-health: 2026-10-19T01:21:16.910009+08:00
- imdb-rating-refresh: 2026-10-19T01:36:16.895227+08:00
- image-health: 2026-10-19T01:36:16.896613+08:00
- ott-queue: 2026-10-19T01:36:16.897541+08:00
- tmdb-catalogue-weekly-reconciliation: 2026-10-19T01:36:16.898275+08:00
- image-recovery: 2026-10-19T01:36:16.899789+08:00
- ott-catalogue-audit: 2026-10-19T01:36:16.901280+08:00
- movie-request-maintenance: 2026-10-19T01:36:16.901999+08:00
- ott-research: 2026-10-19T01:36:16.903632+08:00

The 01:36 burst includes the existing `tmdb.catalogue_reconciliation`; its duration/queue state must be checked again and it must not be interrupted. The proposal intentionally starts after that burst. Daily OTT research is due around **03:00**, within the broad maintenance hold; it remains enabled and may run normally during observation/contingency. No guarantee of a task-free rollback instant is made.

Unknown phase remains for `ott-intelligence-weekly`, `ott-gold-set-evaluation` and `cleanup`. Unscheduled work, retries, longer durations or Beat drift can invalidate a forecast. Fresh live idle/ETA/backlog and schedule-margin checks are mandatory before mutation.

## Coordination and rollback readiness

The user **explicitly confirmed** the planning-only exclusive hold **01:55–03:25 SGT** across Codex, Antigravity and human production deployers. Confirmation is retained in `release-hold-confirmation.json`; no earlier hold is assumed, and **this confirmation does not authorize deployment**.

The Games/Chess chat was idle/completed; no competing active production deployment was observed. Sanitized process inventory found only this assessment's read-only Docker diagnostic, not a mutating deployment command. Other project chats were idle/not loaded. No session was messaged, interrupted or changed. Coordination rests on the human confirmation plus available session/process evidence; no global cross-host mutex is installed.

Rollback image and procedure were rendered and verified, not executed: exact rollback digest plus explicit worker Celery command with `docker compose -p indian-ott-tracker -f docker-compose.yml -f <fresh-worker-rollback-override> up -d --no-deps --no-build --pull never worker`. A new authorized run must retain its own baseline, override and command evidence, preserve all guards, and never rearm closed attempts. Frontend/API/beat/PostgreSQL/Redis/Nginx/tunnel remain unchanged. Candidate is installed disabled; no manual consumer, task dispatch or activation is part of release.

## Final disposition

**GO readiness; awaiting separate explicit deployment authorization for the confirmed period.** Exact images and approved Chess baseline verified; all requested tests and read-only observations passed; no compatibility issue found. Current/forecast task state must be refreshed again during the future operation. Do not replace the worker under this assessment.

No production deployment, replacement/restart/build, SQL write/migration, application task dispatch/cancellation, discovery activation, manual consumer, queue/schedule change, Cloudflare modification or Chess change occurred. Only isolated synthetic QA performed test writes. No background deployment, wakeup or automatic retry is armed. The time-limited period is not a background scheduler; an expired authorization cannot be executed retrospectively after suspension/resumption.

Evidence: `ops/worker-readiness-20261019/`, including exact runtime/images/integrity, QA and safety-test logs, live registry/queues/schedules, public/origin diagnostics, read-only DB checks, confirmed hold and 90-minute proposals. Stop after this report.
