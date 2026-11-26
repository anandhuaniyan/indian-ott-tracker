# Docker preflight diagnosis and manual safeguards resume readiness — 17 October 2026

**GO for a separately authorized worker-only deployment, subject to rechecking drift/idle-worker gates immediately before replacement. No deployment occurred in this investigation. Pilot execution remains unapproved; both discovery flags stay disabled.**

## Confirmed failure mechanism

Freshly reproduced original diagnostic `docker top indian_ott_api ax -o args`: exit1, empty stdout, stderr **`Error response from daemon: Couldn't find PID field in ps output`**. The arguments request only an args column, so the Engine cannot find the PID needed to map container processes. This is an Engine process-output parsing requirement, not evidence of an unhealthy application, permission issue or a general inability to use Docker top on Windows. Arguments are accepted by the CLI and passed to the Linux Engine's process inspection; the PID-free output is unusable by Docker.

Both `docker top indian_ott_api` and `docker top indian_ott_api -eo pid,args` returned exit0 with PID and command columns. The latter worked across all22 running containers in this environment. Full stdout, stderr, command, exit and UTC timestamps are retained in `docker-diagnostics.json`; the broader process inventory is retained in `queue-diagnostics.json`. No failed diagnostic was waived.

Docker Client29.8.2, API1.56, windows/amd64; context desktop-linux. Docker Desktop4.94.0 (241994), Linux Engine29.8.2, API1.56, linux/amd64 on WSL2. Composev5.5.1. Version, info, ps, Compose configuration rendering and live service inspections succeeded. Tracked production services were running and healthy where health checks exist; cloudflared/Discord have no configured checks. No Docker/Compose configuration, container, volume or network was changed in production.

## Intended gate and supported replacement

The original gate intended to establish that no dedicated manual-discovery consumer was running before installing inactive code. A queue length of zero cannot establish that; a worker may be blocked on an empty queue. Process command scans also cannot establish a worker's live dynamically adjusted subscriptions on their own.

Corrected gate combines:

1. All running Docker containers inventoried with `docker top <name> -eo pid,args`. Strict PID/header/row validation; absence, malformed output or any process invoking the manual app/queue fails closed.
2. Supported live Celery **inspection** calls `active_queues`, `registered`, `stats`. Each must reply from exactly the expected production worker hostname derived from its actual container. Missing/unexpected worker, wrong queue/routing, missing worker identity or registration drift fails closed. Inspection is not an application-task submission. It exchanges transient Redis pidbox/reply messages; it does not create a manual consumer, activate discovery, change schedules or modify PostgreSQL records. No `add_consumer`, purge, test-task, import or enrichment call was issued.
3. Process-local registry/schedule/feature inspection and read-only Redis EXISTS/LLEN checks. These corroborate consumer replies; they are not substitutes for them. An unavailable Celery response is NO-GO, never assumed safe.

Live expected worker was `celery@31f35fcc3b24`, reporting only queue/routing `celery`. Application registrations48 exactly match the expected business-task set; the process-local registry has57 entries including9 Celery built-ins. `movies.identity_repair` remains installed but disabled. `movies.manual_discovery_pilot` is absent from both normal live and process-local registrations. No manual consumer was found. Unrelated Dispatcharr Celery processes were observed during the complete Docker inventory; they were not modified and are not replies from the OTT broker.

Redis `ott.manual-discovery-pilot` list key is absent, length0; normal queued0 and unacknowledged0 at preflight. Redis transport does not maintain a RabbitMQ-style permanent queue declaration: absent list is reported literally, not mistaken for a proof of zero consumers. Live consumer inspection supplies that evidence. Existing scheduled enrichment uses unchanged default queue `celery`; normal57 registrations and beat schedule match baseline. Both `OTT_IDENTITY_REPAIR_ENABLED` and `OTT_MANUAL_DISCOVERY_PILOT_ENABLED` remain absent/off; broader reconciliation remains disabled. No automatic manual beat schedule exists.

This is a point-in-time operational check of the reachable production Celery worker and this Docker Engine, not a proof against arbitrary malicious/nonresponding external clients. Deployment must repeat the gate if state or the worker identity changes.

## Local checker correction and regression evidence

Local changes only; none is included in the already-approved candidate or installed in production:

- `ops/manual-pilot-deployment-20261017/diagnostics.py`: subprocess capture records command, stdout, stderr, exit code, time and timeout/spawn exception. Evidence is appended before raising. Both success and failure output are retained, with credential patterns explicitly redacted. Timeouts preserve partial output. An unwritable evidence path itself fails rather than silently proceeding. Process-table and live-queue validators fail closed.
- `common.py`: all Docker commands used by this checker go through the capture layer; sensitive resolved Compose/environment material is redacted in the command ledger while unredacted output is used only in memory for comparisons.
- `queue_gate.py`: compatible PID-preserving inventory plus the required exact live worker/queue/registry checks and disabled flags.
- `preflight.py`: replaces the original PID-free scan with the full queue-isolation gate. All previous image/configuration/database/idle-broker/drift checks remain present.
- `run_preflight.py`: supported future entry point captures the full preflight process stdout/stderr/exit, including Python validation failures, in `preflight-invocations.jsonl`. Docker command evidence is also retained in `diagnostic-commands.jsonl`. Run this entry point for future preflights; it cannot deploy anything.
- `test_diagnostics.py`:14 passing tests cover retained failing stderr/command/exit, timeout partial output, missing executable, success, malformed/empty/PID-free process output, forbidden manual process, missing Celery replies, manual queues, exact expected registrations and credential redaction. Initial host temporary-directory setup failed under the sandbox; using a unique workspace-local pytest temporary directory resolved that test-harness issue. All14 then passed; no test was skipped or waived.

The corrected **complete read-only production preflight passed**, followed by isolated requalification and closing live checks. Raw reproduction remains preserved even though the checker is now corrected. Previous stopped report is historical and was not rewritten as a success.

## Exact images, preserved baseline and rollback

Current production worker/rollback image:
`sha256:13cf410886a3c8a2eb4a253aec699e0f3abd8c7ebfafd29704090bc0ee2d97d7`.

Approved candidate, unchanged and not rebuilt:
`sha256:80a60d48ec71610c4ee2bfa266b9759638a3a4efaff4309dc5968a4af979ca96`.

The exact candidate inherits all current production layers/runtime settings. Full file comparison confirms only the approved two added service/worker modules, no changed/deleted source, requirements, migrations, assets or existing tasks. Reader's Corner, Dream Cast, Games, Instagram, OTT and Nginx functionality remains inherited. No image pull, build or retag took place in this diagnosis. Production historical Git revision remains unknown and is not inferred from workspace Git.

Correct Compose project `indian-ott-tracker`; production database `ott_tracker`, revision `c13a2026dream`. All8 tracked service IDs/images/start/restart/config fingerprints matched the approved observed baseline and remained unchanged through closing. Worker command stays `celery -A app.workers.celery_app.celery_app worker --loglevel=INFO`; default image API/migration entry command must never be substituted. Effective worker environment, user, mounts, network, read-only root and restart configuration match. Candidate Compose override affects only worker image/pull policy. No migrations are needed.

Rollback image exists and rollback Compose configuration renders correctly. Prepared future rollback command (NOT EXECUTED):

```powershell
docker compose -p indian-ott-tracker -f docker-compose.yml -f ops/manual-pilot-deployment-20261017/rollback-worker.override.yml up -d --no-deps --no-build --pull never worker
```

Corresponding candidate override is `ops/manual-pilot-deployment-20261017/deploy-worker.override.yml`. No temporary manual consumer is approved for this deployment; only the normal worker would be replaced after renewed explicit authorization. Normal tasks/schedules and both disabled flags must remain unchanged. No consumer start or discovery dispatch belongs in that release. The older342612… image is not the rollback baseline for this candidate.

## Fresh qualification

- **387 exact-image regression tests passed**,24 existing warnings,29.72seconds. The candidate ran with network disabled, synthetic SQLite/fake providers, disposable tmpfs media and read-only test mounts. Suite includes manual safeguards, previous identity/discovery, homepage, Dream Cast, Reader's Corner, Games/chess, Instagram and v1 regressions.
- **8 PostgreSQL safety checks passed again** in a new internal-only disposable synthetic database: undated commit/date preservation, UUID replay, second-row IMDb conflict rollback, advisory exclusion, concurrent drift preservation, NOWAIT row lock, concurrent external-ID writer lock, process-death rollback/release. Only the temporary QA database container/network were created and removed. No production service/container was restarted or rebuilt and no production database write test ran.
- **14 new checker tests passed** locally. Candidate digest is unchanged because these changes are only to local deployment tooling.

## Production preservation and background activity

Closing checks at2026-10-17T11:06:52UTC confirmed unchanged production runtime, verified queue isolation, zero new repair/pilot operation states and unchanged complete Texla row/IMDb mapping. API, frontend, worker, beat, PostgreSQL and Redis remained healthy, all restart counts0; unrelated running services unchanged. Read-only home/public checks passed during preflight; no movie detail page, rate-limited search or Dream Cast write path was opened.

Existing background automation was preserved. Worker logs since11:02:40UTC show scheduled operations/notifications/data-health and metadata enrichment, with no new discovery/manual task receipt and zero ERROR/CRITICAL lines in that observation. Metadata enrichment completed at11:06:32UTC with processed20, failed0 and cursor20861. Fingerprints changed across movies, credits, images, ratings and OTT availability; movie count stayed48,951, credits1,688,991→1,689,007, images984,948→984,959, ratings87,230 stable count and OTT37,257 stable count. These changes occurred alongside unchanged background workflows, not any task dispatched by this investigation. Field-level attribution of every background change was not performed; no global database-freeze or all-records-unchanged claim is made. External IDs, release-date records, users and administrator-audit ordered fingerprints remained unchanged.

No production INSERT/UPDATE/DELETE, migration, discovery task, enrichment job, consumer activation, schedule change, deployment, restart or automatic rollback was issued by this investigation. Standard Celery inspection control/reply transport and isolated synthetic test writes are explicitly distinguished from production application data writes.

## Resume decision and remaining limits

**GO for review/renewed authorization of the worker-only inactive-code deployment. Not permission to execute it.** Immediately before a later approved replacement, rerun `python ops/manual-pilot-deployment-20261017/run_preflight.py`, require exact image/worker/config matches, a quiet broker/worker and complete live inspection replies; stop on any failure or drift. Existing scheduled jobs may start after an idle snapshot, so perform the final idle check close to replacement and do not interrupt active work. Then a separately authorized release may use only the approved candidate override, preserve normal command/queues/env and monitor health at least10minutes, with prepared worker-only rollback on critical regressions. No ten-minute post-deployment monitoring was performed here because no deployment happened.

Dedicated manual broker-consumption execution remains disabled/unapproved. The absence of verified write-eligible Tamil candidates and requirements for any later pilot approval remain as documented in the safeguards report. Readiness does not authorize broad imports, automatic discovery, metadata corrections47997/47998, catalogue repair or a manual consumer.

Evidence directory: `ops/manual-pilot-preflight-diagnosis-20261017/` docker-diagnostics.json, queue-diagnostics.json, celery-live-inspection.json, pytest-diagnostics.txt, pytest-exact-image.txt, postgres-safety.json, closing-queue-isolation.json, closing-preservation.json, background-task-evidence.json, rollback-readiness.json, readiness.json. Full corrected-preflight command ledger and snapshots reside in `ops/manual-pilot-deployment-20261017/`.

**Stopped after diagnosis, local correction, qualification and readiness report. Await explicit authorization before worker-only deployment.**
