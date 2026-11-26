# Manual discovery safeguards deployment — STOPPED, 17 October 2026

Fresh preflight failed at the dedicated-manual-consumer process inventory gate. No deployment occurred. No retry or bypass of the failed gate was attempted.

Failed command: `docker top indian_ott_api ax -o args`, exit1. Python subprocess raised CalledProcessError at preflight.py line38. The harness captured stderr in the exception but did not persist it, so the underlying Docker diagnostic is unknown; this report does not claim an unsupported flag, engine defect or permission problem as a confirmed cause. Failure to obtain process inventory means absence of a manual consumer was not fully established. Broker queue length alone does not prove absence of consumers. Resolve this read-only inspection failure in a separately authorized fresh preflight; do not remove the gate or infer a pass.

## Confirmed before the failure

- Current worker image `sha256:13cf410886a3c8a2eb4a253aec699e0f3abd8c7ebfafd29704090bc0ee2d97d7` remains installed; approved candidate `sha256:80a60d48ec71610c4ee2bfa266b9759638a3a4efaff4309dc5968a4af979ca96` was NOT deployed.
- All8 baseline container IDs/images/start times/restarts/configuration fingerprints matched previous verified production; running/healthy where health checks exist. No drift detected up to this point.
- Candidate and rollback image IDs exist locally. Candidate inherits current worker layers/runtime configuration; full source comparison found exactly the approved two added manual service/worker files, no modified/deleted files or migrations. No build or pull performed.
- Effective Compose worker command/environment/user/read-only mode/restart/network/mounts matched production. Candidate override changes only the worker image/pull policy. Existing worker command explicitly runs normal Celery, avoiding image API/migration startup. Worker-only deployment/rollback override files were prepared locally, neither executed.
- Normal57 Celery registrations and beat schedule matched baseline. Existing identity correction flag and new manual flag both absent/off. Manual task not in normal worker registration.
- Read-only Redis check: normal queued0, unacknowledged0, manual queued0. No broker control message, consumer creation or task dispatch.

## Work not reached and preservation limits

Fresh database revision/health/full-row preservation checks after the failed gate were NOT reached; historical database evidence is not represented as a fresh pass. No SQL write or migration issued; this attempt did not reach its database-read stage. Isolated regression/PostgreSQL reruns were NOT started after static preflight failed. Previous candidate qualification remains387 tests and8 isolated PostgreSQL checks, but those are historical results, not reruns in this attempt. Public verification and ten-minute post-deployment monitoring did not start. No deployment, production restart/replacement, queue activation, schedule modification or rollback occurred. All production source/configuration/data remains unmodified by this attempt; existing normal background workflows were not frozen.

Outcome **STOPPED**. Original production worker remains on13cf…; discovery remains disabled. Next step is diagnose the read-only Docker process-inspection failure and rerun the entire fresh preflight, tests and safety checks under renewed continuation authorization before any worker replacement. Evidence: `ops/manual-pilot-deployment-20261017/runtime-before.json`, `registry-before.json`, `broker-before.json`, `stopped.json`, preflight.py and prepared override files.
