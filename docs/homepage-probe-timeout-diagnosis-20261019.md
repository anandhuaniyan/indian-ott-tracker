# Public homepage probe timeout investigation — October 19, 2026

## Recommendation and confirmed outcome

**NO-GO for deployment. GO for further local monitoring qualification only.** No new maintenance window is proposed or scheduled. The stopped 17:25 operation remains closed. No production deployment, replacement, restart, database statement, migration, application-task dispatch, cancellation, discovery activation, queue/schedule modification or Cloudflare change was performed. Neither production hold was released.

The historical failure's exact transport stage and root cause remain **unknown**. The confirmed mechanism is the parent terminating its probe child after a 20-second whole-process deadline, without a retained header/progress frame or final transport result. Current successful probes do not retrospectively attribute that event to Cloudflare, IPv6, DNS, Windows, the origin or the worker. No confirmed worker regression appears in the reviewed incident evidence.

Two independently reproducible monitoring weaknesses were found: equal socket/process budgets leave no reserved reporting time, and a 2 KB prefix check can accept an incomplete homepage. Neither is proven to have caused the historical stall. A diagnostic-only phase tracer and unintegrated complete-response prototype were prepared locally; production release scripts and the approved candidate were not modified.

Evidence is under `ops/homepage-probe-diagnosis-20261019/`. The earlier failed records remain unchanged.

## Exact execution and timeout semantics

`ops/worker-release-20261019-1725/availability_guard.py::paired_capture` submits five concurrent probes. Each calls shared `capture_probe(url, request_timeout=20, process_timeout=20)`. The public homepage command is a local Python child:

`[sys.executable, '-B', '-c', availability_source + progress_callback + probe_call]`

The source is `ops/availability-investigation-20261018/availability.py`; it performs anonymous `http.client.HTTPSConnection` GET `/` with `User-Agent: OTTTracker-readonly-health/2`, `Accept: */*`, `Connection: close`. It does not fetch scripts, posters, CSS or other page assets. It does not use a browser or application page route that invokes Dream Cast. Internal probes instead launch `docker exec indian_ott_api python -B -c ...` with the same source.

The authoritative 20-second cap is `subprocess.run(..., capture_output=True, timeout=20)` around child execution. It includes process startup/imports, DNS, address attempts, TCP, TLS, HTTP headers, response-prefix reading and JSON reporting. It is not a connection-only timeout and not a full-page browser-load timeout. Python process creation itself is not guaranteed preemptible by the subprocess timeout on every platform; the recorded whole-process observation was 20 seconds.

The separate `HTTPSConnection(timeout=20)` sets blocking socket operation timeouts, not one cumulative end-to-end deadline. DNS may block independently; sequential address attempts and successive reads can each consume time. The outer process cap still bounds the parent wait. Equal values mean a socket timeout starting after child startup can lose the race to the parent kill, preventing final classification. This architectural race is established by inspection; the historical event is not proven to have been a socket timeout.

Header progress is flushed immediately after `getresponse()` returns, before `response.read(2048)`. On hard timeout, the parent searches captured stdout for that sanitized progress JSON. The failed homepage record has no such frame. Therefore **no completed-header evidence was retained**. A body-read-only explanation is less supported than a pre-header stall, but startup/DNS/TCP/TLS/header receipt, output delivery and process scheduling cannot be distinguished retrospectively. It would be inaccurate to say the server never received the request or that headers definitely never arrived.

No raw child stderr or stack at the failure instant was retained. The recorded null process exit is intentional: there was no normal exit or classified curl timeout. The decision `STOP_NO_DEPLOYMENT: incomplete_diagnostic_evidence` was correct under the approved fail-closed policy.

## Historical correlation: 17:39:45–17:41:15 SGT

Read-only Docker log commands used UTC `2026-10-19T09:39:45Z` through `09:41:15Z`; all four exited 0. Sanitized timestamp/method/path/status/signal projections are in `evidence.json`.

- Tunnel: **zero retained log entries** in this interval. Unlike October 18, there is no captured simultaneous tunnel-timeout evidence for this stop. Log silence does not prove every connection was healthy.
- Frontend/Nginx: **25 entries**, observed request statuses all 200. `/index.html` responses include 17:40:26.856897 and 17:40:27.938370; homepage API responses include 17:40:29.343171 and 17:40:30.386799. Other requests and periodic health checks coexist. These logs lack a unique probe correlation ID, so the extra index response cannot be assigned conclusively to the failed public probe. Existing normalized paths also obscure the original `/` versus rewrite.
- API: **23 entries**, observed request statuses all 200, including health and homepage API requests. No captured error signal.
- Worker: **zero retained log entries** for this narrow interval. This is not a claim of zero activity across the entire operation.

The earlier October 18 rollback is a separate incident: four tunnel connections timed out around 02:14:04–05 SGT, internal health/static checks remained available, and tunnel errors continued after rollback until approximately 02:16:29–36. Its original failed public response was not retained. That evidence supports a tunnel-reachability hypothesis for October 18, but cannot explain October 19 without new evidence. Existing Nginx error-detail limitations and lack of historical host/resource telemetry remain.

## Fresh public and origin comparison

Fresh collection began about **17:51:57 SGT**. Anonymous curl requests used an 18-second request cap, 8-second connection cap and unchanged 20-second outer process cap. No redirect following was enabled: redirect status/headers would be retained and could not pass as 200. All sampled responses were direct 200s, redirect count zero, TLS verification successful and process exit 0. Bodies were discarded; only sanitized headers and timing fields were saved.

- Public homepage GET: DNS 0.016851 s, cumulative TCP connect 0.179572 s, cumulative TLS completion 0.351655 s, first byte 0.967781 s, complete response 0.967860 s; **2,120 bytes**.
- Public homepage HEAD: first byte 1.000102 s, total 1.000185 s, no body.
- Forced IPv4 homepage GET: first byte 0.269670 s, total 0.269791 s; 2,120 bytes.
- Forced IPv6 homepage GET: first byte 1.045237 s, total 1.045317 s; 2,120 bytes.
- Public homepage API GET: first byte 1.333918 s, total 1.335687 s; **78,039 bytes**.

Timings above are curl cumulative milestones from request start, not independent stage durations. Header evidence includes Cloudflare Ray IDs; differing observed edge suffixes and IP paths are recorded, not treated as proof of a routing defect. This is a small diagnostic sample, not percentile/uptime certification.

The existing Python probe also returned 200: public homepage 1.078 s, public API 1.687 s, internal frontend 0.0037 s, frontend-proxied API 1.1586 s, direct API 1.148 s. These Python observations still use the existing prefix check, not full transfer verification.

Six additional phase-traced public Python requests (three homepage, three API) completed with exit 0. They retained flushed DNS begin/end, TCP begin/end/address family, TLS begin/end, headers begin/end/status and body-prefix begin/end. Homepage outer durations were **1.109, 0.172 and 0.594 s**; API outer durations **1.578, 1.516 and 1.859 s**. All six selected a reachable IPv6 address. Measured outer overhead beyond probe duration was roughly 0.078–0.094 s, with no reproduced startup stall. `phase-traces.json` retains the individual milestones. Header completion timing is not exact wire-level first-byte timing; curl supplies the separate first-byte measurements.

DNS currently resolves two A and two AAAA records. Forced IPv4 and IPv6 both worked. `HTTP_PROXY`, `HTTPS_PROXY`, `ALL_PROXY` and `NO_PROXY` are absent in the inspected environment. The Python `http.client` probe does not use an automatic environment/WinHTTP proxy handler. No proxy settings, DNS configuration, address preference or Windows security settings were changed. An intermittent address-route issue, resolver delay, OS scheduling stall or packet loss remains possible, not confirmed. No packet capture or retrospective system-level stack evidence exists.

## HEAD, GET and complete-response safety

HEAD is useful supporting evidence but cannot replace GET: it omits response-body delivery and can have different edge/origin behavior. Current HEAD and GET both return 200; that does not guarantee they behave identically under failure. The existing GET does not wait for a browser page load or unnecessary assets. It waits for 2,048 bytes or response termination, and can block there if a partial body stalls.

More significantly, it can stop too early. A new regression characterization supplied HTML longer than 2 KB, declared a larger content length, then truncated the body after 2,100 bytes. The existing probe returned status 200 with no error because its prefix was valid. A genuinely incomplete homepage can therefore pass. This does not explain a record with no retained headers, but is a confirmed independent validation gap.

`complete_response.py` is an **unintegrated local prototype**, not a release-tool change or historical-timeout fix. It wraps the existing anonymous probe, consumes the whole framed response with a 256 KiB ceiling, verifies advertised content length, requires the current static HTML closing marker, and parses a complete JSON object for the API. It retains only body size/completion and the existing sanitized prefix classification; no body is written. Partial/oversized/invalid representations fail closed. Chunk/framing exceptions remain failures.

It reserves reporting headroom using an 18-second socket/body budget under the existing 20-second outer cap; no process-budget increase is proposed. A blocking resolver/read can still exhaust the outer cap, so hard-process failures must remain unverified, never silently converted to a successful response or confirmed transport timeout. The prototype's byte ceiling and static-document marker need review against future frontend/API sizes before integration. It is not full application-schema validation or browser feature certification.

Two separately bounded live prototype GETs returned 200 with verified complete bodies of 2,120 and 78,039 bytes, respectively. This validates the prototype against current public representations only. It was not installed into preflight/monitor scripts, tested as a production rollback controller, or used to reopen the stopped operation.

## Local files and validation

Only new files in `ops/homepage-probe-diagnosis-20261019/` and this report were added for this investigation:

- `collect_diagnostics.py`: bounded curl timing/header capture, DNS/proxy-presence inventory, sanitized historical Docker logs and worker identity/flags.
- `phase_trace.py`: child-process-only transport instrumentation, 20-second hard cap, flushed safe phase frames.
- `complete_response.py`: unintegrated complete-response prototype described above.
- `test_probe_diagnosis.py`: 20 cases covering the existing truncated-prefix gap, complete HTML/JSON, truncated/incomplete bodies, read timeouts, reset/incomplete-read errors, pre-header timeout/DNS/connect failure, HTTP 403/502/503, byte ceiling and body deadline.
- `run_tests.py` and `verify_prototype.py`: local qualification and bounded anonymous prototype verification.
- Sanitized JSON evidence, incident inventory, original failed local test output and passing qualification outputs.

**Complete checker qualification ran twice, each with 251 passes:** 197 existing safety tests (including corrected Docker guards and integrated Cloudflare-aware monitoring), 32 maintenance-window tests, 2 import-isolation tests and 20 new diagnostic tests. Existing cases include persistent public timeouts, Cloudflare-like 403/502/503, transient recovery, actual repeated origin failure, missing diagnostic evidence, worker/registration failures and conservative rollback boundaries. No safety assertion was removed or relaxed.

The first new runner mistakenly collected two historical `test_release_window.py` modules in one pytest process and failed during collection with `import file mismatch`. This is a local runner composition error, not a worker fault or recurrence of the fixed sibling `collect` resolution defect. Its output is retained in `test-results.json` / `pytest-complete-1.txt`. The runner was corrected to use the established separate-process groups; assertions, test files and import modes were unchanged. Both complete repetitions then passed. One inline prototype invocation also failed local shell quoting before any HTTP request; the saved-script invocation succeeded. Neither failure initiated production changes.

The 387 worker regressions and 8 isolated PostgreSQL checks were passed during the preceding 17:25 operation and were **not rerun here**: no worker/application/schema change was made. All **37 qualified source hashes** match the closed operation's manifest. Both approved image IDs exist and match exactly; no build, pull, retag or image modification occurred.

## Recent interruption classification and resolution status

The local inventory retains the relevant stopped/rollback/status reports. Status-only reports are not counted as additional replacements or failed candidate releases.

- **October 17 Docker diagnostic stop — test/diagnostic harness failure.** PID-free `docker top ... ax -o args` caused Engine PID parsing failure. Subsequently reproduced and resolved with `-eo pid,args`, strict diagnostics and live queue inspection. Corrected tests pass. Original report: `manual-discovery-safeguards-deployment-20261017-stopped.md`.
- **October 17 configuration rollback — test/guard harness failure.** Identical bind mappings appeared in reordered lists; exact-list comparison triggered rollback. Order-independent attribute-preserving checks resolved this false positive; genuine configuration drift still fails. Report: `manual-discovery-safeguards-deployment-20261017-rolled-back.md`.
- **October 17 retry stop — active Celery task.** Legitimate catalogue reconciliation was active, so replacement was correctly withheld. The particular task's completion was investigated later; the requirement for fresh final idle checks remains and must not be waived. Report: `manual-discovery-safeguards-retry-20261017-stopped.md`.
- **October 18 02:14 rollback — public availability failure, attribution open.** Confirmed concurrent tunnel timeouts; original failed HTTP evidence missing. Observability/decision improvements were implemented and tested subsequently, but historical cause remains unresolved. No confirmed worker regression. Report: `manual-discovery-safeguards-deployment-20261018-rolled-back.md` and the separate Cloudflare investigation.
- **October 18 14:02 stop — real production drift.** Frontend replaced by the Chess image before preflight. Later Chess/premium/Farmstead reconciliation resolved the known baseline changes, not by disabling drift detection. Report: `manual-discovery-safeguards-cloudflare-deployment-20261018-stopped.md`.
- **October 18 19:14 stop — expired window plus additional real frontend drift.** Later premium/Farmstead reports reconciled the new images. That expired authorization remains closed. Report: `worker-authorization-expired-drift-stopped-20261018.md`.
- **October 18 20:10 stop — release coordination missing.** This is an additional coordination category, not a worker or HTTP fault. Later explicit holds/owner attestations resolved the recorded coverage gap; future releases still require valid coverage. Report: `coordinated-worker-deployment-20261018-stopped.md`.
- **October 18 20:30 and 22:10-window resumptions — expired maintenance/start deadlines.** No replacement. Confirming a hold or asking to continue did not extend the deadlines. Reports: `coordinated-worker-hold-confirmed-expired-20261018.md`, `worker-release-20261018-2210-expired-20261019.md`.
- **October 19 13:23 — window not yet open.** Not an expired window, despite some conversational premises; clock gate correctly refused early execution. No attempt/replacement occurred. Report: `worker-deployment-clock-gate-stopped-20261019-1323.md`.
- **October 19 15:46 stop — test harness import collision.** Runtime `import collect` selected the Chess collector rather than its availability sibling. Deterministic sibling loading resolved this, with standalone/order/cache regression evidence. Current checker repetitions pass. Reports: `worker-release-20261019-1545-stopped.md`, `local-test-import-diagnosis-20261019.md`.
- **October 19 17:01 status — elapsed start cutoff, not an ongoing replacement.** The earlier test failure did not authorize a late resume. Other 13:33/14:05/17:13 read-only status reports confirm the previous image, not additional deployment attempts. Report: `worker-deployment-status-20261019-1701.md` and status/readiness inventory.
- **October 19 17:40 stop — public availability diagnostic failure.** Historical hard-process timeout remains unclassified. Current success and local prototype tests do not close attribution or qualify a release. The preflight deadline had elapsed by the result. Report: `worker-release-20261019-1725-stopped.md`.

**Confirmed worker regressions: none established in these reviewed incidents.** This is not a claim of candidate production qualification. Most interruptions were correctly enforced safety/coordination gates; repeated short/expired windows are an operational planning issue, not grounds for weakening them.

## Production status and remaining gates

Fresh read-only worker inspection shows the previous image still running, healthy, restart count 0:

`sha256:13cf410886a3c8a2eb4a253aec699e0f3abd8c7ebfafd29704090bc0ee2d97d7`

Approved candidate remains available and unchanged:

`sha256:80a60d48ec71610c4ee2bfa266b9759638a3a4efaff4309dc5968a4af979ca96`

Both new feature flags are absent/off. A supported worker process inventory exited 0 and contained no manual-queue invocation; this narrow process check is **not** a replacement for a future live Celery subscription gate. No task/control dispatch or consumer change was made during this investigation. Existing background schedules were left alone. No fresh whole-database or all-eight-container certification is claimed for this targeted diagnosis.

Before another deployment preparation: review/integrate phase-progress evidence and complete-response validation in a newly qualified tooling revision; retain the 20-second hard cap and conservative uncertainty policy; validate the full controller against partial responses and hard stalls; establish a fresh public/origin baseline and final live queue/drift/coordination evidence. The exact historical stage may remain unknowable without a recurrence captured by instrumentation. Do not require or induce an outage to obtain it.

Separate explicit approval is required before scheduling any new worker deployment. Existing Games/frontend and September OTT holds remain unreleased; this investigation does not silently extend any expired exact-time authorization or substitute for future window coverage confirmation.
