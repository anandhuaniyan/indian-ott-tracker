# Manual safeguards worker-only retry — STOPPED, 17 October 2026

**STOPPED before deployment.** The final live idle-worker gate detected real production work. No Compose replacement, rollback, build/pull, restart, task dispatch or schedule/flag change was performed. The active task was left undisturbed. No automatic retry or gate bypass occurred.

## Exact failed gate

Retained live Celery inspection at **2026-10-17T11:37:50.886742UTC**, successful diagnostic exit0, returned:

- Worker `celery@bb904dc08c2d`.
- Active task `tmdb.catalogue_reconciliation`.
- Task ID `701cf29d-3e41-4fe1-ba47-5ae1101e37af`.
- Acknowledged false; reserved list empty.

This is active work, not a malformed response or the previous bind-order false positive. `deploy.py` stopped at `STOP active/reserved work` before recording any deployment command. The task is an existing registered/scheduled catalogue reconciliation workflow; this attempt did not dispatch it. Earlier idle snapshots do not override a later active response. No assumption was made that it would finish immediately, no cancellation/pause/kill was issued, and the failed gate was not repeated. Application task arguments were excluded from the failure summary.

## Images and observed production baseline

Current worker image, unchanged by this attempt:
`sha256:13cf410886a3c8a2eb4a253aec699e0f3abd8c7ebfafd29704090bc0ee2d97d7`.

Approved candidate, **not deployed**:
`sha256:80a60d48ec71610c4ee2bfa266b9759638a3a4efaff4309dc5968a4af979ca96`.

Restored-worker baseline container `bb904dc08c2d94f0a4370ef59389c9bd3ba32e0e2e7f7f16868d709eb277de2e`, Compose project `indian-ott-tracker`. Fresh runtime/configuration fingerprint comparison used the previously verified post-rollback `runtime-final.json`, not the obsolete original worker ID. No production drift was found before the failed final idle gate. All tracked unrelated service identities/images/configuration remained as observed in that baseline. No production container was replaced by this attempt.

## Corrected guard validation

Only `HostConfig.Binds` list ordering is normalized. Every bind string retains source/destination/mode/options, and duplicate entries remain significant. Every other HostConfig field remains strict. The new full structured Mounts comparison normalizes list order only and retains **all** Docker-reported attributes, including Type, Name, Source, Destination, Driver, Mode, RW and Propagation. It does not reduce mounts to an incomplete subset or silently discard duplicate mappings.

All **31 guard/checker tests passed**:17 configuration tests (including the original four) and14 diagnostic tests. Source/destination/type/driver/mode/read-only/propagation/name changes and Privileged/NetworkMode/CapAdd/SecurityOpt changes fail. Missing replies, unsupported/malformed process tables, unexpected workers/queues and registration drift also fail closed. This local tooling correction does not change the approved candidate image. No other production-drift check was weakened.

## Other fresh preflight and qualification results

The full initial read-only preflight passed, followed by required isolated tests and another final runtime/configuration/image/queue/idle gate before mutation:

- Correct current/candidate/rollback image IDs verified, no build/pull. Candidate inherits current worker layers/runtime settings with exactly the two approved added manual service/worker modules and no changed/deleted existing files, dependencies or migrations.
- Effective Compose command, environment/credentials (compared only in memory), user, mount/volume identity, network and read-only/restart configuration matched. Candidate and rollback overrides render as worker-only changes with preserved normal worker command; no default API/migration CMD would be used. Rollback image/command available, not executed.
- **387 exact-image regression tests passed**,24 warnings,29.40seconds. All **8 isolated real-PostgreSQL safety checks passed** again in disposable synthetic QA; QA database/network removed. No production write test or task was run.
- Corrected `docker top -eo pid,args` inventory and live Celery queues/registrations/stats passed. Normal queue `celery`,57 total registrations (48 application plus9 built-ins), schedules unchanged. Dedicated manual queue list absent and no manual consumer. Manual task absent from normal worker registry.
- `OTT_IDENTITY_REPAIR_ENABLED` and `OTT_MANUAL_DISCOVERY_PILOT_ENABLED` remain absent/off; broader optional reconciliation flag false. These flags govern the newly approved correction/manual path. They do not mean all historically scheduled catalogue work is disabled: existing workflows were intentionally preserved, and the named catalogue task was active at the final gate.
- Read-only database verification: `ott_tracker`, migration revision `c13a2026dream`; no migration required, no new repair/pilot state, Texla identity preserved and Tamil SELECT-only search returns47999. No database write, import or metadata correction was issued by this attempt. Existing background automation remained free to run; no global database-freeze claim is made.
- Homepage and `/api/v1/home?language=ta` returned HTTP200 during initial preflight. Services were healthy where health checks exist. Those successful preflight results are not represented as post-deployment monitoring.

## Outcome and remaining limits

**Deployment did not occur.** No post-deployment ten-minute monitoring was started, because the final preflight failed before replacement. No rollback was needed or executed. The production worker remains on13cf…; the safeguards candidate remains undeployed. No code or configuration was changed to work around active production work.

A future attempt requires a separately authorized fresh quiet-window preflight after the active task has completed normally. It must verify both active/reserved work and broker counts immediately before replacement, preserve all existing schedules and stop on another failure. This attempt does not authorize polling until the failed gate turns green, killing the task, disabling schedules, consuming the manual queue or applying any movie repair. No continuation/deployment was scheduled.

Evidence: `ops/manual-pilot-retry-deployment-20261017/` idle-gate-failure.json, diagnostic-commands.jsonl (captured/redacted stdout/stderr/command/exit), preflight-invocations.jsonl, preflight-static-pass.json, runtime-before.json, queue-before-replacement.json, registry-before.json, database-before.json, pytest-checkers.txt, pytest-exact-image.txt, postgres-safety.json and final-report.json.

**Stopped. Await separate authorization before any further deployment attempt or discovery pilot.**
