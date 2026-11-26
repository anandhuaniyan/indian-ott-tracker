# New maintenance-window approval request — October 19, 2026

## Status

**STOPPED pending explicit human approval of the exact new maintenance window.** One worker-only attempt is conditionally authorized by the user, but cannot begin until the new period is approved. No deployment attempt has been used. No worker replacement, rollback or production mutation occurred. Earlier window proposals, including 14:10–15:40, are retired and cannot be reused.

Current clock at opening: **October 19, 12:31:19 SGT**; fresh planning snapshot **2026-10-19T12:32:19.699621+08:00**. This is a planning-only read-only snapshot, not the Phase 2 deployment preflight.

## New proposed period

**October 19, 2026, 15:10–16:40 SGT (90 minutes).**

- Target operation start 15:10; latest safe whole-operation start **15:15**.
- Preflight deadline **15:25**; ten-minute preparation/validation budget. Final live gates through 15:27.
- Replacement admission **15:27:00–15:27:45**. All relevant task/backlog counts must be zero immediately before mutation.
- Startup grace 150 seconds: latest initial-health deadline **15:30:15**; predicted notification **15:31:27**, approximately 72 seconds margin.
- At least **10 continuous healthy minutes**; allow up to **30 minutes** for the approved availability policy and recovery-clock resets.
- **20-minute rollback contingency**. Worst budgeted completion **16:20:15**, leaving 19m45s buffer before the period ends.
- A newly due task, delayed approval, competing deployment, startup event, drift or insufficient schedule margin invalidates admission. Do not extend deadlines or use the extra unselected JSON proposal automatically.

Existing scheduled tasks remain enabled. Normal five-minute notifications/15-minute enrichment continue. The 15:36 burst includes IMDb identity work and other regular jobs during monitoring; the trailer backfill around 16:15 falls within the broader hold and remains enabled. The broad maintenance period is not a task-free period. Unknown Beat phases and retries remain limitations; all phases/counts must be refreshed after window approval.

## Coordination confirmed for this exact proposal

- **Add OTTTracker Games section — HOLD CONFIRMED** for 15:10–16:40. No active/queued production operations; Farmstead, Chess and pending work preserved.
- **Reconcile September 2026 OTT Movies — HOLD CONFIRMED** for 15:10–16:40. No production operations active; Enna Vilai and Medical Miracle parked with approvals/evidence preserved.
- Both holds remain indefinite until explicit human release; approval of this period or deployment completion does not lift them.
- Other human/Antigravity/remote/automated owners and no planned reboot/logon/manual-startup events are covered by recorded direct human confirmation. This is attested coordination, not a global technical mutex.

Windows recovery task remains enabled/Ready and unchanged. LastRun remains October 16 07:26:13 SGT; startup-script hash unchanged. No new startup run was observed. An unexpected reboot/logon/startup reconciliation cancels deployment admission; preserve normal recovery and require fresh baseline reconciliation before proceeding. Do not disable or modify the task.

## Planning evidence and approved scope

All eight planning fingerprints match the reconciled Farmstead baseline exactly. Live registrations/disabled flags match prior qualification. Manual queue isolation validated. Observed active/reserved/ETA-scheduled counts: 0/0/0; normal/manual queue 0/0; unacknowledged hash/index 0/0. These observations do not substitute for immediate deployment gates.

Production/rollback worker: `sha256:13cf410886a3c8a2eb4a253aec699e0f3abd8c7ebfafd29704090bc0ee2d97d7`.
Candidate: `sha256:80a60d48ec71610c4ee2bfa266b9759638a3a4efaff4309dc5968a4af979ca96`.
Preserved Farmstead frontend: `sha256:919faca08633110fad99e1b7cd651d40e7b1213d1d99cc4f0be7e796c5937e1c`.

Earlier full qualification at approximately 12:22 passed 387 candidate regressions, eight isolated PostgreSQL safety checks, 197 safety tests, 32 maintenance tests, read-only DB health and all public/origin probes. No tests or deployment preflight are claimed as newly completed in this window-planning step. Fresh required Phase 2 tests/guards and rollback availability must be assessed after explicit window approval. Complete image baseline remains in docs/worker-release-readiness-refresh-20261019-1220.md and runtime-planning.json.

## After explicit window approval only

Prepare a fresh non-rearmed operation for the approved exact period. Verify all eight fingerprints, exact images, zero active/reserved/ETA/queued/unacked inventories, flags, registrations/queue/schedule margin, no new startup/deployment, order-independent mount guards and Cloudflare-aware paired health. Keep rollback verified. Stop on any preflight failure.

If admitted, use only the conditionally authorized one worker replacement. Preserve frontend/API/beat/PostgreSQL/Redis/Nginx/tunnel. No migration/metadata writes/discovery tasks/activation/manual consumer. Monitor 600 continuous healthy seconds with up to 1800 seconds allowance; retain sanitized diagnostics and unchanged-service/database checks. Critical worker failure immediately rolls back worker only; repeated origin/persistent public failure follows the approved conservative policy. No automatic retry.

No deployment/service restart/build, SQL write/migration, task dispatch/revocation, queue/schedule change, Task Scheduler change, Cloudflare change or hold release occurred. No automatic timer or deployment is armed. Stop here and obtain explicit human approval of **October 19, 15:10–16:40 SGT**.
