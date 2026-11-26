# Final Chess reconciliation and discovery-worker readiness — 18 October 2026

## Result

**GO for a future explicitly authorized worker-only deployment, subject to fresh final gates and an exclusive release hold. No production deployment is authorized by this preparation or was performed.** The completed Chess animation/history release is verified and reconciled into the approved local production baseline. It is not unexplained drift. Future changes still fail strict drift checks.

Initial clock: **21:15:11 SGT**. Worker/queue/health snapshot: **2026-10-18T21:17:19.500270+08:00**. Final full runtime fingerprints: **21:18:47.934247 SGT**. All times below are Singapore time, UTC+08.

## 1. Completed Chess release confirmed

Approved/running frontend: `sha256:472460cf10d1cc8cd4a3ac4a59ee7245ec08f0bc7a2a2b547b997d101e08bbc5`; container `616127c67215cfc318b031ed32fceccd5d5d9cbf6e945d4c1b82d8091343c536`.

Image creation: **20:08:19.236500696**. Retained frontend-only deployment command: **20:12:47.539**. Docker start: **20:12:48.113863970**. The separate approved Games release used the existing Compose project and changed only frontend, with no dependency recreation, build or pull in its deployment command. Its frozen-source/build/test/image evidence is in `ops/chess-movement-release-20261018/`.

Independent reconstruction of the old/new existing images confirms:

- All previous base layers remain; runtime image configuration, Nginx and non-static filesystem contents are identical.
- All **225 running static files** match the exact image and retained image-proof manifest.
- Of the 50 active graph assets, **48 are identical after asset-reference normalization**. Only the Chess chunk (`Chess-CCD_gU-h.js`) and Chess-containing shared CSS (`index-DUCvQGcK.css`) differ. Main entry, Public/homepage, Search, Games, other game chunks, Dream Cast, Reader's Corner and Instagram logic are preserved after reference normalization.
- Old static assets remain available for cached clients: 179 old non-index files retained, index rewritten and 45 files added.
- Nginx SHA-256 remains `2b0f3c484c1cf14acd249962c5f7901c9cfc3a83f4933886892da40e86a7b8c4`.

The source change is display-only artwork movement sequencing (`ChessMotion` and Chess rendering/CSS), preserving premium pieces, authoritative match state, protocol/rules/ratings, history and reduced motion. The completed release's receipts show **23 intermediate-animation cases per Chromium/WebKit engine**, zero unexpected errors, history/incoming-move read-only checks and public payload-hash verification. Those receipts are bound to the image whose current running hashes match; they are reviewed release evidence, not fresh live gameplay dispatched by this assessment. The release's exact frozen-source full suite recorded **1,115 passes**, plus 84 focused Chess passes. Earlier transport/fixture attempts remain documented rather than relabeled successful.

The previously reported premium-image animation limitation is superseded by this verified motion release. No Chess source, image, assets or service was changed here, and no live production match/score/notification was created to test it. Physical phones/assistive technology and production rating finalization were not recertified.

Source provenance is verifiable through the frozen source, build and immutable artifact chain. Images still lack a Git revision label; full historical production Git provenance remains unknown. Local HEAD is not substituted for the deployed source revision. The bounded Docker historical event query returned no retained events, which cannot independently establish an operator or full timeline.

## 2. New approved production baseline

The user explicitly approved the exact frontend image and authorized verified reconciliation. After all integrity checks passed, it was recorded in `runtime-baseline.json` and `baseline-acceptance.json` in this new evidence directory. This is an approved local baseline, not merely an unaccepted drift snapshot. Old reports/closed attempts were preserved. No drift guard was disabled or any unexplained difference ignored.

- indian_ott_api: `sha256:168e63d6de2c9a927c5ce66610ed2202acc9f5e64fa64bf58c9615588d534562`
- indian-ott-tracker-frontend-1: `sha256:472460cf10d1cc8cd4a3ac4a59ee7245ec08f0bc7a2a2b547b997d101e08bbc5`
- indian-ott-tracker-worker-1: `sha256:13cf410886a3c8a2eb4a253aec699e0f3abd8c7ebfafd29704090bc0ee2d97d7`
- indian-ott-tracker-beat-1: `sha256:662f023d5bf5f04dc2625b8900d1411f7c1f973a06ef7c3f7beccd3109f76192`
- indian_ott_postgres: `sha256:33f923b05f64ca54ac4401c01126a6b92afe839a0aa0a52bc5aeb5cc958e5f20`
- indian_ott_redis: `sha256:e7723ff73d963f5cc6d9c4643ea3d989527a402a319239054e9472a7fb9219a2`
- indian_ott_cloudflared: `sha256:51c9cefcb4569df44e1ad403ab1d3d8065aa8e84339bcfc6aee75502e1140339`
- discord-bot: `sha256:332f522caa92c8d3d7f54c74c531674d31e396d04ad38db61775994def31ccea`

Project: `indian-ott-tracker` for the seven production services; Discord is separately tracked. Nginx is inside frontend. Exactly the explained frontend release differs from the previous approved baseline; all other seven tracked identities/configuration fingerprints are unchanged. Opening, readiness closing and final snapshots match all eight records. Health-checked services are healthy; tunnel/Discord running without health checks; restarts zero.

## 3. Worker compatibility, environment and rollback

Production/rollback: `sha256:13cf410886a3c8a2eb4a253aec699e0f3abd8c7ebfafd29704090bc0ee2d97d7`. Approved candidate: `sha256:80a60d48ec71610c4ee2bfa266b9759638a3a4efaff4309dc5968a4af979ca96`. Both exact immutable IDs are available and unchanged. Fresh complete `/app` hashes show only the two approved additions `app/workers/manual_discovery_pilot.py` and `app/services/manual_discovery_pilot.py`; all existing files and runtime configuration/base layers remain. No dependency, schedule or migration is added.

Rendered deployment/rollback Compose configurations preserve worker command, environment/credentials, user, read-only root, restart policy, mounts and networks, and every unrelated service. Secrets were compared in memory, not exported. The existing candidate inherits all newer API/worker functionality; frontend animation/history introduces no API, worker or database contract requirement. Only worker requires any future release; API/frontend/beat/database/Redis/tunnel do not.

Rollback image and worker-only command structure were verified by rendering, not executed: use the exact rollback digest in a fresh run's override with `docker compose -p indian-ott-tracker -f docker-compose.yml -f <verified-worker-rollback-override> up -d --no-deps --no-build --pull never worker`. The explicit Celery command is retained; the image's default API/migration path cannot be substituted. Actual override proofs are in `rollback-readiness.json`; original verified override is `ops/manual-pilot-authorized-deployment-20261018/rollback-worker.override.yml`. A future authorized run must retain a run-specific command/evidence set and never rearm closed attempt scripts.

## 4. Fresh tests and safety checks

- **387 worker regression tests passed**, 24 warnings, **29.08 seconds**, against the exact approved image. Network disabled; synthetic SQLite/fake providers. Coverage includes allowlists/languages, undated identities, conflicts/duplicates, reconciliation, homepage, Dream Cast, Reader's Corner, Games, Instagram, Chess and v1 behavior.
- **8 PostgreSQL safety checks passed** against disposable internal-only synthetic `discovery_qa`: undated preservation/commit, UUID replay, conflict rollback, advisory lock, metadata drift, NOWAIT row locking, external-ID writer race, process-death rollback/lock release. Production DB was not used; QA container/network/storage were cleaned up.
- **183 guard/monitoring/coordination tests passed**: 152 existing corrected Docker/queue/window/capture/actual-monitor tests plus 31 whole-maintenance admission tests.

Order-independent mount comparison preserves all security-relevant mount attributes and duplicates, while still rejecting genuine source/destination/type/mode/RW/driver/propagation/HostConfig differences. Process inspection uses supported `-eo pid,args` and live consumer/registration evidence. The Cloudflare-aware policy preserves immediate critical-worker rollback, repeated-origin rollback, bounded retries for isolated transient public failures, 403/1010 separation from origin health, conservative rollback for persistent public failure/uncertainty and durable sanitized evidence. Rollback behavior was mocked; no production rollback occurred.

The local phase policy separates preflight admission from replacement admission, budgets preparation/monitoring/rollback, rejects late starts, incomplete idle evidence, unverified drift/health and short/missing holds, and never automatically selects fallback. It contains no production mutation. It is not armed for deployment; a new authorized runner must bind the selected plan and hold while preserving the existing actual safety guards. Never block emergency rollback because a planning period expires.

## 5. Current worker, database and website

Live node `celery@e787345e072b`: **active 0 / reserved 0 / ETA-scheduled 0 / normal queued 0 / manual queued 0 / unacknowledged hash 0 / index 0**. Priority buckets were included. Only queue `celery` consumed; no manual consumer. Registry **57 entries**, 48 application plus nine built-ins; schedule hash `3d4fab1097816242c06da011cfe6f28f0f557a8b7db5013da7fe6791a7a94aaf` unchanged.

Both **new** flags (`OTT_IDENTITY_REPAIR_ENABLED`, `OTT_MANUAL_DISCOVERY_PILOT_ENABLED`) remain off, manual task unregistered and identity repair unscheduled. Existing legacy date-based catalogue discovery and scheduled enrichment remain enabled by design. “Disabled discovery” here does not mean all pre-existing import schedules were switched off.

Recent logs show normal successful enrichment, data-health, notification, reconciliation and legacy discovery work, with no captured ERROR/CRITICAL/unregistered/traceback signal. Normal jobs were neither interrupted nor resubmitted. Celery inspect exchanges transient control/reply traffic, not application task dispatch.

Database `ott_tracker`, schema `c13a2026dream`, checked with enforced `REPEATABLE READ READ ONLY`, statement timeout and rollback. Protected fingerprints and Texla/IMDb identity captured; Tamil SELECT search still returns 47999; new discovery/manual audit states zero; OTT rows 37289. No production write/migration issued. Normal scheduled data changes continue; no global frozen-database claim is made.

All five integrated public/direct-origin homepage probes passed in one round without retries. Sanitized response metadata/Ray IDs/timing/process exits and origin comparisons are retained in `availability-readiness.jsonl`. Live browser homepage loaded `/assets/index-B80mxu8_.js`, rendered actual movie anchors/full dates/IMDb values (29556: 2026-07-30, 8.1), and sampled warning/error logs were empty. Temporary tab closed.

Full movie/Dream Cast snapshot flows, nonempty rate-limited HTTP search, Reader rate-limited catalogue, Instagram OAuth/admin and live gameplay were not invoked because they can write production state. Their preservation is established by unchanged module logic/API image, protected-state checks, relevant regression coverage and retained feature release receipts, not exhaustive new authenticated live workflow execution. No fake metadata/media restoration was used.

## 6. Scheduled work and coordination

Next expected dispatches, projected from current Beat definitions and retained log phases:

- metadata-enrichment: 2026-10-18T21:21:16.906304+08:00
- data-health: 2026-10-18T21:21:16.907768+08:00
- request-discord-recovery: 2026-10-18T21:21:27.030592+08:00
- request-email-recovery: 2026-10-18T21:21:27.032428+08:00
- image-recovery: 2026-10-18T21:36:16.899747+08:00
- ott-catalogue-audit: 2026-10-18T21:36:16.900827+08:00
- movie-request-maintenance: 2026-10-18T21:36:16.901836+08:00
- ott-research: 2026-10-18T21:36:16.903315+08:00

Notification jobs repeat every five minutes; enrichment/data-health every fifteen. Unknown retained phase remains for `ott-intelligence-weekly`, `ott-gold-set-evaluation` and `cleanup`. Ad-hoc tasks, retries and scheduler drift can invalidate forecasts.

The Games chat is idle/completed. Its completed animation release is accounted for; no competing Codex deployment was observed. Local sanitized process inventory found no matching Docker CLI/Compose/buildx, Antigravity.exe or Code.exe release processes at final inspection. This does not enumerate all remote operators or differently named tools. No other chat/process was messaged, interrupted or changed.

For the future authorization, include **one explicit exclusive release hold for the entire selected maintenance period** covering Codex, Antigravity and human frontend/Games/API/infrastructure deployers. Confirm coordination before the full operation begins, not via an extra approval while replacement time is expiring. Local development may continue; unrelated production releases must wait. Repeat full fingerprint checks immediately before replacement and stop on any newly unexpected release. No exclusive future hold is claimed solely from an idle snapshot or an indefinite interpretation of the earlier hold.

## 7. Fresh maintenance proposal — not yet authorized or scheduled

Generated **2026-10-18T21:18:10.889417+08:00**. The previous 21:55–23:15 proposal had not expired at the initial clock, but this new proposal provides more lead time for explicit authorization and preparation; no expired window is reused.

**Primary: October 18, 22:10–23:30 SGT.**

- Begin complete operation at **22:10**; **latest whole-operation start 22:15**.
- Preflight/required requalification budget **10 minutes**, deadline **22:25**.
- Final coordination/drift/queue/image/configuration/paired-health checks **22:25–22:27**.
- Worker replacement admission **22:27:00–22:27:45**.
- Startup grace **150 seconds**, latest initial-health deadline **22:30:15**.
- Next predicted notification dispatch **22:31:27.030592**, approximately **72 seconds** after initial-health cutoff.
- At least **10 continuous healthy minutes** and successful scheduled enrichment observation; allow up to the existing **30-minute monitoring cap**, including recovery-clock resets.
- **20-minute rollback contingency** for worker replacement, startup and restored verification. Worst planned sequence reaches approximately **23:20:15**, leaving nearly ten minutes before maintenance ends.

Estimated technical checks: roughly **1–2 minutes** for static/live preflight and **2–4 minutes** including exact-image/isolated-PG reruns; budget ten minutes rather than treating those estimates as a guarantee. Approval-review or diagnostic timeouts can exceed estimates; if the deadline cannot be met, stop before mutation.

**Fallback planning only: October 18, 22:55 through October 19, 00:15 SGT.** Latest whole-operation start **23:00**; preflight deadline **23:10**; replacement **23:12:00–23:12:45**; startup cutoff **23:15:15**; next predicted notification **23:16:27.030592**. It must be explicitly selected and coordinated before an attempt; never switch automatically after failure or rollback.

The full period is a release hold, not an 80-minute task-free promise. Existing scheduled work continues normally during monitoring. Actual replacement still requires all task/backlog counts zero, sufficient next-job margin and every safety gate passed. No queue or Beat schedule is paused to manufacture idleness. Emergency rollback remains available even if an operation overruns a planning period.

## 8. Final disposition and limits

Chess release reconciled and approved baseline recorded; worker candidate compatible; all requested fresh tests and read-only safety observations passed. **GO for a separately authorized future worker-only deployment**, with the whole-period hold and fresh just-before-replacement checks above. No worker candidate live rollout or ten-minute candidate monitoring has occurred in this preparation.

Remaining limits: historical Git provenance unknown, physical-device/authenticated full-flow coverage not renewed, schedule phases/arrivals uncertain, and no exclusive deployment lock is installed. Source/preparation errors (a local hard-link permission failure followed by normal Docker image export and completion of missing local preparation files) were local-only and did not reflect failed production health; final artifacts/tests passed. Old attempts and failure evidence remain retained.

No production deployment, container replacement/restart, build, database write/migration, application task dispatch/cancellation, discovery activation, manual consumer, schedule/queue change, Cloudflare change or Chess/other feature edit occurred. Stop and await explicit deployment authorization.

Evidence directory: `ops/final-chess-worker-qualification-20261018/`, including accepted baseline, independent image comparison, exact candidate integrity, isolated test outputs, registry/queue/schedule/health evidence, database SELECT checks, maintenance proposals and final runtime.
