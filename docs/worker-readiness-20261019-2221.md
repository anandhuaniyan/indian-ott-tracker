# Discovery worker readiness — October 19, 2026, 22:21 SGT

**GO for approval of the proposed maintenance window only. No deployment is authorized or scheduled.**

Opening clock: **22:21:00 SGT**. Fresh production readiness completed **22:25:06 SGT**; proposal recorded **22:30:09 SGT**. This assessment did not reopen a stopped operation or reuse an expired maintenance period.

## Qualified wrapper and exact-command results

All **11 source hashes** in `ops/wrapper-admission-fix-20261019/qualified-source-sha256.json` still match, before and after this assessment. The separately qualified complete-response implementation/source hashes also match. Live-clock checks, closed-operation guards, exclusive invocation claims and audit/authorization tampering protection are unchanged. No caller-supplied timestamp is used as current time by the preflight wrapper. No deployment or production preflight wrapper was executed.

The exact host command used by deployment preparation was run, rather than a smaller substitute:

`python -B ops/worker-release-20261019-2005/host_qualify.py`

The initial execution exposed a **test-fixture wall-clock dependency**: 31 guard and 8 window tests passed, then the other-safety group returned **154 passed / 4 failed** because simulated monitors used the real current time after their old 20:55 deadline. The real deadline guard behaved correctly. Earlier qualification before that deadline had not exposed this dependency. Initial output and full tracebacks are retained separately.

One local test-only correction was made in `ops/worker-release-20261019-2005/test_monitoring.py`: the existing simulated monitor fixture now patches its wall clock relative to the configured monitoring deadline and advances it with the already simulated elapsed clock. Production `monitor.py`, window policy and qualified wrapper code were not changed. All existing assertions and test counts remain intact. A separate new test explicitly advances this clock past the deadline and verifies immediate single rollback request, zero availability probes and no success result. All production-action callbacks remain mocked.

After that correction, the **exact command passed twice**, with:

- 31 guard tests, 8 window tests, 158 remaining safety tests: **197 safety tests**.
- 32 maintenance tests.
- 2 import-isolation tests.
- 54 complete-response tests.
- 20 earlier diagnostic tests.

That is **305 tests per exact-command run**. A supplemental **33 tests** (32 admission/security plus the new expired-monitor-deadline regression) also passed twice. Thus **338 unique tests** passed per repetition across the command bundle. No new import-order or temporary-file instability appeared. Historical stopped-operation test outputs were backed up and restored byte-for-byte; fresh results live in the new evidence directory. No admission or deployment claim was created in the closed directory.

The exact isolated-image qualification command also passed **387 worker regressions** and **8 PostgreSQL safety checks** against disposable synthetic QA, with successful cleanup. No production database, service volume or task queue was used for test writes. No image was rebuilt or pulled.

## Fresh production baseline and compatibility

Compose project: **indian-ott-tracker**, seven production services plus the separately tracked Discord container. All eight IDs, image digests, start/restart state, configuration, mounts and network fingerprints exactly match the retained baseline. All six configured health checks are healthy; Tunnel and Discord are running without configured health checks. All restart counts remain zero.

Production worker and available rollback:

`sha256:13cf410886a3c8a2eb4a253aec699e0f3abd8c7ebfafd29704090bc0ee2d97d7`

Approved candidate, unchanged and available:

`sha256:80a60d48ec71610c4ee2bfa266b9759638a3a4efaff4309dc5968a4af979ca96`

Approved Farmstead/Chess frontend, unchanged:

`sha256:919faca08633110fad99e1b7cd651d40e7b1213d1d99cc4f0be7e796c5937e1c`

The complete eight-image/container baseline is retained in `runtime-before.json` and `runtime-closing.json` in the evidence directory. Read-only image inspection reconfirmed preserved rollback-image layers/runtime configuration and exactly the approved two added manual-discovery modules, with no modified/deleted existing files or migrations. Disposable inspection containers were network-disabled/read-only and removed automatically. No production container was replaced.

Worker-only deployment and rollback configurations were rendered and compared, **not executed**. They preserve the worker command, environment, user/security, restart policy, mounts, networks and unrelated services. Games/Chess/Farmstead preservation is established here by unchanged verified artifacts/fingerprints; no interactive game or write-producing movie/Dream Cast flow was exercised.

## Celery and health checkpoint

Fresh live task inspection returned:

- Active **0**, reserved **0**, ETA-scheduled **0**.
- Normal queued **0**, dedicated manual queued **0**.
- Unacknowledged hash **0**, unacknowledged index **0**.
- Only normal queue **celery** consumed; no manual discovery consumer. Full supported Docker process inventory passed.
- Normal **57 registrations** and Beat schedule unchanged. Both new discovery flags remain disabled; manual task absent from normal registration and identity correction unscheduled.

Recent two-hour task logs show normal notification, enrichment, research, audit, image-recovery and ID-recovery successes, with **zero captured error signals**. Existing legacy scheduled workflows remain enabled; “both discovery paths disabled” refers to the two new correction/pilot paths, not those existing workflows.

Integrated complete-response checks passed in one paired round with no retries:

- Public homepage: **200**, complete and validated, **1.516 s**.
- Public homepage API: **200**, complete and validated, **3.750 s**.
- Internal frontend: **200**, complete and validated, **0.004852 s**.
- Frontend-proxied API: **200**, complete and validated, **2.721519 s**.
- Direct API: **200**, complete and validated, **3.079765 s**.

The 20-second subprocess cap, application markers, response framing/completeness, sanitized evidence, independent origins, bounded transient retries and conservative rollback rules remain intact. This is point-in-time restored-production readiness, not candidate production monitoring.

## Release coordination and Windows recovery

Fresh period-specific confirmations were received from both chats:

- **Add OTTTracker Games section — HOLD CONFIRMED**, no conflict, covering October 19 **22:45** through October 20 **00:15 SGT**. No production deployment, reboot, logon or startup-script operation active, queued or planned from that session; pending work preserved.
- **Reconcile September 2026 OTT Movies — HOLD CONFIRMED**, same entire period. No production writes, deployments, startup events or conflict reported; Enna Vilai and Medical Miracle remain parked with approvals/evidence preserved.

Both indefinite holds remain active until explicit human release. Neither confirmation approves the maintenance window or deployment.

Other human/remote/Antigravity deployer coverage remains based on the recorded direct human coordination agreement; no contrary operation or new plan was reported. The technical process snapshot found **zero competing Docker mutators**. This is not a global technical lock or independent knowledge of every human's plans; future execution must recheck that the standing agreement is still in force.

Windows last boot remains October 16 **07:03:57 SGT**. The recovery task `\Start Docker Websites` is Ready and has not run since October 16 **07:26:13**. Its script hash is unchanged. Current trigger inspection shows only the enabled, 30-second-delayed logon trigger, no calendar boundary and **no timed next run**. Existing last result **2** is historical, not fresh recovery certification. The initial display command failed because NextRunTime was null; the corrected read-only projection retained that null explicitly. Nothing in Task Scheduler or recovery configuration was modified.

No unexpected reboot/startup is indicated. A new startup event or loss of release-owner coverage must cancel a future attempt and require reconciliation; do not disable automatic recovery to avoid this check.

## Proposed maintenance period — approval required

**October 19, 2026, 22:45 SGT to October 20, 2026, 00:15 SGT — 90 minutes.**

- Planned operation start **22:45**; latest operation start **22:50**.
- **Live-clock preflight wrapper admission must also occur by 22:50.** A valid earlier timestamp cannot admit it later. Invoke that guarded read-only preflight before long qualification stages, or complete preceding qualification early enough; if admission misses the cutoff, stop. A fresh operation directory/policy and reviewed ordering must be prepared and qualified under the future authorization. The old closed orchestrator is not executable release clearance.
- Main qualification target **23:00**. All tests, image/configuration/rollback checks and fresh operational evidence must pass before replacement.
- Complete the public/origin, queue-isolation and schedule checks in the final phase from approximately **23:00**. After the expected **23:01:31** notification batch finishes naturally, target the final all-zero inventory/fingerprint checks from **23:01:40**.
- **All preflight gates must pass by 23:02:15**.
- Replacement target **23:02:00–23:02:30**, only after all gates pass. **Hard replacement deadline 23:02:30**; this is not permission to replace before completing preflight.
- Worker ready/healthy target deadline **23:05**.
- Require at least **600 continuous healthy seconds** and existing task compatibility. With health established by 23:05, minimum observation completes by **23:15**. Allow up to **23:35** for the 30-minute healthy-monitoring allowance.
- Critical failure triggers immediate worker-only rollback; do not wait for the observation deadline. Preserve **23:35–23:55** as the 20-minute rollback contingency.
- **Hard window end October 20, 00:15 SGT**, leaving another twenty minutes beyond the planned rollback deadline. Holds are not automatically released at the window end.

This is a release-hold period, not 90 minutes without scheduled activity. Existing jobs continue during monitoring. Based on fresh Beat configuration and last dispatches:

- Notification recovery: every five minutes near **22:26:31, 22:31:31, 22:36:31, 22:41:31, 22:46:31, 22:51:31, 22:56:31, 23:01:31, 23:06:31** and onward.
- Enrichment/data health: **22:36:16, 22:51:16, 23:06:16, 23:21:16, 23:36:16, 23:51:16**.
- Movie-request maintenance/OTT research: **22:36:16, 23:06:16, 23:36:16, October 20 00:06:16**.
- Image recovery/catalogue audit: **22:36:16, 23:36:16**.
- Next catalogue reconciliation: **October 20, approximately 01:36:16**, outside the proposed period.

The first projected post-replacement job is around **23:06:16.903**, approximately **226.9 seconds** after the replacement deadline. That exceeds the unchanged **210-second** startup-plus-safety requirement by about **16.9 seconds**. Predictions may drift; recompute the actual margin and require all live counts zero immediately before mutation. Unknown legacy interval phases remain the same three previously documented low-frequency entries, not newly ignored jobs. Scheduled work that has not completed naturally means STOP, not interruption or an automatic alternate slot.

## Disposition and evidence

No production database record writes, migrations, application tasks, deployments, restarts, consumer changes or Cloudflare changes were issued. Celery inspection used normal transient broker control/reply traffic only. Existing background jobs were not paused; no claim of an unchanged whole database is made.

Evidence directory: `ops/worker-readiness-20261019-2221/`. It contains source-integrity checks, a new source manifest including the deterministic fixture, exact-command failures and subsequent repeated passes, synthetic QA results/cleanup, all eight runtime fingerprints, candidate delta, registry/task/schedule evidence, complete-response journal, rollback rendering, Windows task/process inspection, schedule-margin calculation and the unapproved window proposal.

**Await separate explicit approval of this exact window and one worker-only attempt.** No timer or automatic deployment retry was created. Refresh time, holds, startup/deployment activity, images, fingerprints, live task counts, schedule margin and public/origin health at execution. Do not reuse any prior closed operation, activate discovery, run repairs or release either hold.
