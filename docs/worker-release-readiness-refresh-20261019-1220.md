# Final worker release readiness refresh — October 19, 2026, 12:20 SGT

## Recommendation

**GO for readiness under the recorded continuing production holds, subject to a separately authorized future operation and fresh final gates. No deployment has occurred or is authorized by this assessment.** The proposal below is a new planning period, not a scheduled or armed release.

Clock at opening: October 19, 12:20:06 SGT. Latest full production/queue/paired-health checkpoint: 2026-10-19T12:22:44.456347+08:00. No unexpected startup event or production modification was detected. Opening and repeated closing eight-container fingerprints exactly match the reconciled Farmstead baseline.

## Current complete production baseline

- /indian_ott_api: `sha256:168e63d6de2c9a927c5ce66610ed2202acc9f5e64fa64bf58c9615588d534562`; container `f644f665bb51027bfb82ea34efd18095e63e807eeff065a19fdb45c7f841e3fc`; healthy; restart count 0.
- /indian-ott-tracker-frontend-1: `sha256:919faca08633110fad99e1b7cd651d40e7b1213d1d99cc4f0be7e796c5937e1c`; container `bbaaa4c67df6dc50c3d1271035bd6ebd68bb88ab3f23961ed0826eddec04f9ad`; healthy; restart count 0.
- /indian-ott-tracker-worker-1: `sha256:13cf410886a3c8a2eb4a253aec699e0f3abd8c7ebfafd29704090bc0ee2d97d7`; container `e787345e072bebd0e6b6d6030c0a53bf36b705d260c566274447746b1cce3655`; healthy; restart count 0.
- /indian-ott-tracker-beat-1: `sha256:662f023d5bf5f04dc2625b8900d1411f7c1f973a06ef7c3f7beccd3109f76192`; container `dd05c082e3d83d6e911d64201bfd49c5999c1ed35ee67f35ca16118aef3ea5ec`; healthy; restart count 0.
- /indian_ott_postgres: `sha256:33f923b05f64ca54ac4401c01126a6b92afe839a0aa0a52bc5aeb5cc958e5f20`; container `aa5bc4d0f9178f4880a5d67f91fed38faa34825425e28b3acb1db3e867994a8a`; healthy; restart count 0.
- /indian_ott_redis: `sha256:e7723ff73d963f5cc6d9c4643ea3d989527a402a319239054e9472a7fb9219a2`; container `2ccfdc7d066e688ebf06b6b7494e4cf489121a76ff214cb7e078f4b1634a010f`; healthy; restart count 0.
- /indian_ott_cloudflared: `sha256:51c9cefcb4569df44e1ad403ab1d3d8065aa8e84339bcfc6aee75502e1140339`; container `7f4646a7a5650c7f9d0915f75156e6f88b667dafbf67615daffd0c4b37092632`; running; restart count 0.
- /discord-bot: `sha256:332f522caa92c8d3d7f54c74c531674d31e396d04ad38db61775994def31ccea`; container `22dc19719aaf652a5f1a01584df6b391171c90b67512c3b0ba25996376b11c4c`; running; restart count 0.

Approved worker candidate: `sha256:80a60d48ec71610c4ee2bfa266b9759638a3a4efaff4309dc5968a4af979ca96`. Current worker is also the rollback image: `sha256:13cf410886a3c8a2eb4a253aec699e0f3abd8c7ebfafd29704090bc0ee2d97d7`. Both exact images are locally available. The seven-service project remains indian-ott-tracker; Discord is separately tracked. Nginx remains within frontend. Six configured health checks are healthy; tunnel/Discord are running without configured health checks.

Farmstead 919f… is unchanged from the independently reconciled artifact. Existing source/artifact provenance and preservation of completed Chess, Games, Reader’s Corner, Dream Cast, Instagram and homepage remain valid through unchanged exact images/fingerprints. No new full authenticated/gameplay/movie-detail flow was exercised because such flows may write data. No Git provenance beyond the frozen source and immutable image proof is newly claimed.

## Worker, Celery and database readiness

Candidate full /app hashes still contain only the two approved manual discovery module additions; existing source, base layers, runtime config preserved. No new dependencies, schema migration or production SQL write is required. Rendered deployment/rollback overrides preserve environment/credentials, worker command, user/security, mounts/volumes/networks and unrelated services; nothing was applied.

Latest counts: active 0, reserved 0, ETA-scheduled 0, normal queued 0, manual queued 0, unacknowledged hash/index 0/0. All are zero at the checkpoint, not guaranteed for later.

Existing 57 task registrations and normal celery routing match baseline. Dedicated manual queue has no consumer. OTT_IDENTITY_REPAIR_ENABLED and OTT_MANUAL_DISCOVERY_PILOT_ENABLED remain off, manual task absent, identity repair unscheduled. Beat schedule hash remains `3d4fab1097816242c06da011cfe6f28f0f557a8b7db5013da7fe6791a7a94aaf`. Normal legacy discovery, enrichment and reconciliation stay operational; this report does not claim all pre-existing catalogue discovery is disabled. Recent worker logs show normal successful notifications/enrichment/data-health/recovery/audit work.

Fresh PostgreSQL health probe used SET TRANSACTION READ ONLY, a five-second statement timeout, SELECTs, explicit rollback and close. Database ott_tracker, schema c13a2026dream, read_only=on, SELECT 1 passed, primary not in recovery. No production database write/migration was initiated. Background jobs can perform their normal writes.

## Fresh tests and deployment safety

- 387 exact-approved-image regressions passed, 24 deprecation warnings, 29.27 seconds; network disabled and synthetic SQLite/fake providers.
- 8 real PostgreSQL safety checks passed in an isolated disposable internal-only synthetic QA database; productionAccess=false; resources removed.
- 197 existing safety tests passed: 42 Docker/process/volume/window/HTTP, 56 capture/availability, 54 actual-monitor simulations, 14 final phase/schedule guards, 31 maintenance admission.
- 32 ninety-minute maintenance tests passed.

Corrected order-independent mount comparison preserves source, destination, mode, read-only and other security attributes, and rejects true drift. Supported Docker -eo pid,args and live Celery consumers corroborate queue isolation. No checks were relaxed and no production build or test task was launched. Test clocks in legacy unit fixtures are not usable deployment authorization; a new authorized runner must use its newly accepted period, never rearm a closed attempt.

Public homepage, public Tamil homepage API, internal Nginx static root, Nginx-proxied home API and direct FastAPI home API all returned HTTP 200 in repeated paired checks with no retries/failures. Sanitized timestamps/status/redirect/header/Ray-ID/timing/exit evidence is retained. Monitoring retains immediate critical-worker/registration/restart rollback, repeated-origin rollback, bounded public-only retries, separate 403/1010 classification and conservative rollback for persistent public failure/uncertainty. Future installation requires 600 continuous healthy seconds (clock reset after recovery), up to 1800 seconds maximum qualification and normal enrichment observation. This is readiness, not post-deployment monitoring.

## Coordination and unchanged Windows recovery

The two named session holds remain in force until explicit human release. Fresh Games response says no operations active or queued and existing hold active. Fresh September response explicitly confirms October 19 14:10–15:40 SGT; Enna Vilai and Medical Miracle remain parked with evidence/approvals preserved. Local development may continue. The Games session’s attempt to send a fresh window-specific confirmation was blocked by its approval review; its readable response independently reaffirmed the continuing hold. Do not misrepresent that as a newly delivered exact-time HOLD CONFIRMED. The user’s existing direct Games authorization and indefinite hold remain the coverage basis.

Other human, Antigravity, remote and automated owner coverage is the direct human attestation recorded at 12:07 plus the present explicit request declaring coordination complete. No planned reboot/new logon/manual startup-script execution. This is an operational agreement, not a cross-host technical mutex. Available project chats show no competing active deployment; sanitized local process inventory found no mutating Compose command. Running Antigravity IDE processes are not evidence of deployment. A disconnected durable host could not be independently enumerated, so global absence of deployments is not claimed; recorded owner attestation supplies coverage.

Windows task \Start Docker Websites remains enabled, Ready, with unchanged action and startup script. Last execution remains October 16 07:26:13 SGT, result 2; script SHA-256 remains bf0bb8815da3a2a0398bc5adcd564281363a2f9fdbda4ec30d5f944e443410aa. No new run detected at opening/closing. Existing user-logon trigger (30-second delay) and automatic recovery are unchanged. The script can reconcile all seven OTTTracker services with docker compose --profile tunnel up -d, so any unexpected startup event invalidates release admission. Cancel the operation, leave recovery operational and require fresh reconciliation after recovery; do not disable the task or silently resume. Detailed Task Scheduler history remains disabled, so retained last-run/script/container evidence is the verification limit.

## New proposed maintenance window

**October 19, 14:10–15:40 SGT — 90 minutes.** No expired window is reused.

- Target preparation start 14:10; latest safe whole-operation start **14:15**.
- Preflight deadline **14:25** (10-minute budget; ordinary work expected 2–4 minutes). Final coordination/drift/paired-health/idle checks through 14:27.
- Worker replacement admission **14:27:00–14:27:45**; stop if any relevant task/backlog count is nonzero or any other gate fails.
- Startup grace 150 seconds, deadline **14:30:15**. Predicted next notification **14:31:27**, approximately 72 seconds margin.
- At least **10 continuous healthy minutes** monitoring; reserve up to **30 minutes**.
- **20 minutes** rollback contingency; worst planned finish **15:20:15**, leaving 19m45s buffer before 15:40.
- No automatic fallback to the unselected extra JSON proposal. If deadlines cannot be met, stop and obtain a new period/authorization.

The 90-minute period is a production-release hold, not a task-free window. Existing five-minute notifications and 15-minute metadata/data-health jobs continue throughout monitoring. The 13:36 reconciliation burst must complete naturally before admission; normal jobs may also run at 14:36 and beyond. Upcoming IMDb ID work around 15:36 is within the broad hold. Do not interrupt jobs, alter schedules or dispatch tests to manufacture idleness. Expected margin/phase must be refreshed at deployment time.

Next expected jobs from refreshed live schedule/retained Beat phases:

- request-discord-recovery: 2026-10-19T12:26:27.034608+08:00.
- request-email-recovery: 2026-10-19T12:26:27.040753+08:00.
- image-recovery: 2026-10-19T12:36:16.900454+08:00.
- ott-catalogue-audit: 2026-10-19T12:36:16.901528+08:00.
- movie-request-maintenance: 2026-10-19T12:36:16.902594+08:00.
- ott-research: 2026-10-19T12:36:16.904328+08:00.
- metadata-enrichment: 2026-10-19T12:36:16.907615+08:00.
- data-health: 2026-10-19T12:36:16.909377+08:00.
- imdb-rating-refresh: 2026-10-19T13:36:16.895459+08:00.
- image-health: 2026-10-19T13:36:16.896625+08:00.
- ott-queue: 2026-10-19T13:36:16.897587+08:00.
- tmdb-catalogue-weekly-reconciliation: 2026-10-19T13:36:16.899076+08:00.
- imdb-id-recovery: 2026-10-19T15:36:16.890045+08:00.
- trailer-backfill: 2026-10-19T16:14:59.999628+08:00.
- movie-discovery-morning-evening: 2026-10-19T19:59:59.999725+08:00.

Unknown phases remain ott-intelligence-weekly, ott-gold-set-evaluation and cleanup. Retries, new work, Beat drift or longer reconciliation can invalidate forecasts. Existing registrations/schedules are preserved.

## Conditions before release and hold lifting

Separate explicit human worker-only deployment authorization must accept an unexpired window, exact candidate and rollback. Fresh final images/fingerprints/task inventories/flags/queue/schedule margin/public-origin/rollback gates remain mandatory; any unexpected startup/modification stops admission for reconciliation. No migrations, manual consumer, discovery dispatch/activation or metadata repairs belong to the release. Only one authorized attempt; rollback only according to the approved safety policy, no automatic retry.

Completion, cancellation, expiry or rollback does not release the holds. Record final service/images/health and outstanding work, then wait for explicit human authorization to lift each hold. Only then notify both sessions and retain acknowledgements; parked operations must revalidate their original scope/state before resuming. No hold was released in this assessment.

## Final disposition

GO readiness, awaiting separate explicit deployment authorization. No production deployment, replacement, restart, build, SQL write/migration, task dispatch/cancellation, discovery activation, queue/schedule modification, Windows-task change, Cloudflare modification or hold release occurred. Only isolated QA wrote synthetic records. No automatic deployment, timer, wakeup or retry is armed. Evidence: ops/worker-release-readiness-20261019-1220/.
