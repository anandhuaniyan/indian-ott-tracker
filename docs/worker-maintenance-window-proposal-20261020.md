# Replacement maintenance-window proposal — October 20, 2026

**STOPPED awaiting explicit approval of the exact new window.** All earlier proposed periods are retired and unapproved. No deployment was attempted or scheduled.

**New proposal: October 20, 2026, 14:10–15:40 Singapore time (90 minutes).** The next-day period provides more approval lead time; this proposal does not authorize unattended execution.

- Latest whole-operation start: **14:15**.
- Preflight deadline: **14:25**; final live gates through 14:27.
- Worker-only replacement admission: **14:27:00–14:27:45**.
- Startup/initial health deadline: **14:30:15**; projected next interval notification **14:31:27**, about 72 seconds margin.
- Monitor at least **10 continuous healthy minutes**, with **30 minutes** total qualification allowance.
- Reserve **20 minutes for worker-only rollback**; worst budgeted finish 15:20:15, additional 19m45s margin.
- Fresh tests/preflight/schedule phases must be assessed on the actual approved date. Missing the operation/admission deadlines stops the attempt; no automatic fallback.

## Refreshed read-only production evidence

Clock at opening October 19 12:51:52 SGT; latest readiness checkpoint 2026-10-19T12:53:00.064968+08:00. All eight tracked container identities, images, starts/restarts and complete configuration/mount/network fingerprints match the reconciled Farmstead baseline. No unexpected startup event or production drift was observed.

Farmstead frontend: `sha256:919faca08633110fad99e1b7cd651d40e7b1213d1d99cc4f0be7e796c5937e1c`.
Production/rollback worker: `sha256:13cf410886a3c8a2eb4a253aec699e0f3abd8c7ebfafd29704090bc0ee2d97d7`.
Approved candidate: `sha256:80a60d48ec71610c4ee2bfa266b9759638a3a4efaff4309dc5968a4af979ca96`.

Exact candidate/rollback images remain available and unchanged. Source delta remains the two approved modules, existing configuration/base layers preserved. No rebuild, migration or production write is required. Rollback was rendered and verified, not executed.

Counts at checkpoint: active 0, reserved 0, ETA-scheduled 0, normal queued 0, manual queued 0, unacknowledged hash/index 0/0. Existing registry/schedule/routing matches prior qualification; both discovery flags off, manual task absent and no manual queue consumer. Existing scheduled legacy jobs remain enabled. Recent logs show successful background work and zero captured error signals. Counts are snapshots only.

All five paired public/internal probes returned HTTP 200 with no retries or failures. Six configured production health checks are healthy; Cloudflare Tunnel/Discord running without health checks. This is readiness health, not live candidate installation monitoring. No write-triggering feature flow was exercised.

Windows recovery task remains enabled/Ready with last run October 16 07:26:13 SGT and unchanged script hash. It was not modified, disabled or invoked. Unexpected reboot/logon/startup execution invalidates admission; allow existing recovery and require reconciliation.

## Release-hold confirmation

Both named sessions freshly confirmed the complete **October 20, 14:10–15:40 SGT** proposal:
- **Games/frontend: HOLD CONFIRMED.** No production operations active, queued or planned. Farmstead/Chess and pending work preserved; local development/isolated tests may continue.
- **September OTT reconciliation: HOLD CONFIRMED.** No production operations active or planned. Enna Vilai/Medical Miracle parked with approvals/evidence preserved.

Existing holds remain indefinite until explicit human release. No hold is lifted by approval, completion, expiry or rollback. Other human/Antigravity/remote/automated owner and no planned startup-event coverage rests on the recorded direct human confirmation, not independent global technical locking. Sanitized fresh process inventory observed no mutating deployment command. Any changed intention/conflict must be declared before action.

## Schedule and safety limits

The interval forecast in maintenance-proposal.json projects existing Beat phases into the proposed period. Normal notifications/enrichment continue; the 90-minute release hold is not a task-free period. Daily/weekly cron phases, unknown phases, long-running reconciliation and retries must be freshly evaluated before replacement. All active/reserved/ETA/queued/unacknowledged counts must be zero immediately before mutation; do not pause schedules or interrupt jobs to manufacture idleness.

The earlier 12:22 qualification passed 387 candidate regressions, eight isolated PostgreSQL checks, 197 safety tests and 32 maintenance tests. Those remain retained evidence, not newly rerun tests in this refresh. Tests that become stale and all final deployment guards must be rerun as required after exact-window approval. Cloudflare-aware conservative policy, independent origins, sanitized evidence capture, immediate critical-worker rollback and no automatic retry remain unchanged.

## Approval required

Please approve **October 20, 2026, 14:10–15:40 SGT** for the single conditionally authorized worker-only attempt, subject to fresh preflight. No production deployment, restart, build, database write/migration, discovery activation/task dispatch, queue/schedule change, Windows-task change, Cloudflare change or hold release was performed. No timer, background retry or automatic deployment is armed. Stop here for exact-window approval.
