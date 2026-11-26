# Robust homepage health checks — local qualification, October 19, 2026

**GO for fresh deployment preparation. No deployment or scheduling authorization is implied.** The corrected checker is locally integrated and qualified. Execution remains blocked until separate approval, a valid future window and fresh operational preflight. No maintenance window was selected or scheduled.

No production deployment, replacement, restart, rebuild, migration, database-record write, application-task dispatch/cancellation, discovery activation, queue change or Cloudflare modification occurred. Both production holds remain unreleased. The earlier stopped operation remains closed; no automatic retry or deployment was armed.

## Integration and exact source changes

The actual latest deployment paths were traced, not inferred from a prototype:

- `ops/worker-release-20261019-1725/preflight.py` and `deploy.py` use `require_preflight_availability` from `availability_guard.py`.
- `monitor.py` uses the same guard with `stage='post'`, preserving critical-worker checks and the existing one-shot conservative worker rollback boundary.
- Readiness and restored-worker observation also use the shared paired capture. No rollback or production entrypoint was executed during qualification.

Changed existing local files:

1. `ops/availability-investigation-20261018/capture_probe.py`: the serialized child now includes the new complete-response validator. Both local public probes and existing-container origin probes execute that same implementation. Hard-process failures preserve the last sanitized phase frame, HTTP evidence already received, null exit semantics and diagnostic failure. No raw body or stderr content is saved.
2. `ops/worker-release-20261019-1725/availability_guard.py`: policy is `paired-origin-public-complete-v2`; successful 200 acceptance requires complete response, `complete-http-app-v2` validation, completion phase and phase-history evidence. Legacy prefix-only success or missing completion evidence fails closed. Independent two-public/three-origin checks, worker checks before and after probes, bounded retries, critical rollback, origin confirmation and conservative persistent-public-failure handling remain intact.
3. `ops/worker-release-20261019-1725/test_monitoring.py`: simulated healthy evidence now carries the stronger completion/phase certificate. The budget assertion checks an 18-second child request allowance inside the unchanged 20-second process cap. Existing safety assertions were preserved.

New shared implementation: `ops/availability-investigation-20261018/robust_probe.py`. Additional qualification, raw-HTTP tests and read-only inspection scripts/evidence are in `ops/robust-homepage-health-20261019/`.

The old 17:25 source manifest was deliberately **not rewritten**. Its mismatch now accurately identifies the three authorized local edits; the new validator is additionally hashed. Historical journals, failed probes, operation-closed marker and reports remain evidence. A future release preparation must produce a newly reviewed source manifest and fresh operation directory, never reopen this stopped attempt.

## Complete-response acceptance

The probe performs anonymous GETs only to the existing allowlisted paths. It does not load page assets, full movie pages, authenticated routes or Dream Cast. HEAD is not substituted for body validation.

It consumes the complete framed response, with a **256 KiB ceiling**, verifies advertised content length, handles chunked termination, rejects short bodies and ambiguous length/transfer-encoding combinations, requires complete header termination and rejects header-parser defects. Unexpected content encoding is rejected; the client explicitly requests identity encoding. A valid Content-Length or chunk terminator defines response completion; waiting for a separate TCP disconnect is unnecessary.

Homepage acceptance requires strict UTF-8, the expected doctype and balanced known SPA shell structure, one html/head/body structure in order, closing HTML, the **OTT Tracker title**, the **root mount element** and a **local `/assets/*.js` module**. Missing application markers, truncated HTML after 2 KB, broken closing structure and wrong application shells are rejected. This is a validator for the known generated shell, not a general HTML5 validator or browser feature certification. API responses require a complete JSON object and correct content type; this is not full API-schema validation.

Bodies stay in bounded memory. Only byte count, framing/completion status, validation result and recognized error labels are retained. Authentication cookies, credentials, arbitrary response text, redirect secrets and raw exception content are not persisted. Headers retain only validated allowlisted values, including Ray IDs when present.

## Deadline and diagnostic behavior

The outer subprocess ceiling remains **20 seconds** for public and internal-origin probes. It covers child execution, imports/Docker exec overhead, transport, validation and reporting. The child has an **18-second cumulative work budget**, with remaining-time socket limits, leaving reporting headroom. No deadline increase was made. DNS may still block beyond its cooperative deadline; the independent process cap remains authoritative and fails closed.

Flushed safe progress records distinguish process startup, DNS, TCP, TLS, request send, first status-line wait, header parsing, body read, validation and completion. They retain timestamp, elapsed phase events, HTTP status when headers are complete, sanitized headers/redirects/Ray ID, body byte count, transfer/completion flags, safe error category and normal/outer process exit codes.

- DNS or TCP/TLS stalls can be localized by the last phase even if the parent must terminate the child. A hard kill remains a **diagnostic uncertainty**, not an invented DNS/Cloudflare error.
- Waiting for the status line is distinguished from receipt/parsing of header lines. This is application-level evidence, not a packet capture: a stalled partial status line cannot prove precisely when the first wire byte arrived.
- Incomplete headers, body framing/truncation, transport errors, invalid HTML/JSON, and completed transfers exceeding the child deadline remain failures. HTTP 200 never overrides those failures.
- Cloudflare 403/1010 and 502/503 retain their status, safe error label and Ray ID. Public/origin comparisons distinguish observed failure scope; they do not automatically establish whether Cloudflare edge, tunnel, route or client caused it. A 403/1010 alone does not establish unhealthy origins.
- Missing frames, nonzero process exit, timeout or incomplete diagnostic evidence cannot qualify production. Worker failure still immediately requests rollback; repeated origin failure and unresolved persistent public failure follow the unchanged conservative policy. No automatic deployment retry was added.

The original October 19 timeout's exact cause remains unknown. This integration improves future evidence and fixes confirmed acceptance weaknesses; it does not retrospectively prove a Cloudflare or worker fault.

## Final validation

The complete checker qualification passed **twice**, each repetition in the established separate-process groups:

- **197 existing safety tests**, including corrected Docker drift/mount/process guards, exact-window checks and actual preflight/monitor/rollback policy simulations.
- **32 maintenance-window tests**.
- **2 import-isolation tests**.
- **20 earlier diagnostic/prototype tests**.
- **54 new integrated complete-response/phase tests**.

**Total: 305 passes per repetition**, including every test from the previous 251-test qualification. New cases include raw localhost HTTP responses, truncation after 2 KB, missing application markers/closing structure, missing header terminator, malformed headers, complete/truncated chunked responses, ambiguous framing, empty error bodies, connection-close responses, safe redirect rejection, 403/1010/502/503, complete/invalid API JSON, slow complete responses, deterministic before/after-deadline completion, DNS/TLS/connect failures, missing phase/completion evidence, both preflight and post-install fail-closed decisions, and Windows subprocess execution/timeout semantics. Actual local child termination is tested with a short test-only cap; separate assertions retain the production 20-second cap. Existing cases cover persistent public failures, independent origin failures, critical worker failures and one-shot rollback behavior.

Intermediate local failures were investigated rather than suppressed. Restricted-sandbox localhost connections initially raised PermissionError; the same local-only tests ran with the required socket permission. A new phase tracer initially mislabeled chunk-reading failure as header failure; header instrumentation was limited to the actual header phase. Repetition also exposed Windows clock quantization (an 80 ms delayed response measured 78 ms); the non-policy timing assertion now has a small tolerance, while deterministic deadline acceptance/rejection assertions were added. Production deadlines and safety decisions were not relaxed. The timing-failure output is retained separately alongside final passing results.

The exact unchanged candidate additionally passed **387 worker regressions** (24 existing deprecation warnings) and **8 PostgreSQL safety checks**. These ran in disposable isolated QA containers/network with synthetic data, not production services/databases/volumes. The PostgreSQL checks include transaction rollback, uniqueness/conflicts, advisory lock exclusion, concurrent metadata preservation, NOWAIT row-lock behavior and process-death recovery. QA database/container/network removal commands exited 0. No production image was built or changed.

## Read-only release preparation evidence

Candidate image verified unchanged and available:

`sha256:80a60d48ec71610c4ee2bfa266b9759638a3a4efaff4309dc5968a4af979ca96`

Running production worker and available rollback image:

`sha256:13cf410886a3c8a2eb4a253aec699e0f3abd8c7ebfafd29704090bc0ee2d97d7`

All eight production runtime/configuration fingerprints matched the post-stop baseline. Existing registry and schedule evidence matched: **57 registrations**, 48 application tasks. Both new discovery flags remained off; the manual task remained absent from normal worker registration; identity repair remained unscheduled. Live consumer inspection showed only **`celery`**, **no manual consumer**, and the dedicated manual Redis list absent/length zero. The full supported process inventory also passed.

Celery inspection used normal transient broker control/reply traffic; no application task was dispatched, no consumer was created and no production PostgreSQL record was written. Existing scheduled jobs were not paused. This is point-in-time evidence, not an exclusive technical lock or a new deployment-time idle certification.

Final-source paired GETs all returned **200**, complete and validated:

- Public homepage: 2,120-byte complete document, **0.187 s**.
- Public homepage API: complete JSON, **3.609 s**.
- Internal frontend: complete application document, **0.004812 s**.
- Frontend-proxied API: complete JSON, **3.160833 s**.
- Direct API: complete JSON, **3.085245 s**.

These are request durations for a small point-in-time sample, not ten-minute candidate production monitoring. The candidate was not installed. No full database-content preservation audit or new deployment window was attempted.

Both coordination chats were read without messaging or releasing their holds. Latest accessible confirmations from **Add OTTTracker Games section** and **Reconcile September 2026 OTT Movies** keep their indefinite production holds active until explicit human release; both chats were idle with no later release recorded. Pending Games work and September corrections remain parked. This review does not extend an expired exact-time maintenance authorization or replace coverage confirmation for a future window.

## Evidence and next required authorization

Evidence: `checker-results.json`, `pytest-*.txt`, `checker-results-timing-failure.json`, `pytest-timing-failure.txt`, `pytest-exact-image.txt`, `postgres-safety.json`, `qa-commands.jsonl`, `read-only-verification*.json`, `final-paired-probes.json`, `source-changes.json` and `qualification-summary.json` in the new qualification directory. Diagnostic command capture redacts credentials; raw bodies are withheld.

Remaining limits: historical timeout attribution is unresolved; application-shell and 256 KiB assumptions must be reviewed if frontend/API representations change; no candidate production monitoring occurred; no future window is authorized. A future preparation needs fresh fingerprints, live idle/backlog checks, release-owner coverage, new reviewed source hashes, health evidence and explicit window approval. **Stop here. Do not deploy, schedule, activate discovery, run repairs or release either hold without separate authorization.**
