# Farmstead reconciliation and final release coordination — October 19, 2026

## Disposition

**Farmstead reconciliation PASS; worker technical readiness PASS; overall release admission NO-GO pending a newly agreed window and coverage of other deployers/startup automation.** No worker deployment or production modification is authorized by this report. The user message ended mid-item in Phase 3; only visible read-only scope was performed.

Fresh production assessment: 2026-10-19T01:25:16.077705+08:00. Earlier proposed windows remain retired and are not reused. Neither hold is lifted.

## Farmstead provenance and preservation

Frontend `sha256:919faca08633110fad99e1b7cd651d40e7b1213d1d99cc4f0be7e796c5937e1c`, container `bbaaa4c67df6dc50c3d1271035bd6ebd68bb88ab3f23961ed0826eddec04f9ad`. Container started 2026-10-19 01:16:50.524 SGT; image created 01:14:54.259 SGT. This is the completed authorized Farmstead release, not unexplained drift.

Independently verified 265 frozen source/build inputs and all 269 running static files against release evidence. Only runtime source difference from the approved completed Chess release is FarmBuild.jsx useState(false) -> useState(true); FarmBuild.test.jsx adds entry/switch regressions. All other source/public/package/build inputs are identical. The image preserves base layers and the entire image runtime Config. Nginx raw bytes still hash to `2b0f3c484c1cf14acd249962c5f7901c9cfc3a83f4933886892da40e86a7b8c4`. No frontend mounts.

An initial local Nginx comparison failed because subprocess text mode normalized CRLF; raw-byte comparison passed. This was a diagnostic encoding issue, not a configuration alteration. No production file was changed.

Provenance is frozen-source manifest -> build evidence -> immutable image -> exact live file hashes. The image has no Git revision label; do not assign a Git commit to the release without additional evidence. Existing release report records 1,117 frontend tests and Chromium/WebKit responsive/edition-switch checks; those are retained release evidence, not tests rerun in this assessment.

Chess animations/history and homepage, Games, Reader’s Corner, Dream Cast and Instagram compatibility are supported by identical frontend modules, unchanged API/worker/beat source/images, preserved Nginx and the exact approved artifact. Fresh public homepage/Tamil API and independent origin probes pass. No authenticated/full Dream Cast/movie detail/Instagram or gameplay mutation flow was exercised; end-to-end feature behavior is not newly recertified. No database writes were triggered intentionally.

## Fresh accepted production baseline

- /indian_ott_api: `sha256:168e63d6de2c9a927c5ce66610ed2202acc9f5e64fa64bf58c9615588d534562`; container `f644f665bb51027bfb82ea34efd18095e63e807eeff065a19fdb45c7f841e3fc`; healthy; restarts 0.
- /indian-ott-tracker-frontend-1: `sha256:919faca08633110fad99e1b7cd651d40e7b1213d1d99cc4f0be7e796c5937e1c`; container `bbaaa4c67df6dc50c3d1271035bd6ebd68bb88ab3f23961ed0826eddec04f9ad`; healthy; restarts 0.
- /indian-ott-tracker-worker-1: `sha256:13cf410886a3c8a2eb4a253aec699e0f3abd8c7ebfafd29704090bc0ee2d97d7`; container `e787345e072bebd0e6b6d6030c0a53bf36b705d260c566274447746b1cce3655`; healthy; restarts 0.
- /indian-ott-tracker-beat-1: `sha256:662f023d5bf5f04dc2625b8900d1411f7c1f973a06ef7c3f7beccd3109f76192`; container `dd05c082e3d83d6e911d64201bfd49c5999c1ed35ee67f35ca16118aef3ea5ec`; healthy; restarts 0.
- /indian_ott_postgres: `sha256:33f923b05f64ca54ac4401c01126a6b92afe839a0aa0a52bc5aeb5cc958e5f20`; container `aa5bc4d0f9178f4880a5d67f91fed38faa34825425e28b3acb1db3e867994a8a`; healthy; restarts 0.
- /indian_ott_redis: `sha256:e7723ff73d963f5cc6d9c4643ea3d989527a402a319239054e9472a7fb9219a2`; container `2ccfdc7d066e688ebf06b6b7494e4cf489121a76ff214cb7e078f4b1634a010f`; healthy; restarts 0.
- /indian_ott_cloudflared: `sha256:51c9cefcb4569df44e1ad403ab1d3d8065aa8e84339bcfc6aee75502e1140339`; container `7f4646a7a5650c7f9d0915f75156e6f88b667dafbf67615daffd0c4b37092632`; running; restarts 0.
- /discord-bot: `sha256:332f522caa92c8d3d7f54c74c531674d31e396d04ad38db61775994def31ccea`; container `22dc19719aaf652a5f1a01584df6b391171c90b67512c3b0ba25996376b11c4c`; running; restarts 0.

Seven unrelated tracked service fingerprints match the prior baseline exactly; only the approved frontend replacement was accepted. Baseline is stored locally in runtime-baseline.json and full opening/closing checks agree. Existing drift guards remain intact; future changes require investigation and explicit reconciliation. Nothing in production was updated to establish this local baseline.

## Worker technical readiness

Production/rollback `sha256:13cf410886a3c8a2eb4a253aec699e0f3abd8c7ebfafd29704090bc0ee2d97d7`; approved candidate `sha256:80a60d48ec71610c4ee2bfa266b9759638a3a4efaff4309dc5968a4af979ca96`. Both exact images exist. Full /app comparison confirms only the two approved manual discovery module additions, preserved base layers/runtime settings, no dependencies/migrations required. Rendered worker-only deploy/rollback procedures preserve credentials/environment, command, mounts, security and networks. No command was executed to replace a service.

Task snapshot: active 0, reserved 0, ETA-scheduled 0, normal queue 0, manual queue 0, unacknowledged hash/index 0/0. Zero is observational, not a future guarantee.

57 existing tasks registered, normal celery routing and Beat schedule match the previous qualified baseline. No dedicated manual queue consumer. OTT_IDENTITY_REPAIR_ENABLED and OTT_MANUAL_DISCOVERY_PILOT_ENABLED off; manual task absent and identity correction unscheduled. Legacy date-based discovery/enrichment/reconciliation continues normally. Recent logs show successful background jobs and no captured ERROR/CRITICAL/traceback/unregistered signals.

Five public/internal checks returned HTTP 200 with no retries: public homepage, public Tamil home API, internal Nginx homepage, Nginx-proxied API and direct FastAPI home API. Sanitized diagnostic records retained. Cloudflare-aware conservative monitoring/rollback policy is unchanged.

The previous fresh assessment earlier this date passed 387 exact-candidate regressions, eight isolated PostgreSQL safety checks, 197 existing safety tests and 32 maintenance tests. Those are inherited, timestamped evidence in ops/worker-readiness-refresh-20261019; not rerun or misrepresented as new results here. No code/candidate changed in this reconciliation. A separately authorized deployment must meet its specified requalification requirements.

## Coordination evidence and blockers

Both explicitly authorized sessions confirmed holds until the human explicitly lifts them. Games/Farmstead/Chess completed releases and pending changes are preserved. Enna Vilai and Medical Miracle operations remain parked; approvals, evidence and prepared changes remain valid. Both chats were idle at this assessment. No active mutating Docker command was observed in the sanitized local process inventory; only this read-only diagnostic was present.

Repository GitHub CI runs hosted tests/build only; no production deploy step was found. However Windows task Start Docker Websites is enabled on logon, state Ready, no timed next run; its script invokes OTTTracker docker compose up -d with tunnel profile. It is a possible service-reconciliation path after logon/startup, and was neither executed nor changed. No global cross-host release mutex exists. Human, Antigravity, remote deployer and externally configured automation coverage is not proven.

Before selecting/admitting a new window, obtain owner confirmation covering other deployers and avoiding logon/reboot/manual startup-script execution during the hold. Do not disable automation or modify configuration under this read-only scope. Fresh exact fingerprints must still be checked immediately before any future replacement.

## Hold release procedure

1. Coordinator records a newly agreed 90-minute SGT period, latest start and deadlines; obtains acknowledgement of those times from both held sessions and all other production owners. No historical period is valid.
2. Obtain separate explicit worker-only deployment authorization; rerun required safety gates. Until then, no deployment, task dispatch, discovery activation or production metadata correction.
3. On completion, rollback or cancellation, record final images/health, remaining operations and whether any release action remains active. A rollback/completion/expiry does not automatically lift either hold.
4. Only after explicit human authorization, send the release-of-hold notice to both named chats and retain acknowledgements. Pending operations remain preserved and must revalidate current production state before resuming; releasing a hold does not broaden their approvals.
5. Any emergency/conflict must be declared immediately and coordinated before action; do not interfere with sessions or modify schedules to create idleness.

## Restrictions and next step

No production deployment/build/restart/replacement, SQL write/migration, task dispatch/cancellation, queue/schedule change, discovery activation, Cloudflare change or hold release occurred. Local evidence files only were created. Celery inspection uses transient control/reply messages, not application task dispatch.

Next: confirm other-deployer/startup coverage and provide any omitted remainder of the request before final scheduling/qualification. Worker deployment remains unauthorized. Evidence directory: ops/farmstead-worker-reconciliation-20261019/.
