# Controlled worker-only attempt — STOPPED, 18 October 2026

**STOPPED at 2026-10-18T14:02:06.972855+08:00. No deployment command was issued. No worker rollback, restart or service replacement occurred.**

## Failed gate and exact drift

Initial clock checks agreed: 14:00:14 SGT, before the authorized primary window. The fresh run used the approved 14:12:00–14:12:45 replacement-start guard, leaving initial verification through 14:15:15. The fallback was not authorized or selected.

The first full-preflight production comparison failed at line 5 with `AssertionError: STOP: production drift`. Exit code 1, complete command, stdout and stderr were retained in `preflight-invocations.jsonl`. The pass marker was invalidated before checks and remains false. No retry or pass-marker bypass occurred.

Read-only inspection after stopping identified exactly one differing tracked service, **frontend/Nginx**:

- Approved baseline container: `b0ff19bbb84bb662633bc201bb4b5e6d92eb28ad973c0d7113b8467befd471a4`.
- Observed container: `e11fdc9bac4750d50309aec32e75e99a8a91efe5a50668b1a9737a87f58113ff`.
- Approved image: `sha256:78b0b27e04e9da08c36f5cc3654a7f95e240d2ddaf9e744a42974c50372031f0`.
- Observed image: `sha256:4d0f1a4309190c1526e13360c8e27b3ec484bd0fc420e55ffd18a586ab0dc094`.
- Observed start: **2026-10-18T13:57:57.549655+08:00**, after the qualification baseline and before this attempt's first clock check.
- Aggregate configuration/mount/network fingerprint differs. This proves a real image/container replacement; it is not the previously corrected mount-order false positive. Individual configuration differences, image source contents and deployment actor/cause were not investigated or assumed.

The other seven tracked runtime records matched the approved qualification snapshot, including worker, API, beat, PostgreSQL, Redis, Tunnel and Discord. The newer frontend was preserved without modification. Its observed health is `healthy`. No deployment conflicts were bypassed or newer source overwritten.

## Exact worker images and tests

Previous and final production worker: `sha256:13cf410886a3c8a2eb4a253aec699e0f3abd8c7ebfafd29704090bc0ee2d97d7`.

Approved candidate, **not deployed**: `sha256:80a60d48ec71610c4ee2bfa266b9759638a3a4efaff4309dc5968a4af979ca96`.

Worker remains container `e787345e072bebd0e6b6d6030c0a53bf36b705d260c566274447746b1cce3655`, health `healthy`, RestartCount `0`. Docker environment inspection found both `OTT_IDENTITY_REPAIR_ENABLED` and `OTT_MANUAL_DISCOVERY_PILOT_ENABLED` absent/off. The candidate image digest was verified by image inspection and used only in isolated QA, without rebuilding it.

Fresh results for this attempt:

- **387 regression tests passed**, against the exact candidate, using synthetic SQLite/fake providers and no external network.
- **8 PostgreSQL safety checks passed**, in a disposable internal-only synthetic `discovery_qa` database. QA resources were cleaned up.
- **31 corrected diagnostic/mount/queue guard tests passed**.
- **8 authorization-window boundary/timezone tests passed**, including the 14:12:45 cutoff and rejection of fallback/expired times.
- **54 monitoring/policy integration tests passed**, with Docker/HTTP/rollback mocked.

Approved host-source manifest was verified before copying to a fresh run. Only authorized run/baseline paths, replacement-start window/tests and report timing/path labels were adapted; the old closed attempt and its evidence were preserved.

## Checks not reached and preservation

The mandatory stop occurred before image-source comparison, live Celery task/consumer/backlog inspection, production database/schema reads, rendered rollback checks and paired public/internal-origin probes in this run. Do not interpret earlier qualification results as fresh passes for those gates. Current queue counts and live manual-consumer state were **not freshly established** after this stop.

No application task, import, repair, enrichment, queue consumer or schedule change was dispatched. No production SQL writes, migrations, media changes, Compose mutation, Docker service restart/build/pull or Cloudflare change occurred. Production database verification was not reached; preservation evidence is that this attempt issued no production SQL write/migration, not a claim that normal scheduled background activity stopped. Synthetic QA database writes were isolated from production.

Public/internal-origin availability and ten-minute post-deployment monitoring **did not start**. No candidate live-health qualification is claimed. No rollback was necessary or executed. The authorized window was not used and no automatic move to a fallback or retry was made.

## Required next step

**NO-GO pending reconciliation of the newer frontend release and explicit approval of an updated production baseline.** The one controlled attempt is stopped. Do not simply replace the baseline fingerprint, ignore the frontend, or rerun this attempt under the existing authorization. Any future attempt requires reconciled drift, a separately authorized valid quiet window, fresh complete gates and preserved newer functionality.

Evidence directory: `ops/manual-pilot-cloudflare-deployment-20261018/`, including authorization/source-setup records, failed preflight output, exact drift and observed runtime, isolated test results and `final-report.json`. No production deployment timestamp exists for this attempt.
