# Worker status and fresh window — October 19, 2026, 17:13

**NOT DEPLOYED. GO readiness for new-window approval only.**

Clock opening October19 **17:13:20 SGT**; full readiness checkpoint **2026-10-19T17:14:37.026542+08:00**. The prior proposal is retired per explicit human instruction even though the clock does not show its whole period elapsed. No earlier authorization is used.

Running worker remains `sha256:13cf410886a3c8a2eb4a253aec699e0f3abd8c7ebfafd29704090bc0ee2d97d7`, container e787345e072bebd0e6b6d6030c0a53bf36b705d260c566274447746b1cce3655, original start time October18 02:14:47 SGT, healthy, restart0. No authorized replacement is found: local record inventory shows only the earlier15:46 preflight and its closed marker, no installed/success-monitor marker. Previous independent event/status evidence likewise found no replacement. Stable original container confirms candidate is not currently installed.

## Fresh safety checks

All eight image/container/start/restart/configuration/mount/network fingerprints match reconciled Farmstead baseline. Candidate `sha256:80a60d48ec71610c4ee2bfa266b9759638a3a4efaff4309dc5968a4af979ca96` and rollback exact IDs available/unchanged. Full approved two-module source delta/base layers/runtime preservation verified. No rebuild/migration/data change required; worker-only overrides and rollback rendered without application. Complete current baseline:

- /indian_ott_api: `sha256:168e63d6de2c9a927c5ce66610ed2202acc9f5e64fa64bf58c9615588d534562`; healthy; restarts 0
- /indian-ott-tracker-frontend-1: `sha256:919faca08633110fad99e1b7cd651d40e7b1213d1d99cc4f0be7e796c5937e1c`; healthy; restarts 0
- /indian-ott-tracker-worker-1: `sha256:13cf410886a3c8a2eb4a253aec699e0f3abd8c7ebfafd29704090bc0ee2d97d7`; healthy; restarts 0
- /indian-ott-tracker-beat-1: `sha256:662f023d5bf5f04dc2625b8900d1411f7c1f973a06ef7c3f7beccd3109f76192`; healthy; restarts 0
- /indian_ott_postgres: `sha256:33f923b05f64ca54ac4401c01126a6b92afe839a0aa0a52bc5aeb5cc958e5f20`; healthy; restarts 0
- /indian_ott_redis: `sha256:e7723ff73d963f5cc6d9c4643ea3d989527a402a319239054e9472a7fb9219a2`; healthy; restarts 0
- /indian_ott_cloudflared: `sha256:51c9cefcb4569df44e1ad403ab1d3d8065aa8e84339bcfc6aee75502e1140339`; running; restarts 0
- /discord-bot: `sha256:332f522caa92c8d3d7f54c74c531674d31e396d04ad38db61775994def31ccea`; running; restarts 0

Active/reserved/ETA-scheduled all0; normal/manual queues and unacknowledged hash/index0. All real Redis priority buckets0/3/6/9 independently checked. Both new discovery paths disabled; no manual task registration/consumer or identity-correction schedule. Existing57 registrations/routing/Beat schedules unchanged; normal legacy jobs remain enabled. Recent logs show operational scheduled work, no captured error signals.

Five independent public homepage/Tamil API and internal Nginx/static/proxied/direct FastAPI probes returned HTTP200 with no retries/failures. No write-triggering browser flow exercised. No competing mutating Compose command or unexpected startup observed. Windows recovery task/script unchanged, Ready, last run October16 07:26:13. Do not disable it; unexpected startup invalidates admission and requires reconciliation.

Both Games/frontend and September OTT sessions freshly confirmed HOLD CONFIRMED covering **17:25–18:55 SGT**, no active/planned production work (Games also no queued work), no conflict. Completed Farmstead/Chess/pending Games and parked EnnaVilai/MedicalMiracle approvals/evidence preserved. Both indefinite holds remain until human release. Other-owner/no-planned-startup coverage remains recorded direct human attestation plus local evidence, not a global mutex.

## New exact proposal

**TODAY October19, 2026, 17:25–18:55 SGT** — 90minutes.

- Target operation start17:25; latest full-operation start **17:30**.
- Preflight deadline **17:40**; final live gates through17:42.
- Worker replacement admission **17:42:00–17:42:45**.
- Startup/initial health cutoff **17:45:15**; next forecast notification **17:46:31**, about72s margin.
- Minimum **10 continuous healthy minutes**, allowing **30minutes** qualification.
- **20minutes** rollback contingency; worst budgeted finish **18:35:15**, 19m45s buffer.
- Missed start/preflight/mutation deadline means STOP; no automatic fallback or retry.

The17:36 reconciliation/audit batch must finish naturally; recent durations are not a guarantee. All relevant task/backlog counts must be zero immediately before mutation. Normal notifications and enrichment continue during monitoring; unknown Beat phases, retries or longer work may invalidate forecasts. Never interrupt tasks or alter schedules to manufacture idleness. Full schedule forecast retained in maintenance-proposal.json.

Most recent full post-fix qualification at16:04 passed387 regressions,8 isolated PostgreSQL checks,197 safety tests three times,31 guards,8 window,32 maintenance and2 import-isolation tests. Those tests are retained evidence, not newly rerun results of this status refresh. Future authorized operation needs fresh qualified scripts/manifest/scratch and required test gates; the closed operation must not be rearmed.

Preserve Cloudflare-aware independent public/origin capture, immediate critical-worker rollback, repeated-origin/persistent-public conservative rollback, bounded isolated external retries, healthy-clock reset after recovery and no automatic retry. No post-install monitoring occurred because candidate is not deployed.

## Approval required

Explicit human approval of **October19 17:25–18:55 SGT and one worker-only attempt**, subject to fresh final gates, is required before replacement. Prior proposals and approvals are not executable. Do not lift holds or activate discovery.

No deployment/restart/build/container replacement, production SQL write/migration, task dispatch/revocation, discovery/consumer activation, queue/schedule/Cloudflare/Windows-task modification or hold release occurred. Local evidence only; no timer, automatic deployment or retry is armed. Evidence: ops/worker-window-refresh-20261019-1713/.
