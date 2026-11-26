# Startup diagnostic correction and worker readiness — October 20, 2026

**GO for separate exact deployment authorization, based on the read-only checkpoint; NO-GO for execution under this preparation authorization. No operation is approved or scheduled.**

Final report clock: `2026-10-20T08:09:32.748176+08:00`. Production readiness checkpoint: `2026-10-20T08:08:04.068404+08:00`. The earlier 02:45–04:15 proposal and intermediate 03:30–05:00 hold proposal have expired.

## Confirmed diagnostic cause and smallest correction

The Windows PowerShell 5.1 subprocess inherited a PSModulePath containing the bundled PowerShell 7 module directory ahead of the Windows PowerShell module directory. Both versions of Microsoft.PowerShell.Utility were installed. The selected bundled version 7 module imported successfully but exported no Get-FileHash command in this host (99 exported commands; Get-FileHash absent). Therefore this is module shadowing/command resolution under the inherited execution environment, not absence of SHA-256 capability or a missing source script. We did not establish an import exception: the explicit shadow-module import itself exited zero.

Explicitly importing `$PSHOME\Modules\Microsoft.PowerShell.Utility\Microsoft.PowerShell.Utility.psd1` in Windows PowerShell resolves the intended host module and produces the expected script SHA. The local STARTUP_CODE now first sets `$ErrorActionPreference='Stop'` and imports that host-local module with `-Force -ErrorAction Stop`. All existing process, boot, last-logon-task-run, script SHA-256, task action/trigger/enabled projections remain unchanged. Missing hash files now terminate rather than continuing with incomplete evidence. No system module path, scheduled task or production setting was changed.

Changed qualified files:

- `ops\worker_release\worker_backend.py`: `01b8e2cc071b1cda36bf3a9d086670d21fcb58ec9aa3ad7160deb44631f6bb79` → `972cf5220d6212ab6b2b5a63b1dfa19377b186e3dc41002aa7d9769500bfc354`.
- `ops\worker_release\tests\test_adapter.py`: `21656e278b5b778d1a40bc82cd4c60cada8432f5db2682e265d5c7d895e71153` → `4849edeb9c4bca2ddf049f83736ec5d6c550672b0b068d9c8e21e6428cc29c88`.

Three added regression cases cover correct file hashing with inherited module paths, terminating failure for a missing file, and preservation of startup/hash detection attributes. The affected startup selection passed 4 tests (3 new plus an existing applicable test).

## Complete qualification

Exact successful commands:

```powershell
python -m ops.worker_release qualify --output ops/sq20/normal
python -m ops.worker_release qualify --output ops/sq20/reversed --reverse-order
```

**868 passed in each run**: 305 preserved checker tests +35 admission/deadline +84 policy tests +49 adapter tests +387 immutable worker regressions +8 isolated PostgreSQL checks. No failures, setup errors or skipped critical safeguards in either final run. Both source certificates are identical and all current qualified hashes match. Candidate IDs before/after each run are unchanged. Existing dependency deprecation warnings remain. QA PostgreSQL resources were isolated and cleaned up; productionAccess=false.

Retained initial attempt: historical 340 checks passed; adapter/policy group had 2 failed and 131 passed. The two failures were Windows file creation at a 261-character path in the deep evidence directory, not safety assertion failures. A shorter qualification output path resolved them without code/assertion changes. This Windows path-length limitation remains operationally relevant: use a short workspace-local qualification output for a future separately authorized execution, not a deeply nested operation path. No runtime long-path system setting was changed.

## Natural task completion and fresh idle evidence

Retained worker logs confirm the original enrichment task `784ab02d-cb6b-411c-a9df-746874e8e350` succeeded at **02:06:33.314 SGT**. The 03:00 daily OTT research task `06187cca-b66e-4c67-a19d-536b0795be4b` succeeded at **03:00:00.015 SGT**. Neither task was interrupted, retried or dispatched by this assessment. The read-only observer recorded zero counts and five successful probes at 03:03:44 SGT.

After the user resumed, evidence was refreshed at `2026-10-20T08:08:04.068404+08:00`: active=0, reserved=0, ETA-scheduled=0, normal priority backlog=0, manual priority backlog=0, unacked hash=0, unacked index=0. These are sequential live observations, not an atomic guarantee for the future. All counts must be refreshed immediately before a separately approved replacement.

Both NEW discovery paths remain disabled; manual task registration absent and dedicated write flag false. No manual queue consumer process or Celery consumer exists. Normal task registrations, routing and Beat schedule hash equal the reconciled baseline. The existing legacy movies.discovery schedule remains separate and unchanged. Current retained scheduled-job logs show normal success and no error signals.

## Production, candidate and rollback

Production/rollback worker: `sha256:13cf410886a3c8a2eb4a253aec699e0f3abd8c7ebfafd29704090bc0ee2d97d7`.
Approved candidate: `sha256:80a60d48ec71610c4ee2bfa266b9759638a3a4efaff4309dc5968a4af979ca96`.

All eight container IDs, image IDs, start times, restart counts and raw config/mount/network fingerprints match the original reconciled baseline. All run; six Docker health checks are healthy, tunnel and Discord have no Docker health check, and restart counts remain zero. The Farmstead/Chess frontend is unchanged. Candidate parent layers, runtime configuration, exact approved file delta and absence of deleted files/migration changes pass. Worker-only deployment and rollback configurations render correctly without being executed.

- `/indian_ott_api`: `sha256:168e63d6de2c9a927c5ce66610ed2202acc9f5e64fa64bf58c9615588d534562`; ID `f644f665bb51027bfb82ea34efd18095e63e807eeff065a19fdb45c7f841e3fc`; fingerprint `f192fd1967962ff265b4e3e7f052288e617cd8704e4979dcc94ae7c48e7d5da2`.
- `/indian-ott-tracker-frontend-1`: `sha256:919faca08633110fad99e1b7cd651d40e7b1213d1d99cc4f0be7e796c5937e1c`; ID `bbaaa4c67df6dc50c3d1271035bd6ebd68bb88ab3f23961ed0826eddec04f9ad`; fingerprint `3a4e32674681e9b4c1010d6d8ace7ad7e0da06269242e0dafb6a26a8cc02d963`.
- `/indian-ott-tracker-worker-1`: `sha256:13cf410886a3c8a2eb4a253aec699e0f3abd8c7ebfafd29704090bc0ee2d97d7`; ID `e787345e072bebd0e6b6d6030c0a53bf36b705d260c566274447746b1cce3655`; fingerprint `3564871f0e108edb6da4cfe027107b7bd1dad40ffb16bd2e29898085fd1d018b`.
- `/indian-ott-tracker-beat-1`: `sha256:662f023d5bf5f04dc2625b8900d1411f7c1f973a06ef7c3f7beccd3109f76192`; ID `dd05c082e3d83d6e911d64201bfd49c5999c1ed35ee67f35ca16118aef3ea5ec`; fingerprint `8516f489d3956bc67589f20ac554125cf0f8b52c233e2f688f06cdf7cf4d4a8b`.
- `/indian_ott_postgres`: `sha256:33f923b05f64ca54ac4401c01126a6b92afe839a0aa0a52bc5aeb5cc958e5f20`; ID `aa5bc4d0f9178f4880a5d67f91fed38faa34825425e28b3acb1db3e867994a8a`; fingerprint `74041ac1ec42c4d14505b8ff52d3a0f9fbb60b96b7ff14d36ed150e61ef2dc2e`.
- `/indian_ott_redis`: `sha256:e7723ff73d963f5cc6d9c4643ea3d989527a402a319239054e9472a7fb9219a2`; ID `2ccfdc7d066e688ebf06b6b7494e4cf489121a76ff214cb7e078f4b1634a010f`; fingerprint `b77bf4ff56f4d6331ba014055b9a9f4f85077689e0edf763463d9f83aad4487d`.
- `/indian_ott_cloudflared`: `sha256:51c9cefcb4569df44e1ad403ab1d3d8065aa8e84339bcfc6aee75502e1140339`; ID `7f4646a7a5650c7f9d0915f75156e6f88b667dafbf67615daffd0c4b37092632`; fingerprint `63e148d71e20596f9558733147bc38847f5b5f69c90f652c0181448387fc2fac`.
- `/discord-bot`: `sha256:332f522caa92c8d3d7f54c74c531674d31e396d04ad38db61775994def31ccea`; ID `22dc19719aaf652a5f1a01584df6b391171c90b67512c3b0ba25996376b11c4c`; fingerprint `ce1a462d45c9cc49a62e51fc65db4c06f81ee592e120b2d0ac7691868bf1387e`.

The corrected **Windows PowerShell** startup projection now passes directly (no PowerShell 7 substitution): boot, startup-task last run, actions, triggers, script hash and enabled status match the prior baseline; zero active mutators. Recovery task remains enabled and unchanged. No competing replacement or startup event was observed. Any unexpected reboot/logon cancels a future attempt and requires reconciliation.

## Five complete-response health probes

- `https://otttracker.in/`: HTTP 200; complete=True; process exit=0; 0.328 s; Cloudflare Ray `a4d3c92c9c5bc826-SIN`.
- `https://otttracker.in/api/v1/home?language=ta`: HTTP 200; complete=True; process exit=0; 3.703 s; Cloudflare Ray `a4d3c92c7adef8ca-SIN`.
- `http://frontend/`: HTTP 200; complete=True; process exit=0; 0.328 s; Cloudflare Ray `none`.
- `http://frontend/api/v1/home?language=ta`: HTTP 200; complete=True; process exit=0; 3.781 s; Cloudflare Ray `none`.
- `http://127.0.0.1:8000/api/v1/home?language=ta`: HTTP 200; complete=True; process exit=0; 3.796 s; Cloudflare Ray `none`.

All five passed in one round, without retry. Full response/application validation and 20-second subprocess deadlines remain in place. Sanitized headers, redirect chains, timing, exits and completion flags are retained in the readiness evidence. PostgreSQL Docker health is healthy; no new full database-content checksum/backup was performed. This assessment issued no production SQL writes or migrations. Normal scheduled production tasks continued their pre-existing work, so global database immutability is not claimed.

## Explicit draft revision — no transferred approval

Operation remains `63f1231f-e17e-4849-bd9e-733ff2ec479a` (the same single unapproved preparation operation, not a closed historical operation).
Original policy hash: `de45727a92a13571583c2d187f9b27eaafd0a02ebd13945422546117aa39054b`.
**Revised policy SHA-256: `33da952d51a926a95a9c54a9e279260ca1f5bde703be7180ed726786914a8b48`.**

The original five draft files are preserved byte-for-byte under ops/startup-diagnostic-requalification-20261020/original-draft. The original policy was already unapproved and had become unusable both because its time window expired and because the source binding changed. Revision 2 explicitly replaces its source certificate, fresh baseline, hold evidence and dates. It inherits no approval, invocation claim, admission timestamp or lifecycle state. No approval.json or global .claims exists. Policy loading rejects the revised draft with `STOP missing or invalid approval.json`; no backend or execution entrypoint was invoked.

**Proposed October 20, 08:45–10:15 SGT — unapproved and unscheduled:**

- admission_open: `2026-10-20T08:45:00+08:00`
- admission_deadline: `2026-10-20T08:50:00+08:00`
- final_checks_open: `2026-10-20T09:00:05+08:00`
- idle_check_open: `2026-10-20T09:01:40+08:00`
- replacement_open: `2026-10-20T09:01:40+08:00`
- preflight_deadline: `2026-10-20T09:02:15+08:00`
- replacement_deadline: `2026-10-20T09:02:30+08:00`
- startup_deadline: `2026-10-20T09:05:00+08:00`
- monitoring_deadline: `2026-10-20T09:35:00+08:00`
- rollback_deadline: `2026-10-20T09:55:00+08:00`
- maintenance_end: `2026-10-20T10:15:00+08:00`

At least 600 healthy seconds must complete by 09:35; recovered failures reset the healthy interval. The policy reserves 20 minutes for rollback through 09:55, plus a 20-minute hard-end buffer. No authorized future action is implied by the draft.

## Beat margin and remaining schedule uncertainty

The full qualified predictor accepts the fresh crontab forecasts. At proposed final idle alignment 09:01:40, the first expected scheduled job is 09:06:16.903, **226.903 seconds** after the 09:02:30 replacement deadline, exceeding the required 210-second initial-health/safety allowance. Upcoming jobs at the report clock:

- 2026-10-20T08:11:31.533502+08:00: `request-discord-recovery` / `notifications.request_discord_recovery`.
- 2026-10-20T08:11:31.536052+08:00: `request-email-recovery` / `notifications.request_email_recovery`.
- 2026-10-20T08:21:16.909426+08:00: `metadata-enrichment` / `tmdb.metadata_enrichment`.
- 2026-10-20T08:21:16.912304+08:00: `data-health` / `operations.data_health`.
- 2026-10-20T08:36:16.900368+08:00: `image-recovery` / `operations.image_recovery`.
- 2026-10-20T08:36:16.901926+08:00: `ott-catalogue-audit` / `operations.ott_catalogue_audit`.

The 09:01:31 notification cycle must finish naturally before final idle confirmation. Scheduled jobs continue during monitoring. Unknown legacy weekly intelligence, gold-set and cleanup phases remain unchanged; ad-hoc arrivals remain possible. Fresh full forecast and all-zero final inventory remain mandatory; stop on any conflict, do not cancel tasks.

## Holds and preservation

Games/frontend HOLD CONFIRMED for 08:45–10:15, turn `01a156a2-8c8b-7001-afd4-92f6bfc26164`. September OTT HOLD CONFIRMED for the same period, turn `01a156a2-95a8-70c0-be08-7eb3bbb30053`. Both indefinite holds remain active; pending changes/evidence remain preserved. These confirmations do not approve or schedule deployment. Other human/Antigravity/remote coverage relies on the standing explicit human agreement; no new universal technical lock was created. Reconfirm coverage before execution and stop on an emergency/conflict.

All four historical operation-closed.json hashes and protected historical sources remain unchanged. No historical operation was reopened. No candidate rebuild, production replacement/restart, database write/migration, task dispatch/cancellation, discovery activation, consumer activation, Cloudflare change or hold release occurred.

## Hash bindings and final recommendation

Source manifest SHA-256: `3d680c1e705d090c7a083c4c315cf9d6585b6ef09cbaa03e7eea5817378f33cb`.
Baseline SHA-256: `92083e3b1e5bb1ffb16b957a7d2a04ded2b3f07ccb5511419cda5d7f14485aac`.
Hold evidence SHA-256: `0705e39da19aca68b2eed46603b4a7b5a2b288b96904a4de9672db283490c8e2`.

Exact qualified source manifests and results: ops/sq20/normal and ops/sq20/reversed. Full fresh production evidence: ops/startup-final-readiness-20261020-0807. Startup diagnosis, initial failed qualification, original draft archive and post-03:00 observer evidence remain retained. Dotenv values/raw Docker environments/response bodies are withheld.

**GO to request separate exact authorization; no unresolved technical failure at the checkpoint. NO-GO to deploy now.** Remaining gates are human approval of this exact revised policy/window, freshness at execution, zero final backlog, unchanged fingerprints/sources, current hold/startup coverage, unknown legacy/ad-hoc schedule risks and use of a short local qualification-output path.

Separate explicit approval must name operation `63f1231f-e17e-4849-bd9e-733ff2ec479a`, policy SHA-256 `33da952d51a926a95a9c54a9e279260ca1f5bde703be7180ed726786914a8b48`, and **October 20, 2026, 08:45–10:15 SGT**. If the proposal expires or changes, do not execute or reuse its approval. Both production holds remain active.
