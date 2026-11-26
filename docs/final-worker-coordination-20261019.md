# Final discovery-worker coordination and startup-task assessment — October 19, 2026

## Decision

**NO-GO for production release admission. Worker technical qualification PASS. Exclusive coverage of other human/remote/Antigravity deployers and logon/manual startup execution is not established.** Both named session holds remain in force; no hold is released and no deployment is authorized.

Fresh readiness observation: 2026-10-19T01:28:46.410912+08:00. Final fingerprints: 2026-10-19T01:30:04.055547+08:00. All tracked production identities/configuration/mount/network fingerprints still match the reconciled Farmstead baseline.

## Complete observed production baseline

- /indian_ott_api: `sha256:168e63d6de2c9a927c5ce66610ed2202acc9f5e64fa64bf58c9615588d534562`; container `f644f665bb51027bfb82ea34efd18095e63e807eeff065a19fdb45c7f841e3fc`; healthy; restart count 0.
- /indian-ott-tracker-frontend-1: `sha256:919faca08633110fad99e1b7cd651d40e7b1213d1d99cc4f0be7e796c5937e1c`; container `bbaaa4c67df6dc50c3d1271035bd6ebd68bb88ab3f23961ed0826eddec04f9ad`; healthy; restart count 0.
- /indian-ott-tracker-worker-1: `sha256:13cf410886a3c8a2eb4a253aec699e0f3abd8c7ebfafd29704090bc0ee2d97d7`; container `e787345e072bebd0e6b6d6030c0a53bf36b705d260c566274447746b1cce3655`; healthy; restart count 0.
- /indian-ott-tracker-beat-1: `sha256:662f023d5bf5f04dc2625b8900d1411f7c1f973a06ef7c3f7beccd3109f76192`; container `dd05c082e3d83d6e911d64201bfd49c5999c1ed35ee67f35ca16118aef3ea5ec`; healthy; restart count 0.
- /indian_ott_postgres: `sha256:33f923b05f64ca54ac4401c01126a6b92afe839a0aa0a52bc5aeb5cc958e5f20`; container `aa5bc4d0f9178f4880a5d67f91fed38faa34825425e28b3acb1db3e867994a8a`; healthy; restart count 0.
- /indian_ott_redis: `sha256:e7723ff73d963f5cc6d9c4643ea3d989527a402a319239054e9472a7fb9219a2`; container `2ccfdc7d066e688ebf06b6b7494e4cf489121a76ff214cb7e078f4b1634a010f`; healthy; restart count 0.
- /indian_ott_cloudflared: `sha256:51c9cefcb4569df44e1ad403ab1d3d8065aa8e84339bcfc6aee75502e1140339`; container `7f4646a7a5650c7f9d0915f75156e6f88b667dafbf67615daffd0c4b37092632`; running; restart count 0.
- /discord-bot: `sha256:332f522caa92c8d3d7f54c74c531674d31e396d04ad38db61775994def31ccea`; container `22dc19719aaf652a5f1a01584df6b391171c90b67512c3b0ba25996376b11c4c`; running; restart count 0.

Project indian-ott-tracker has seven existing production services. Nginx is inside frontend; Discord is separately tracked. Six healthchecked services are healthy; tunnel/Discord are running without configured health checks. No unexplained drift. Approved Farmstead image 919f… is preserved. Its source/artifact and Chess preservation proof is in docs/farmstead-worker-reconciliation-20261019.md; no Games or frontend source was modified.

## Fresh worker qualification

Production and rollback image: `sha256:13cf410886a3c8a2eb4a253aec699e0f3abd8c7ebfafd29704090bc0ee2d97d7`. Approved candidate: `sha256:80a60d48ec71610c4ee2bfa266b9759638a3a4efaff4309dc5968a4af979ca96`. Both exact immutable images exist. Fresh full /app hashes show only the two approved manual discovery module additions. Base layers, runtime configuration and existing source are preserved. No dependencies, migration or production SQL modification is required.

Existing 57 registrations, queue routing and Beat schedule match the qualified baseline. Only normal celery queue is consumed. OTT_IDENTITY_REPAIR_ENABLED and OTT_MANUAL_DISCOVERY_PILOT_ENABLED remain off; manual task absent and identity correction unscheduled. No dedicated manual queue consumer. Existing legacy discovery/enrichment/reconciliation remains enabled and operational. Recent logs show successful background work and no captured ERROR/CRITICAL/traceback/unregistered signals.

Observed counts: active 0; reserved 0; ETA-scheduled 0; normal queued 0; manual queued 0; unacknowledged hash 0, index 0. These are snapshots, not a promise of future idleness. Every count must be verified again immediately before replacement.

All five paired probes returned HTTP 200: public homepage/Tamil home API, internal Nginx static homepage, Nginx-proxied API and direct FastAPI home API. Sanitized status, headers/redirects/Ray IDs/timing/exits retained. One paired round, no retries/failures. No full movie/Dream Cast/authenticated write-triggering flow was exercised.

Cloudflare-aware policy remains unchanged: immediate critical-worker/registration/restart rollback; repeated-origin failure rollback; bounded public-only retries; 403/1010 does not establish origin failure; persistent public failure/uncertainty conservatively rolls back; no automatic deployment retry. Future deployment must achieve 600 continuous healthy seconds (reset after recovered faults), allow up to 1800 seconds, and observe normal enrichment compatibility. This assessment is not candidate-deployment monitoring.

Rollback image and worker-only deploy/rollback configurations were freshly rendered and compared, not executed. Commands preserve worker command, environment/credentials, user, security, mounts, volumes and networks and all unrelated services. Corrected process inspection uses -eo pid,args; volume order normalization does not discard security attributes.

## Fresh tests

- 387 exact-candidate worker regressions passed; 24 deprecation warnings, 30.33 seconds; network disabled and synthetic SQLite/fake providers.
- 8 PostgreSQL safety checks passed in disposable internal-only synthetic QA; productionAccess=false; test container/network/storage removed.
- 197 existing safety tests passed: 42 diagnostic/configuration/window/HTTP + 56 capture/availability + 54 actual-monitor simulations + 14 final phase/schedule admission + 31 maintenance coordination.
- 32 ninety-minute maintenance tests passed.

No application/checker behavior was changed. Production data was not used as a test-write target. QA database writes were confined to disposable test storage.

## Exact Windows task findings

- Task Scheduler path/name: `\Start Docker Websites`.
- Enabled; state Ready, not Running. User-specific logon trigger for TROUBLEMAKER\anadh, delayed 30 seconds. No calendar trigger or timed next run.
- Executable: C:\WINDOWS\System32\WindowsPowerShell\v1.0\powershell.exe.
- Arguments: `-NoProfile -NonInteractive -WindowStyle Hidden -ExecutionPolicy Bypass -File "C:\Scripts\start-docker-websites.ps1"`.
- Task WorkingDirectory is unset. The script explicitly Push-Location to C:\Users\anadh\Development\indian-ott-tracker before Compose, and later F:\Docker\compose for a separate media stack.
- Task principal anadh, interactive logon, least privilege; MultipleInstances IgnoreNew; StartWhenAvailable true; restart attempts zero; unlimited execution time.
- OTTTracker command: `docker compose --profile tunnel up -d`, without explicit service restriction, --no-recreate, --no-build, --pull never, pinned release override or shared release lock.
- Read-only rendering resolves project indian-ott-tracker and all seven services: api, frontend, worker, beat, postgres, redis, cloudflared. Four application services use build configurations rather than an explicit immutable image in base Compose.
- Genuine risk: Compose may recreate services when its desired configuration/image differs. It could replace explicitly released frontend/worker images with base-project tagged images; missing images may also permit implicit builds. This is capability/risk, not evidence that it ran during this assessment.
- The script also reconciles F:\Docker\compose after OTTTracker and may start Docker Desktop if the engine is unavailable. This is existing recovery behavior and must not be silently disabled.

Last Task Scheduler record: October 16, 07:26:13 SGT; result 2. Retained startup log: execution began 07:26:15, OTTTracker started 07:26:18, API unhealthy caused Compose exit 1 at 07:26:26; media stack completed; wrapper exit 2 at 07:26:35. The log also retains successful September 16/21 and October 1 runs. There is no retained later startup run. Task Scheduler Operational channel is disabled, so detailed event history cannot independently establish every prior execution. No history logging was enabled by this assessment.

## Safe temporary hold proposal — no configuration change

Keep the logon task enabled and unchanged. Obtain the host owner’s explicit commitment to no planned reboot, sign-out/new logon, Docker Desktop restart, task Run action, or manual startup-script invocation during the agreed period. Keep the current session stable. Treat emergency reboot/engine recovery as cancellation of the worker operation: preserve existing automatic recovery, allow the normal startup path, and perform no new worker replacement until startup completes and all images/configurations/queues have been reconciled again. Monitor task LastRunTime, process state, host/engine continuity and production fingerprints during admission/observation. Any new startup execution invalidates the maintenance admission.

This preserves recovery after reboot rather than disabling the task. It is an operational hold, not a technical lock. If that owner commitment and monitoring cannot establish exclusivity, remain NO-GO. A future shared lock or boot-aware mechanism would require separately authorized design/testing/configuration changes; none is installed here. Do not temporarily disable the task without an independently authorized recovery-safe plan.

## Confirmed versus unknown coordination

Confirmed: Add OTTTracker Games section and Reconcile September 2026 OTT Movies explicitly acknowledged holds until the human authorizes release. Completed Farmstead/Chess and pending Games changes, plus Enna Vilai/Medical Miracle approvals/evidence/previews, remain preserved. Both chats were idle at the check; no new production work was requested from them.

Observed: no running docker compose mutation/startup process was established. One broad process heuristic flagged the shell carrying the read-only diagnostic text; that PID had exited on follow-up, so it is not treated as confirmed deployment. Production closing/final fingerprints are unchanged. Repository CI has tests/build on hosted runners and no production deploy step.

Unknown: other human/remote/Antigravity owners and external automation are not attested. Antigravity IDE processes are present; their presence does not prove deployment, and their owners’ production intentions remain unconfirmed. Local task/process snapshots do not provide global exclusivity. A request for host/other-owner coverage is pending in the coordinator chat; lack of an answer is not confirmation.

## New conditional planning option — not an agreed window

**October 19, 03:10–04:40 SGT** is a new 90-minute planning option only. Because coordination blockers remain unresolved, it is not an admitted or agreed maintenance period. Do not execute under it; if deadlines expire, produce a new proposal.

- Target full preparation start 03:10; latest whole-operation start 03:15.
- Preflight deadline 03:25 (10-minute budget). Final image/configuration/drift/idle/paired-health gates through 03:27.
- Replacement slot 03:27:00–03:27:45; never replace with nonzero task/backlog counts.
- Startup grace 150 seconds, cutoff 03:30:15; predicted notification about 03:31:27, approximately 72 seconds margin.
- At least 10 continuous healthy monitoring minutes; reserve up to 30 minutes.
- Rollback allowance 20 minutes; worst budgeted finish 04:20:15, leaving 19m45s buffer.
- Expected ordinary preflight including current QA: 2–4 minutes, budget 10. External delays cannot extend hard admission cutoffs.
- Normal notifications (5-minute) and enrichment/data-health (15-minute) continue. Content-safety daily job around 04:15 is within the broader hold/contingency and must not be disabled.
- No hold confirmation for these exact times has been assumed. Both named session holds persist, but exact new times and other-owner/startup coverage still require acknowledgement. The extra proposal in JSON is unselected, not an automatic fallback.

Current expected jobs from fresh Beat phases:

- request-discord-recovery: 2026-10-19T01:31:27.031825+08:00.
- request-email-recovery: 2026-10-19T01:31:27.033415+08:00.
- imdb-rating-refresh: 2026-10-19T01:36:16.895227+08:00.
- image-health: 2026-10-19T01:36:16.896613+08:00.
- ott-queue: 2026-10-19T01:36:16.897541+08:00.
- tmdb-catalogue-weekly-reconciliation: 2026-10-19T01:36:16.898275+08:00.
- image-recovery: 2026-10-19T01:36:16.899789+08:00.
- ott-catalogue-audit: 2026-10-19T01:36:16.901280+08:00.
- movie-request-maintenance: 2026-10-19T01:36:16.902270+08:00.
- ott-research: 2026-10-19T01:36:16.903709+08:00.
- metadata-enrichment: 2026-10-19T01:36:16.906926+08:00.
- data-health: 2026-10-19T01:36:16.908439+08:00.
- ott-research-daily: 2026-10-19T02:59:59.999517+08:00.
- content-safety: 2026-10-19T04:14:59.999546+08:00.
- imdb-id-recovery: 2026-10-19T05:36:16.890039+08:00.

Unknown phases remain ott-intelligence-weekly, ott-gold-set-evaluation and cleanup. Reconciliation bursts, retries, ad hoc jobs or long tasks can invalidate this option. No existing task will be interrupted to manufacture idleness.

## Required conditions before any deployment

1. Explicit host/other-human/remote/Antigravity owner coverage, including startup-task operational safeguards, and a newly agreed unexpired maintenance period.
2. Both held sessions acknowledge the chosen exact period; do not lift their existing holds.
3. Separate explicit worker-only deployment authorization identifying approved candidate and rollback.
4. Fresh exact baseline/queue/flag/registry/schedule/paired-health/rollback gates within deadlines, no competing process or startup event, all relevant counts zero immediately before replacement.
5. One controlled attempt, worker only, no discovery activation/dispatch, no new manual consumer, no migration or metadata write; preserve other services.

Hold release procedure: on deployment completion, rollback or cancellation, record final health/images and outstanding work. Holds do not expire automatically and are not lifted by this report. Only after explicit human release authorization, notify each named session, retain acknowledgements and require each pending operation to revalidate production before resuming. Emergency/conflicting action must be declared immediately; no cancellation or failure silently releases holds.

## Final status

NO-GO pending exclusive coverage and an agreed maintenance window. All requested technical checks/tests passed. No deployment/restart/rebuild/container replacement, production SQL write/migration, task dispatch/revocation, queue/schedule change, discovery activation, Task Scheduler modification, Cloudflare change or hold release occurred. Isolated synthetic QA was the only test-write target. Evidence: ops/final-worker-coordination-20261019/. Stop and await separate authorization.

## Subsequent direct human coordination confirmation

Recorded 2026-10-19T12:07:11.601260+08:00. The human explicitly confirmed all other human, Antigravity and remote deployers are covered and there are no planned reboot, new-logon or manual startup-script events. This supersedes the pending owner-coverage blocker above; it is human attestation, not a global technical mutex. Unexpected reboot still cancels release admission, preserves existing automatic recovery and requires fresh reconciliation.

Disposition: technical readiness and owner coverage satisfied on the retained evidence; awaiting agreement to exact unexpired maintenance times and separate explicit deployment authorization. The conditional 03:10–04:40 proposal has not been accepted by this answer. No new production inspection or mutation was performed to record this confirmation. Both existing session holds remain in force; Task Scheduler remains unchanged. All time-sensitive production gates must be refreshed before any authorized deployment.

Clock verification on receipt: **October 19, 12:07:11 SGT**. The conditional 03:10–04:40 period has expired and cannot be used. Current disposition: owner coordination confirmed; fresh production readiness and a new future window are required before separate deployment authorization. Earlier technical observations are historical, not a fresh release admission.
