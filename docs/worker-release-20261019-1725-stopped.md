# Worker release attempt — October 19, 2026, 17:25 SGT

**STOPPED before replacement. No deployment, rollback or automatic retry occurred.**

The authorized operation began at 17:25:18.805 SGT within the approved start range. Fresh qualification and initial production checks passed. The final availability gate failed at **17:40:46.681 SGT** with `STOP_NO_DEPLOYMENT: incomplete_diagnostic_evidence; attribution=unknown`. The preflight deadline had also elapsed by this result. The operation is closed and must not be rerun under this authorization.

## Images and production preservation

Previous and final worker image:
`sha256:13cf410886a3c8a2eb4a253aec699e0f3abd8c7ebfafd29704090bc0ee2d97d7`

Approved candidate, verified but **not installed**:
`sha256:80a60d48ec71610c4ee2bfa266b9759638a3a4efaff4309dc5968a4af979ca96`

Farmstead frontend remained:
`sha256:919faca08633110fad99e1b7cd651d40e7b1213d1d99cc4f0be7e796c5937e1c`

The read-only preservation snapshot at 17:41:58.875 SGT confirmed all eight production container fingerprints unchanged, all running, and all restart counts zero. All six configured health checks were healthy; Cloudflare Tunnel and Discord have no configured health checks. Image IDs, container IDs, mounts, networks and configuration evidence are retained in `ops/worker-release-20261019-1725/preservation-after-stop.json` and runtime snapshots. Worker task registrations were unchanged. No replacement command, installed-image marker or rollback marker exists.

## Availability evidence and stop decision

The public homepage probe process exceeded its 20-second hard deadline. It returned no HTTP status, response headers or Ray ID, and no classified transport result. This is incomplete diagnostic evidence, not a confirmed Cloudflare outage or confirmed origin failure.

- Public homepage: unknown HTTP result; diagnostic hard-process timeout, 20 seconds.
- Public `/api/v1/home?language=ta`: HTTP 200, 3.843 seconds.
- Internal frontend `/`: HTTP 200, 0.0034 seconds.
- Internal frontend `/api/v1/home?language=ta`: HTTP 200, 2.4914 seconds.
- Direct API `/api/v1/home?language=ta`: HTTP 200, 2.5939 seconds.

The approved policy fails closed for incomplete evidence. Its bounded retries for classified transient public failures did not apply. No worker change occurred, so this cannot establish a candidate worker regression. Cloudflare, network, tunnel and local probe-process causes remain unconfirmed. No availability retry was attempted after the stop.

Full sanitized evidence is retained in `availability-final-preflight.jsonl`, `failed-final-probe-summary.json` and `deploy-invocations.jsonl` under the operation directory.

## Fresh tests and preflight

All required local qualification passed:

- 387 worker regressions (24 deprecation warnings).
- 8 isolated PostgreSQL safety checks; no production access; disposable resources removed.
- 31 corrected guard tests.
- 8 exact-window tests.
- 158 remaining safety tests (197 baseline safety tests in total).
- 32 maintenance tests.
- 2 import-isolation tests.

Initial static preflight passed at 17:26:58.422 SGT; readiness completed at 17:27:43.185 SGT. Candidate and rollback images were verified. Corrected mount/configuration guards, process checks, queue isolation and initial health checks passed. No migration was required.

At the 17:27:43 checkpoint, active, reserved, ETA-scheduled, queued and unacknowledged task counts were zero. The expected 17:36 scheduled batch completed naturally by the 17:37:09 observation, with eight expected task types succeeding and no observed error signals. The final immediately-before-replacement idle gate was not reached because availability failed first. Initial zero counts must not be represented as a final replacement-time checkpoint.

## Discovery, coordination and services

Both new discovery paths remained disabled (`OTT_IDENTITY_REPAIR_ENABLED=false`, `OTT_MANUAL_DISCOVERY_PILOT_ENABLED=false`). Initial live inspection found no manual queue consumer; no consumer was started, no discovery task was dispatched, and registrations/configurations remained unchanged afterward. Existing legacy scheduled enrichment and reconciliation continued normally.

Games/frontend and September OTT holds were confirmed for the approved period and rechecked before final preflight. Neither hold has been released. Other-deployer coverage and no planned startup events were recorded through human attestation; this is not a global technical lock. The Windows recovery task and startup script remained unchanged, with no detected new execution or competing Docker mutator before the final gate.

## Database evidence and limitations

Production inspection used `REPEATABLE READ READ ONLY` transactions with explicit rollback. The attempt issued zero deployment database write statements and no migrations. Schema `c13a2026dream`, Texla identity and IMDb mapping remained intact; no new discovery states appeared. User, admin-audit, external-ID and release-date fingerprints remained unchanged.

Catalogue fingerprints did change during the interval while ordinary background jobs ran: movie count stayed 49,712, credits increased by 1, image references by 12, and OTT availability rows increased from 37,319 to 37,321. Movie and rating hashes also changed. These observations are consistent with scheduled work, but record-by-record transaction attribution was not established. This report does not claim every production database row stayed unchanged. Exact comparisons are retained in `database-preservation-after-stop.json`.

## Monitoring, rollback and next authorization

No candidate deployment timestamp exists. Post-deployment monitoring did not begin (zero healthy monitoring seconds), and rollback was neither required nor executed. Only read-only preservation checks followed the stop. A local report-writing launcher failure occurred afterward without executing its command; reporting was completed separately.

Future probe diagnosis/preparation and any new deployment attempt require separate authorization and a newly approved valid window. Do not retry this closed operation, activate discovery, perform catalogue repairs, or release either production hold automatically.
