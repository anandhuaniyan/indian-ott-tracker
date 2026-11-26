# Coordinated maintenance readiness — 18 October 2026

## Decision

**NO-GO for deployment pending reconciliation and acceptance of a newer frontend release.** A full-duration maintenance proposal and local-only coordination policy are prepared; neither schedules or authorizes deployment. No production replacement, restart, rebuild, database write/migration, task dispatch/cancellation, discovery activation, queue/schedule or Cloudflare change occurred.

First Singapore clock check: **20:50:23 SGT**. Task/health observations: **2026-10-18T20:52:31.824312+08:00**. Final runtime inspection: **20:55:10 SGT**. These are point-in-time observations, not a reserved idle period.

## Current production baseline and blocking drift

Observed images:

- indian_ott_api: `sha256:168e63d6de2c9a927c5ce66610ed2202acc9f5e64fa64bf58c9615588d534562`
- indian-ott-tracker-frontend-1: `sha256:472460cf10d1cc8cd4a3ac4a59ee7245ec08f0bc7a2a2b547b997d101e08bbc5`
- indian-ott-tracker-worker-1: `sha256:13cf410886a3c8a2eb4a253aec699e0f3abd8c7ebfafd29704090bc0ee2d97d7`
- indian-ott-tracker-beat-1: `sha256:662f023d5bf5f04dc2625b8900d1411f7c1f973a06ef7c3f7beccd3109f76192`
- indian_ott_postgres: `sha256:33f923b05f64ca54ac4401c01126a6b92afe839a0aa0a52bc5aeb5cc958e5f20`
- indian_ott_redis: `sha256:e7723ff73d963f5cc6d9c4643ea3d989527a402a319239054e9472a7fb9219a2`
- indian_ott_cloudflared: `sha256:51c9cefcb4569df44e1ad403ab1d3d8065aa8e84339bcfc6aee75502e1140339`
- discord-bot: `sha256:332f522caa92c8d3d7f54c74c531674d31e396d04ad38db61775994def31ccea`

Frontend container is `616127c67215cfc318b031ed32fceccd5d5d9cbf6e945d4c1b82d8091343c536`, started **20:12:48.113863970 SGT**. It differs from the accepted premium/history frontend `sha256:e103f1427b2042a690baa92a0da0a558755f967d7a231e2f105412906eacdc78` and its container/fingerprint. The strict readiness script failed immediately at that drift gate. It was **not bypassed**, and no accepted baseline was overwritten.

Available deployment evidence and the completed **“Add OTTTracker Games section”** chat identify the replacement as its separately approved Chess movement-animation fix, begun **20:12:47.539 SGT**. That release reports 84 Chess tests, 1,115 frontend tests, Chromium/WebKit live-asset fixture qualification and a successful approximately 195-second observation after retained public-transport failures. Those are the other release's reported results, not independently rerun qualification here. The earlier premium report's “local animation fix not deployed” limitation is therefore superseded by this later release record; this assessment has not independently requalified all its image contents.

This replacement occurred **before** the user hold confirmation was received at approximately 20:30; it does not establish that the confirmed hold was violated. Full current-image comparison/provenance acceptance remains the blocking gate. Historical Git provenance remains unknown.

Other seven tracked runtime records match the prior baseline. All eight observed runtime records remained stable through final inspection, health-checked services were healthy, others running, restart counts zero. `runtime-final-observed.json` is the **observed**, not newly approved, baseline. `drift.json` retains the exact failed comparison.

## Independent read-only observations after drift failure

The failed readiness script was not rerun with a different expected image. A separate observer collected diagnostic facts while explicitly retaining `driftGateFailed: true` and `deploymentAllowed: false`:

- Active **0**, reserved **0**, ETA-scheduled **0** for the expected worker.
- Normal queue **0**, manual queue **0**, Redis unacknowledged hash **0**, index **0**, including priority buckets.
- Only normal `celery` consumed; dedicated manual queue has no consumer.
- Both new discovery flags false, manual task absent, identity correction unscheduled. Registry remains 57 entries (48 application and nine built-ins), schedule hash `3d4fab1097816242c06da011cfe6f28f0f557a8b7db5013da7fe6791a7a94aaf`.
- Current worker/rollback `sha256:13cf410886a3c8a2eb4a253aec699e0f3abd8c7ebfafd29704090bc0ee2d97d7` and approved candidate `sha256:80a60d48ec71610c4ee2bfa266b9759638a3a4efaff4309dc5968a4af979ca96` exist by exact image ID. No rebuild, pull or retag occurred.
- All five Cloudflare-aware public/direct-origin probes passed in one round without retries. Sanitized headers/Ray IDs/timing/status/process exits are retained in `availability-observation.jsonl`.
- Recent logs had 0 captured error signals and successful normal enrichment/notification work. Legacy `movies.discovery` also ran normally; disabling the **new correction/manual paths** does not disable pre-existing catalogue schedules.

Celery inspection exchanges transient broker control/reply traffic, not application task dispatch. The observer did not issue SQL writes or invoke risky movie/Dream Cast/Reader/authenticated flows. Database schema/protected-state and rendered configuration/image-content verification were not freshly completed by the failed full preflight; earlier successful results are historical, not replacement clearance.

## Coordination status

The Games chat was **idle/completed** at inspection; its latest production action was the animation release above. No other session was messaged, interrupted or modified. Sanitized local process inventory found no matching Docker CLI/Compose/buildx, Antigravity.exe or Code.exe processes at inspection. This cannot exclude remote operators, differently named scripts, or a new session starting later.

For a future attempt, the release owner should confirm in the **same authorization** an exclusive release hold covering the entire named maintenance period, all Codex/Antigravity/human deployers, and any verification/rollback extension. Keep local development allowed but forbid unrelated production releases during the hold. Collect acknowledgements before beginning the timed operation; do not wait for an extra mid-slot confirmation. No cross-chat messaging is authorized by this report, and no new indefinite hold is assumed.

Accept the newly reconciled image explicitly, use an immutable candidate, verify full fingerprints before and after preflight and immediately before mutation, and stop on any difference. Local process snapshots supplement, rather than replace, human coordination. A failed guard must never be converted into a baseline update merely to pass.

## Full maintenance proposal — not an 80-minute idle promise

**Primary planning-only maintenance/hold: October 18, 21:55–23:15 SGT.**

- Target beginning of complete operation: **21:55**. **Latest safe whole-operation start: 22:00**.
- Full preflight and required isolated requalification budget: **10 minutes**, deadline **22:10**.
- Final paired health, coordination, image/configuration/drift and live queue/task/backlog checks: **22:10–22:12**.
- Worker replacement admission: **22:12:00–22:12:45**. This is the mutation slot, not the time available for all preflight work.
- Startup grace: **150 seconds**, latest initial-health deadline **22:15:15**.
- Next predicted normal notification dispatch: **22:16:27.030639**, about **72 seconds** beyond that health deadline.
- Required continuous healthy monitoring: **at least 10 minutes**; allow **up to 30 minutes** for the existing bounded monitoring policy, normal scheduled enrichment and recovered-clock resets. Do not count unhealthy/transient-fault periods toward ten healthy minutes.
- Rollback contingency: **20 minutes**, including worker-only replacement, startup and restored-worker verification. The worst planned sequence ends around **23:05:15**, leaving roughly ten minutes before the hold ends.

Expected technical preflight is approximately **1–2 minutes** for static/live checks, or approximately **2–4 minutes** with the unchanged image's 387 regression and eight isolated PG checks repeated. The preceding successful static run's recorded first Docker command to completion was about **40.5 seconds**. These are estimates, not SLAs: request timeouts, QA host load and approval review can exceed them. The ten-minute budget is an admission bound; if preparation cannot finish by 22:10, **stop before replacement** rather than extending the mutation cutoff. Obtain deployment authorization/hold acknowledgements ahead of 21:55, not while the slot is running.

**Fallback planning only:** maintenance **22:10–23:30 SGT**, latest whole-operation start **22:15**, preflight deadline **22:25**, replacement **22:27–22:27:45**, startup deadline **22:30:15**, next predicted notification **22:31:27.030639**. It must be selected explicitly before an attempt, with a new complete hold and fresh evidence. Never advance automatically to it after failed preflight, replacement or rollback.

The full maintenance period is a **release-coordination hold**, not a task-free window. Existing five-minute notifications and 15-minute enrichment continue unchanged during monitoring. The replacement itself still requires every active/reserved/ETA/queued/unacknowledged count to be zero, all drift/security/health gates passed and adequate next-job margin. No schedule is paused or altered to manufacture a long quiet period. Emergency rollback must not be blocked merely because a planning period expires; escalate/extend the release hold and preserve the already authorized safety rollback path.

All times are forecast-only pending reconciliation and explicit authorization. If these proposals expire before that, regenerate them rather than recycling the dates.

## Next expected jobs

Forecast generated **2026-10-18T20:54:41.849055+08:00** from current Beat definitions and retained dispatch phases:

- request-discord-recovery: 2026-10-18T20:56:27.030639+08:00
- request-email-recovery: 2026-10-18T20:56:27.032334+08:00
- movie-request-maintenance: 2026-10-18T21:06:16.901641+08:00
- ott-research: 2026-10-18T21:06:16.903289+08:00
- metadata-enrichment: 2026-10-18T21:06:16.906365+08:00
- data-health: 2026-10-18T21:06:16.907754+08:00
- image-recovery: 2026-10-18T21:36:16.899747+08:00
- ott-catalogue-audit: 2026-10-18T21:36:16.900827+08:00

Normal notifications repeat every five minutes; enrichment/data-health every fifteen. Unknown retained phase remains for `ott-intelligence-weekly`, `ott-gold-set-evaluation`, and `cleanup`. Ad-hoc tasks, retries and scheduler drift prevent a guaranteed reservation. Refresh schedules and all task counts before selecting a slot; no stale observation is a promise of later idleness.

## Local-only tooling improvement and tests

New `release_window.py` separates **preflight admission** from **replacement admission**. It budgets complete preparation before the mutation slot and verifies timezone-aware ordering, startup margin, at least ten healthy minutes, 30-minute monitoring allowance, 20-minute rollback allowance and an explicit full-period release hold. Replacement requires exact complete zero-count evidence, verified baseline and paired health. It rejects missing/expired/short holds, unverified drift, unknown phases, late starts and automatic fallback. No Docker/network/database operation exists in this policy module.

This helper is a tested **local proposal**, not integrated into or used to rearm the closed deployment runners. Future preparation must bind an explicitly authorized plan to the actual new runner and test that integration before replacement. Existing corrected mount/process/queue guards and Cloudflare-aware policy are unchanged. The helper must not gate emergency rollback.

**183 local tests passed:** 31 new maintenance-policy tests plus all 152 existing corrected guard/window/capture/actual-monitor tests. Monitoring coverage retains immediate critical-worker rollback, repeated-origin rollback, bounded transient-public retries, 403/1010 separation, missing-evidence failure and one-time conservative rollback. No production rollback was exercised. The 387 worker and eight isolated PG tests were not rerun during this strictly read-only assessment; the prior successful logs remain retained and required freshness rules still apply to a future attempt.

## Next action and limitations

Reconcile/accept the animation frontend image and its exact code/configuration differences before treating the observed runtime as an approved baseline. Then obtain explicit worker deployment authorization plus the full-period coordination hold ahead of the named operation start. Fresh complete preflight must pass; no attempt is scheduled here. Current drift gate remains **FAILED / NO-GO**, despite healthy independent diagnostics and a usable planning model.

No production deployment, restart, database write, migration, application task dispatch/cancellation, discovery activation, queue/schedule modification or Cloudflare change occurred. Stop after this preparation and report.
