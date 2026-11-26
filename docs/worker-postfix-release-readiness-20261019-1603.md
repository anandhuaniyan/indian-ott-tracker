# Post-import-fix worker release readiness — October 19, 2026

## Recommendation

**GO for approval of a new maintenance period; no deployment is authorized by this assessment.** Local import correction and full qualification passed. No production deployment or automatic retry of the closed 15:45 operation occurred. Prior authorizations/proposals are not reused.

Opening clock: October 19 **16:03:36 SGT**. Fresh production/queue/paired-health checkpoint: **2026-10-19T16:04:55.785407+08:00**. Closing exact fingerprints and SELECT-only database health also passed.

## Corrected test and fresh qualification

The availability privacy test loads its intended sibling collect.py by exact resolved path under unique module name otttracker_availability_evidence_collector. Status-count/privacy assertions and added exact-path assertion remain intact; no skips or suppressed assertions. Its hash matches the diagnosed fix. Import-order/cache poisoning regressions passed again.

- **387** exact-candidate worker regressions passed, 24 deprecation warnings, 29.27s.
- **8** PostgreSQL safety checks passed in disposable internal-only synthetic discovery_qa; productionAccess=false; QA container/network/storage removed.
- Complete **197-test** safety suite passed **three fresh runs**.
- Separate **31** guards and **8** exact-window tests passed.
- **32** ninety-minute maintenance tests and **2** import-isolation tests passed.

All seven host test invocations used brand-new UUID scratch directories and exited zero, with no file-lock errors. No systematic failure was observed under this fresh-run model. The historical WinError32 locking owner remains unknown; repeated reuse of an existing fixed basetemp remains a Windows/environmental risk, not an import defect. Future operations must use a new scratch directory and fail closed on any cleanup/creation/qualification error; this assessment does not claim file locks can never recur. No safety failure is silently retried. The prior stopped operation remains closed and its old manifest is not rearmed.

## Current complete production baseline

- /indian_ott_api: `sha256:168e63d6de2c9a927c5ce66610ed2202acc9f5e64fa64bf58c9615588d534562`; container `f644f665bb51027bfb82ea34efd18095e63e807eeff065a19fdb45c7f841e3fc`; healthy; restart count 0.
- /indian-ott-tracker-frontend-1: `sha256:919faca08633110fad99e1b7cd651d40e7b1213d1d99cc4f0be7e796c5937e1c`; container `bbaaa4c67df6dc50c3d1271035bd6ebd68bb88ab3f23961ed0826eddec04f9ad`; healthy; restart count 0.
- /indian-ott-tracker-worker-1: `sha256:13cf410886a3c8a2eb4a253aec699e0f3abd8c7ebfafd29704090bc0ee2d97d7`; container `e787345e072bebd0e6b6d6030c0a53bf36b705d260c566274447746b1cce3655`; healthy; restart count 0.
- /indian-ott-tracker-beat-1: `sha256:662f023d5bf5f04dc2625b8900d1411f7c1f973a06ef7c3f7beccd3109f76192`; container `dd05c082e3d83d6e911d64201bfd49c5999c1ed35ee67f35ca16118aef3ea5ec`; healthy; restart count 0.
- /indian_ott_postgres: `sha256:33f923b05f64ca54ac4401c01126a6b92afe839a0aa0a52bc5aeb5cc958e5f20`; container `aa5bc4d0f9178f4880a5d67f91fed38faa34825425e28b3acb1db3e867994a8a`; healthy; restart count 0.
- /indian_ott_redis: `sha256:e7723ff73d963f5cc6d9c4643ea3d989527a402a319239054e9472a7fb9219a2`; container `2ccfdc7d066e688ebf06b6b7494e4cf489121a76ff214cb7e078f4b1634a010f`; healthy; restart count 0.
- /indian_ott_cloudflared: `sha256:51c9cefcb4569df44e1ad403ab1d3d8065aa8e84339bcfc6aee75502e1140339`; container `7f4646a7a5650c7f9d0915f75156e6f88b667dafbf67615daffd0c4b37092632`; running; restart count 0.
- /discord-bot: `sha256:332f522caa92c8d3d7f54c74c531674d31e396d04ad38db61775994def31ccea`; container `22dc19719aaf652a5f1a01584df6b391171c90b67512c3b0ba25996376b11c4c`; running; restart count 0.

All eight tracked fingerprints match the reconciled Farmstead baseline at opening/closing. Completed Farmstead/Chess and other frontend functionality is preserved by unchanged exact artifact/configuration; no new write-triggering browser flow was exercised. Nginx remains within frontend; no rebuild/redeploy occurred. Six configured health checks healthy; tunnel/Discord running without configured health checks.

Production/rollback worker `sha256:13cf410886a3c8a2eb4a253aec699e0f3abd8c7ebfafd29704090bc0ee2d97d7` and candidate `sha256:80a60d48ec71610c4ee2bfa266b9759638a3a4efaff4309dc5968a4af979ca96` exist and match exact immutable IDs. Fresh full /app delta remains only the approved two manual-discovery module additions, preserving other source/base layers/runtime configuration. No migration/dependency or production metadata write required. Worker-only deploy/rollback overrides render the correct exact images and preserve environment/credentials, command, user/security, mounts/volumes/networks and unrelated services. Nothing was applied.

Database ott_tracker, schema c13a2026dream passed a fresh enforced READ ONLY SELECT probe with timeout and explicit rollback. No production database write/migration occurred. Normal existing background writes were not stopped.

Active/reserved/ETA-scheduled 0/0/0; normal/manual queues zero and unacknowledged hash/index 0/0. Actual Redis priority bucket keys 0/3/6/9 independently checked using correct separators, all zero. Existing 57 registrations/routing/Beat schedule unchanged. Both new discovery paths disabled; manual task absent, identity correction unscheduled and no manual consumer. Legacy scheduled discovery/enrichment continues normally.

Five paired public homepage/Tamil home API and internal Nginx static/proxied API/direct FastAPI checks all HTTP 200 with no retries/failures. Sanitized diagnostic capture retained. Independent public/origin and Cloudflare-aware rollback policies unchanged; no candidate installation/monitoring claimed.

## Coordination and recovery

Both named sessions reconfirmed HOLD CONFIRMED for the entire **October 19 16:10–17:40 SGT** proposal. Games has no active/queued/planned production change; Farmstead/Chess/pending work preserved. September reconciliation has no active/planned production change; Enna Vilai/Medical Miracle remain parked with approvals/evidence. No conflicts reported. Holds remain indefinite until explicit human release.

Other human/Antigravity/remote/automated deployer coverage and no planned reboot/logon/manual startup execution remains the recorded direct human attestation; sanitized fresh local process scan observed no mutating deployment. No global cross-host technical mutex is claimed. Windows recovery task stays enabled/Ready, unchanged script hash, last execution October16 07:26:13 SGT; no unexpected startup observed. Any unexpected startup/change invalidates admission, preserves normal recovery and requires reconciliation.

## Earliest practical new proposal

**TODAY October 19, 2026, 16:10–17:40 SGT (90 minutes)**.

- Target preparation start **16:10**; latest whole-operation start **16:15**.
- Preflight deadline **16:25**, ten-minute budget. Final fresh live gates through 16:27.
- Replacement admission **16:27:00–16:27:45**.
- Startup/initial-health deadline **16:30:15**; next forecast notification **16:31:31**, approximately 72 seconds margin.
- At least **10 continuous healthy minutes**, reserving up to **30 minutes** total qualification.
- **20-minute rollback allowance**; worst budgeted finish **17:20:15**, leaving 19m45s additional buffer.
- If new human approval, full-operation start or gates miss their cutoffs, STOP without replacement. Do not use remaining time to bypass checks or automatically choose another slot.

The known **16:15 trailer-backfill** job occurs during preparation. It must finish naturally and all inventories must be zero immediately before replacement; if still active, STOP. This forecast is not a guarantee of duration. Notifications every5min and enrichment/data-health every15min continue during monitoring. Later16:36/17:36 batches remain enabled. Cron/unknown phases, retries or ad hoc work can invalidate the forecast. Never cancel/pause jobs or alter schedules to manufacture idleness. Full projected interval/cron jobs are in maintenance-proposal.json.

Preserve corrected security-relevant Docker mount/configuration guards and the tested Cloudflare-aware policy: immediate critical-worker rollback; repeated-origin/persistent-public/uncertainty conservative rollback; bounded isolated external retries with paired origins and retained evidence. Ten healthy continuous minutes reset after recovered faults. Normal enrichment compatibility must be observed. No automatic deployment retry.

## Approval and restrictions

Separate explicit human approval of **October19 16:10–17:40 SGT and one worker-only attempt** is required. Fresh final preflight, exact images, disabled flags, no manual consumer, full zero task/backlog inventory, live schedule margin and no competing/startup event remain mandatory. No discovery activation or catalogue repairs are authorized. Do not release either hold automatically.

No production deployment/replacement/restart/build, SQL write/migration, discovery activation/task dispatch, queue/schedule change, Cloudflare change, Windows-task modification or hold release occurred. Only isolated synthetic QA wrote test records. No deployment timer/wakeup/retry is armed. Evidence: ops/worker-postfix-readiness-20261019-1603/.
