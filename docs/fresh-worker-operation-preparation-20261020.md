# Fresh worker operation draft — October 20, 2026

**NO-GO for execution. Preparation completed; no approval, scheduling, invocation claim or production replacement.**

## Operation and immutable bindings

Operation ID: `63f1231f-e17e-4849-bd9e-733ff2ec479a`.
Draft policy SHA-256: `de45727a92a13571583c2d187f9b27eaafd0a02ebd13945422546117aa39054b`.
Candidate: `sha256:80a60d48ec71610c4ee2bfa266b9759638a3a4efaff4309dc5968a4af979ca96`.
Expected production/rollback: `sha256:13cf410886a3c8a2eb4a253aec699e0f3abd8c7ebfafd29704090bc0ee2d97d7`.

The canonical operation contains only policy.json, baseline.json, source-manifest.json, release-hold.json and draft-status.json. No approval.json, authorization claim, qualification receipt or deployment lifecycle record exists. The global .claims store remains absent. Policy construction rejects it with `STOP missing or invalid approval.json`, before any backend callback. No deployment entrypoint was invoked. No historical authorization, claim or operation timestamp was copied into this operation.

## Proposed window — unapproved and unscheduled

October 20, **02:45–04:15 SGT**, 90 minutes. Current preparation occurs after 02:04 SGT; live clock checked again at completion.

- admission_open: `2026-10-20T02:45:00+08:00`
- admission_deadline: `2026-10-20T02:50:00+08:00`
- final_checks_open: `2026-10-20T03:00:05+08:00`
- idle_check_open: `2026-10-20T03:01:40+08:00`
- replacement_open: `2026-10-20T03:01:40+08:00`
- preflight_deadline: `2026-10-20T03:02:15+08:00`
- replacement_deadline: `2026-10-20T03:02:30+08:00`
- startup_deadline: `2026-10-20T03:05:00+08:00`
- monitoring_deadline: `2026-10-20T03:35:00+08:00`
- rollback_deadline: `2026-10-20T03:55:00+08:00`
- maintenance_end: `2026-10-20T04:15:00+08:00`

At least 600 healthy monitoring seconds must finish by 03:35; 20 minutes of rollback contingency through 03:55 and hard end 04:15. Minimum monitoring cannot be replaced by elapsed wall time with failing probes. This policy is a proposal, not a scheduled or approved operation.

## Fresh read-only production evidence

Snapshot closed at `2026-10-20T02:07:05.773674+08:00`. All eight IDs, image IDs, starts, restarts and raw configuration/mount/network fingerprints equal the previously reconciled baseline. All are running; six have healthy Docker health checks, tunnel and Discord have none; restart counts remain zero.

- /indian_ott_api: `sha256:168e63d6de2c9a927c5ce66610ed2202acc9f5e64fa64bf58c9615588d534562`; container `f644f665bb51027bfb82ea34efd18095e63e807eeff065a19fdb45c7f841e3fc`; fingerprint `f192fd1967962ff265b4e3e7f052288e617cd8704e4979dcc94ae7c48e7d5da2`.
- /indian-ott-tracker-frontend-1: `sha256:919faca08633110fad99e1b7cd651d40e7b1213d1d99cc4f0be7e796c5937e1c`; container `bbaaa4c67df6dc50c3d1271035bd6ebd68bb88ab3f23961ed0826eddec04f9ad`; fingerprint `3a4e32674681e9b4c1010d6d8ace7ad7e0da06269242e0dafb6a26a8cc02d963`.
- /indian-ott-tracker-worker-1: `sha256:13cf410886a3c8a2eb4a253aec699e0f3abd8c7ebfafd29704090bc0ee2d97d7`; container `e787345e072bebd0e6b6d6030c0a53bf36b705d260c566274447746b1cce3655`; fingerprint `3564871f0e108edb6da4cfe027107b7bd1dad40ffb16bd2e29898085fd1d018b`.
- /indian-ott-tracker-beat-1: `sha256:662f023d5bf5f04dc2625b8900d1411f7c1f973a06ef7c3f7beccd3109f76192`; container `dd05c082e3d83d6e911d64201bfd49c5999c1ed35ee67f35ca16118aef3ea5ec`; fingerprint `8516f489d3956bc67589f20ac554125cf0f8b52c233e2f688f06cdf7cf4d4a8b`.
- /indian_ott_postgres: `sha256:33f923b05f64ca54ac4401c01126a6b92afe839a0aa0a52bc5aeb5cc958e5f20`; container `aa5bc4d0f9178f4880a5d67f91fed38faa34825425e28b3acb1db3e867994a8a`; fingerprint `74041ac1ec42c4d14505b8ff52d3a0f9fbb60b96b7ff14d36ed150e61ef2dc2e`.
- /indian_ott_redis: `sha256:e7723ff73d963f5cc6d9c4643ea3d989527a402a319239054e9472a7fb9219a2`; container `2ccfdc7d066e688ebf06b6b7494e4cf489121a76ff214cb7e078f4b1634a010f`; fingerprint `b77bf4ff56f4d6331ba014055b9a9f4f85077689e0edf763463d9f83aad4487d`.
- /indian_ott_cloudflared: `sha256:51c9cefcb4569df44e1ad403ab1d3d8065aa8e84339bcfc6aee75502e1140339`; container `7f4646a7a5650c7f9d0915f75156e6f88b667dafbf67615daffd0c4b37092632`; fingerprint `63e148d71e20596f9558733147bc38847f5b5f69c90f652c0181448387fc2fac`.
- /discord-bot: `sha256:332f522caa92c8d3d7f54c74c531674d31e396d04ad38db61775994def31ccea`; container `22dc19719aaf652a5f1a01584df6b391171c90b67512c3b0ba25996376b11c4c`; fingerprint `ce1a462d45c9cc49a62e51fc65db4c06f81ee592e120b2d0ac7691868bf1387e`.

Farmstead/Chess frontend image remains unchanged; no new interactive feature/browser qualification was performed. Worker compatibility is supported by preserved image base layers, runtime configuration, exact previously approved file delta, no deleted files/migrations, unchanged live task registrations/schedule, worker-only candidate/rollback configuration rendering, and unchanged API/frontend/database service baseline. Candidate inspection used isolated no-network, read-only disposable image-inspection containers; production containers were not replaced.

Celery inventory sampled at `2026-10-19T18:06:59.620402+00:00`: **active 1**, reserved 0, ETA-scheduled 0; normal/manual priority queue totals 0; Redis unacked hash and index 0. The active task was `tmdb.metadata_enrichment`, ID `784ab02d-cb6b-411c-a9df-746874e8e350`, started at 02:06:16 SGT. Celery RPC methods and Redis counts are sequential observations, not one atomic snapshot; active=1 and unacked=0 must not be interpreted as an idle worker. No task was interrupted or dispatched. No later zero-count qualification is claimed.

Only the normal celery queue is consumed. Both new paths remain disabled; manual registration absent, dedicated write flag false, identity task not scheduled. Existing legacy movies.discovery schedule remains configured and is distinct from the disabled new paths. Existing task registrations and schedule hash match the prior baseline. Two-hour logs show scheduled enrichment and reconciliation successes and zero error signals; reconciliation max observed duration 139.70 seconds. Normal scheduled jobs may perform their pre-existing database operations; this assessment initiated no metadata updates.

## Complete-response public and internal probes

- `https://otttracker.in/`: HTTP 200; response_complete=True; process exit=0; duration=0.406 s; Ray=a4d1b85fde2c9ba9-SIN.
- `https://otttracker.in/api/v1/home?language=ta`: HTTP 200; response_complete=True; process exit=0; duration=4.094 s; Ray=a4d1b85fcc4efcec-SIN.
- `http://frontend/`: HTTP 200; response_complete=True; process exit=0; duration=0.344 s; Ray=none.
- `http://frontend/api/v1/home?language=ta`: HTTP 200; response_complete=True; process exit=0; duration=3.5 s; Ray=none.
- `http://127.0.0.1:8000/api/v1/home?language=ta`: HTTP 200; response_complete=True; process exit=0; duration=3.656 s; Ray=none.

All five probes passed in one paired round without retries; the 20-second subprocess limit and full-response application validation were preserved. Sanitized redirects, headers, timing and completion evidence are retained in availability-readiness.jsonl. PostgreSQL container health is healthy; no new full schema/content checksum audit or backup/restore was performed. No SQL mutation or migration was initiated.

## Blocking startup diagnostic failure

The exact qualified `powershell.exe -NoProfile -NonInteractive -Command STARTUP_CODE` returned exit 1, no stdout: `Get-FileHash` not recognized. Complete stderr is retained in startup-diagnostic.json. The reason for command resolution failure is not established. This is an adapter/environment qualification blocker, not evidence of worker failure. Qualified code was not changed and this failure was not bypassed.

A separate observational run of the same read-only projection under PowerShell 7 succeeded: zero active Docker/startup mutators; boot, last startup-task run, recovery-script SHA, actions, logon trigger and enabled setting unchanged. This alternative observation supplies the draft baseline but **does not qualify the failing production adapter command**. The enabled logon recovery task was left unchanged; an unexpected reboot/logon cancels a future attempt and requires reconciliation.

## Schedule and window limitations

Next interval notifications follow the observed 02:06:31 phase every five minutes. Enrichment/data-health follow 02:06:16 every fifteen minutes; request/research every thirty minutes; image recovery/catalogue audit hourly. Daily OTT research is expected at **03:00 SGT**. It must complete naturally before proposed 03:01:40 final idle alignment. The captured full predictor correctly rejects a 03:01:40 forecast made before that cron occurrence as stale; this was not suppressed or treated as a passing schedule gate. Fresh full schedule evidence after 03:00 is mandatory.

Interval-only planning predicts the first post-replacement notification/enrichment group at approximately 03:06:16–03:06:31, giving about 226 seconds after the 03:02:30 replacement deadline. This is planning evidence only. If 03:00 research or any other task remains active, stop. Weekly intelligence, gold-set and cleanup phases remain unknown from retained logs; ad-hoc arrivals also remain possible. No schedule or queue was changed.

## Release holds

Games/frontend reconfirmed HOLD CONFIRMED for 02:45–04:15, turn `01a15558-28d5-7ab3-b7d2-a7089dec7dd3`. September OTT reconfirmed HOLD CONFIRMED for the same period, turn `01a15558-3224-7640-9258-9ec01aa0c667`; Enna Vilai and Medical Miracle remain parked with approvals/evidence preserved. Both standing holds remain active until explicitly released. Neither reply authorizes a window or deployment.

Other human/Antigravity/remote coverage and no planned startup events rely on the previously recorded explicit human attestation; no new human attestation or global technical exclusion lock was obtained in this preparation. Observed mutators and fingerprint drift are zero. Future execution must reconfirm this coverage and absence of emergency changes; do not equate process inspection with universal deployer coordination.

## Qualification and unchanged source hashes

Both already-completed exact qualifications passed **865 checks each** (305 checker +35 admission/deadline +84 policy +46 adapter +387 worker +8 isolated PostgreSQL), including reversed order, with zero failures/setup errors/skipped critical checks. They were not rerun because this preparation changes no qualified release source. Complete qualified manifest matches both runs and every current file hash. All four historical closures plus protected historical files remain unchanged.

- `ops\worker_release\execute.py`: `cd96134bba092e5e29ee3ada99f73e60a1c85cbadc614c14492de23a881d47fb`.
- `ops\worker_release\legacy_guards.py`: `c01eb1f2263c9cfb0778a8a258516643954abc7fbb42868f9530449dde23d89d`.
- `ops\worker_release\policy.py`: `a445e5614597a3b760b98f2051b0d586a2734568963c884bd400e9cc809c2d3c`.
- `ops\worker_release\production.py`: `5d94d6f364381141344b46bb3acdea41bbbb957c477a1d040b6e67c0c0867369`.
- `ops\worker_release\qualify.py`: `3d9ee8a151294cdc09b9d262e26c10070431fc1308fa8849063fa9f80b5c165f`.
- `ops\worker_release\README.md`: `115e1a4bd69d1a3011990732d6cfe534e615b0561864925b5842f553d4c2727c`.
- `ops\worker_release\worker_backend.py`: `01b8e2cc071b1cda36bf3a9d086670d21fcb58ec9aa3ad7160deb44631f6bb79`.
- `ops\worker_release\wrapper.py`: `bd571d401676b335ea90d3cbb85b0ab2b8241ecda7a73056c57cc14e81f56ba9`.
- `ops\worker_release\__init__.py`: `15af6578ac66205de7700060f5beee8fdc448be24589999e5a2e119f1f673cbc`.
- `ops\worker_release\__main__.py`: `244d891e14906ffa4b1af7f3b94d06b5895f7ff40c68016d5a8a1f7b06ff0b1f`.
- `ops\worker_release\tests\test_adapter.py`: `21656e278b5b778d1a40bc82cd4c60cada8432f5db2682e265d5c7d895e71153`.
- `ops\worker_release\tests\test_policy.py`: `5dc2eb80618712945ece69cbfc47a4541e5bf319863105cb89fc70a53adedfba`.

Complete dependency/configuration source certificate: `ops/worker-release-operations/63f1231f-e17e-4849-bd9e-733ff2ec479a/source-manifest.json`, SHA-256 `aa080920b9f9d34a7f4f5c0bcc993bcdf2aa17e46cd6756b3a8f02b4f4eebf80`. Baseline SHA `54446a3ba12b3458a5a1c47cdf0b60134ba70ac93ccdf8b1aafc1577bcb207ed`; hold evidence SHA `1f6f75c557d5c9fd8f6055c4588305d2e36213052f4a89bc83c2e37cd20ca4e5`. Dotenv content and raw Docker environments were not persisted.

## Required next steps

NO-GO for deployment. Separately authorize local diagnosis/correction and requalification of the Windows PowerShell command-resolution blocker; do not modify the candidate. Recheck idle state and full schedule margin, live clock, source and fingerprints before any independently approved attempt. If policy or bindings change, compute a new exact hash and obtain approval for that revision; never inherit an old approval.

After blockers are resolved, deployment requires **separate explicit approval for operation `63f1231f-e17e-4849-bd9e-733ff2ec479a`, exact policy hash `de45727a92a13571583c2d187f9b27eaafd0a02ebd13945422546117aa39054b`, and October 20 02:45–04:15 SGT**. If that proposal expires, it must not execute. No maintenance window has been scheduled, and neither production hold has been released.

Final live clock verification: October 20, 2026, **02:09:21 SGT** (18:09:21 UTC October 19). Draft policy hash unchanged; only the five listed draft files exist; no approval or invocation claims.
