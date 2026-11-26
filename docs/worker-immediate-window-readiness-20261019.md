# Immediate worker readiness and earliest practical window — October 19, 2026

## GO readiness; STOP before replacement pending exact-window approval

Verified opening clock: October 19, 14:44:12 SGT. Fresh full readiness snapshot: 2026-10-19T14:44:59.023259+08:00. All requested read-only technical checks passed. Old October 21 authorization must not be used; new human approval is mandatory. No deployment attempt consumed.

**Earliest practical proposal: TODAY October 19, 14:55–16:25 SGT (90 minutes).** This allows human review and complete in-window preflight rather than rushing a mutation before approval. Earlier mutation slots do not provide the ten-minute preparation allowance plus approval lead time.

- Target operation start **14:55**; latest whole-operation start **15:00**.
- Preflight deadline **15:10**; final independent live gates through 15:12.
- Worker replacement admission **15:12:00–15:12:45**.
- Startup/initial health cutoff **15:15:15**; next interval notification projected **15:16:27**, about 72 seconds margin.
- At least **10 continuous healthy monitoring minutes**, up to **30-minute** qualification allowance.
- **20 minutes** rollback contingency. Worst planned finish **16:05:15**, leaving **19m45s** extra before 16:25.
- If approval/start is delayed past 15:00, or preflight cannot pass by 15:10, stop and obtain a new period. No automatic fallback or retry.

## Fresh evidence

Actual production worker/rollback: `sha256:13cf410886a3c8a2eb4a253aec699e0f3abd8c7ebfafd29704090bc0ee2d97d7`. Approved candidate available unchanged: `sha256:80a60d48ec71610c4ee2bfa266b9759638a3a4efaff4309dc5968a4af979ca96`. Farmstead frontend remains `sha256:919faca08633110fad99e1b7cd651d40e7b1213d1d99cc4f0be7e796c5937e1c`. Complete eight-service image/container/config/mount/network fingerprints match the reconciled baseline at opening/closing. No startup-script change or new scheduled-task run detected. Six configured health checks healthy; tunnel/Discord running without configured health checks.

Active/reserved/ETA-scheduled all zero; normal/manual queued all zero; unacknowledged hash/index zero. Actual Redis priority separators chr(6)+chr(22), priorities 0/3/6/9, independently checked. Both discovery flags remain disabled; manual task absent and identity correction unscheduled. No manual consumer. Existing 57 task registrations/routing and schedule hash match baseline; existing legacy jobs remain enabled. Recent normal scheduled work operational; no captured error signals.

All five paired public/internal probes returned HTTP 200 without retries/failures. Sanitized evidence is retained. Full approved candidate /app delta remains only the two modules, base/runtime preserved; no dependency/migration or production SQL modification required. Exact rollback and worker-only rendered configurations remain valid.

Fresh tests: **387 candidate regressions** (24 deprecation warnings), **8 isolated PostgreSQL safety checks**, **197 existing safety tests** (42+56+54+14+31), **32 maintenance-window tests**, all passed. Isolated synthetic QA only; productionAccess=false and disposable resources removed. No production test tasks dispatched.

## Coordination

Both sessions explicitly reconfirmed the entire proposed October 19 14:55–16:25 period:
- Games/frontend: HOLD CONFIRMED, no conflict; no active/queued/planned production modification. Completed Farmstead/Chess and pending work preserved.
- September reconciliation: HOLD CONFIRMED; no active/planned production work. Enna Vilai/Medical Miracle remain parked with approvals/evidence.

Other human/Antigravity/remote/automated owners and no planned reboot/logon/manual-startup events remain covered by recorded direct human attestation, not a global technical mutex. Fresh sanitized process inventory found no mutating Compose activity. Neither hold is released. Unexpected startup/deployment invalidates admission and requires reconciliation; Windows recovery remains enabled and unchanged.

## Schedule and admission limits

Normal notifications continue every five minutes and enrichment/data-health every fifteen minutes. They may run during preflight/monitoring; the broad maintenance hold is not a task-free period. The 15:06 batch must complete naturally before the replacement, and all live relevant inventories must be zero immediately before mutation. Later 15:36 work and 16:15 trailer backfill remain enabled. Daily/weekly cron phases, unknown Beat phases, retries and long jobs must be freshly checked at admission; forecasts do not waive idle checks. Never pause schedules or interrupt tasks to create a window.

Approved Cloudflare-aware policy remains immediate critical-worker rollback, repeated-origin rollback, bounded isolated public retries with independent origins, conservative persistent-public/uncertainty rollback, sanitized diagnostics and no automatic deployment retry. Monitoring requires 600 continuous healthy seconds and resets after recovered faults; normal enrichment compatibility must be observed. No post-installation monitoring has occurred because candidate is not deployed.

## Next authorization

Please explicitly approve **TODAY October 19, 2026, 14:55–16:25 SGT**, for one worker-only attempt using the approved candidate, subject to fresh final preflight and deadlines. Do not use October 21 approval. No worker replacement may occur until this new exact period is approved.

No production deployment, restart, build, database write/migration, discovery activation, task dispatch/revocation, consumer activation, queue/schedule change, Cloudflare change, Windows-task change or hold release occurred. Only isolated QA wrote synthetic records. No automatic timer, wakeup, retry or unattended deployment is scheduled. Evidence: ops/worker-immediate-readiness-20261019/.
