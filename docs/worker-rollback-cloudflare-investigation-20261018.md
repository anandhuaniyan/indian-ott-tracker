# Worker rollback and Cloudflare availability investigation — 18 October 2026

## Result and recommendation

**GO for further local release preparation; NO-GO for another deployment at this point.** No deployment, replacement, restart, rebuild, migration, database write, application-task dispatch, queue/schedule modification or Cloudflare change was performed in this investigation. The safeguards candidate remains rolled back. Separate explicit authorization and a fresh quiet-window preflight are required for any future attempt.

The confirmed failure is a public-probe failure with inadequate retained diagnostics, followed by the prepared worker-only rollback. A concurrent four-connection Cloudflare Tunnel interruption is confirmed. The missing failed response prevents definitive attribution to Cloudflare edge, tunnel, client-side connectivity, origin, HTTP status or checker execution. **No worker-code regression has been established.** Calling the rollback a proven false positive would go beyond the evidence.

## Evidence reviewed and collected

Reviewed the previous rollback report and retained command/install/rollback timestamps, runtime snapshots, candidate worker logs, tunnel failure/recovery intervals, candidate/rollback monitoring and independent origin/public probes. Fresh read-only Docker logs were requested for **02:11–02:18 SGT** (17 October18:11–18:18UTC). Collection exit codes were0 for all four services.

- API:28 access-log entries, all HTTP200, no captured error/traceback signals.
- Nginx/frontend:33 access-log entries, all HTTP200, no captured5xx.
- Tunnel:87 lines, including32 timeout-signal lines,36 error-signal lines and4 reconnection registrations. These are **log line counts, not unique outages**.
- Restored worker historical logs:74 lines, ready signal,2 received and2 succeeded task signals, no error signals. The removed candidate's logs cannot be reacquired by name; its retained70-line capture contains ready and no captured error signals.
- Historical `docker events` returned exit0 and **zero retained events**. Engine event retention is bounded; this is not proof that no replacement/network event happened. Retained Compose command records and inspected creation/start identities establish the replacement timeline instead.

Log projections retain timestamps/status/classifications, not raw request queries, bodies, SQL or credentials. Current Nginx uses the existing credential-safe `method normalized-path status` access log; Docker timestamps provide correlation. Nginx error logging is `/dev/null`; missing upstream/error detail is an explicit limit. No logging configuration was changed.

## Exact failure timeline (18 October, SGT)

1. **02:12:49.866622** — authorized worker replacement command issued.
2. **02:12:53.413739** — candidate container started; registry/config checks completed02:12:55.088932.57 registered entries, discovery disabled, unrelated containers unchanged.
3. **02:13:14.742840** — Nginx serves index.html200. **02:13:16.320545/320761** — API and Nginx log homepage API200, matching first successful public sample.
4. **02:13:41.510107** — candidate healthy as recorded by monitor.
5. **02:14:00.055345** — API `/health`200.
6. **02:14:04–05** — all four tunnel connection indexes0/1/2/3 report QUIC no-recent-network-activity/stream or datagram failures; subsequent dial attempts also time out. This starts about71seconds after candidate start, rather than at the replacement instant.
7. **02:14:16.392723** — Nginx index.html200; **02:14:30.200377** — API `/health`200.
8. **02:14:44.636151** — monitor records `Website/API health regression`. Which public endpoint failed, original HTTP status, curl exit/stderr, duration, headers and Ray ID are unknown.
9. **02:14:46.410434** — Nginx index.html200, about2seconds after guard failure and before rollback completion.
10. **02:14:48.108651** — worker-only rollback completes; restored worker ready02:14:50.363692.
11. **02:15:00.352788** — API `/health`200; tunnel dial failures continue after rollback.
12. **02:16:29** — first tunnel connection re-registers; other three register02:16:35–36.
13. **02:17:28–29** — independent public `/` and homepage API checks200.
14. **02:19:39** — independent internal FastAPI homepage API and Nginx frontend200.
15. **02:18:31–02:29:03 observation** — restored image completes602.6healthy seconds,20samples, no recorded public failures, errors or restarts; scheduled enrichment succeeds.

The periodic frontend `/` healthcheck rewrites to `/index.html` in Nginx's normalized URI log. Its30-second cadence and API's30-second `/health` check were verified from running container healthcheck definitions. These independent internal checks continued during the tunnel interruption. They establish static frontend and API health-handler availability around the failure; **they do not establish that `/api/v1/home` succeeded at the exact failed-probe instant**. That endpoint's retained origin entries bracket the failure at02:13:16 and02:17:29.

## Attribution and worker assessment

**Confirmed:** simultaneous tunnel connectivity errors; internal health/static responses during the interval; no recorded origin5xx; candidate ready/healthy with expected registrations; seven unrelated services unchanged during the original attempt; rollback happened before tunnel recovery and did not immediately end tunnel errors.

**Supported hypothesis:** public failure was caused by temporary loss of tunnel reachability. Recovery timing and continued internal200s support this more directly than a worker application fault. Distinguishing edge-side problems, QUIC route/host networking loss or provider connectivity requires evidence not retained here.

**Unconfirmed:** original response could have been a transport timeout, Cloudflare HTTP error/challenge or probe execution issue. No evidence establishes403,502,503 or any other particular original status. No historical matching Ray ID or full origin request trace exists. The two homepage GETs may not both have completed; a missing access entry cannot identify which failed.

Worker does not serve Nginx HTTP or terminate the tunnel. The approved image only added the separately gated manual pilot overlay; new task was absent from the normal worker, flags off and no new operation states/invocations appeared. There is no demonstrated direct application route from this replacement to public HTTP failure. However API, worker and tunnel share a Docker host/network and have no explicit Docker CPU/memory caps in inspected configuration. Indirect host-resource/network disruption is plausible in principle; historical CPU/memory/packet/Engine metrics were not retained, so it cannot be ruled out. No host/tunnel configuration experiment was performed.

The old monitor unconditionally rolled back after **one** non200 or curl-error public result and stored neither the failed sample nor its response. That observability/decision weakness is confirmed. Whether this particular rollback was unnecessary remains unproven. The later restored-worker success is not candidate qualification.

## Local-only checker improvements

New code is isolated in `ops/availability-investigation-20261018/`; no candidate image or production code/configuration changed. Historical deployment scripts/evidence were preserved. The new components contain **no deployment/rollback commands** and are not silently armed into the old monitor.

- `availability.py`: anonymous GETs to allowlisted homepage paths/hosts; timestamp/URL, HTTP status, redirect chain and per-hop sanitized headers, Cloudflare Ray ID, error category, safe timeout/connection details, duration and process exit semantics. Four-request redirect cap; unapproved/cross-host redirects are withheld/rejected. Recognized static error labels form the response excerpt; raw bodies, authentication cookies and sensitive content are never saved. Header names are retained with values redacted unless both name and format are allowlisted. A bounded content-type/prefix check rejects HTML challenges masquerading as API200; it is not full response-schema validation.
- `capture_probe.py`: executes the same probe in a local subprocess or existing API container for internal reachability;3-second blocking-I/O timeout and **12-second hard process deadline**. Captures CLI exit independently of HTTP outcome. HTTP errors still have a successfully executed Python process exit0; that is not a synthetic curl exit. Process failure/timeout produces diagnostic uncertainty and cannot pass. Raw stderr/partial body is withheld for privacy; error type/deadline and exit remain available.
- Public endpoints: `https://otttracker.in/` and `/api/v1/home?language=ta`. Internal comparisons from the existing API container: `http://frontend/`, `http://frontend/api/v1/home?language=ta` and `http://127.0.0.1:8000/api/v1/home?language=ta`. Thus API-direct and Nginx-proxy paths are checked independently of Cloudflare. No full movie page, authenticated search, Dream Cast or write-producing job is invoked.
- Each probe is retained before the next one; a paired public/origin record and decision are also retained. `retain()` flushes/fsyncs before action assessment; evidence failure stops the checker. Unknown status is null, never an invented200 or specific error code.

The new Python transport/explicit health user-agent differs from the original curl probe. Successful current results validate the new implementation; they cannot reconstruct curl's historical failure. Before a future attempt, the chosen transport/user-agent must have its own same-path public/origin baseline.

## Proposed rollback policy — requires review before deployment integration

`decision()` is pure; `qualify()` performs bounded diagnostic rounds and durable journaling, **not service changes**. Worker checks must supply the complete validated identity/health/registration/disabled-path/queue guard. A healthy paired round returns only `CONTINUE_QUALIFICATION`, never deployment SUCCESS. The full ten-minute qualification and unchanged-service guards remain required.

1. Confirmed worker failure returns `ROLLBACK_REQUIRED_WORKER` immediately. Missing worker evidence fails closed as HOLD/NO-GO.
2. Failed internal origin receives one5-second confirmation opportunity. Repeated origin failure returns `ROLLBACK_REQUIRED_ORIGIN`, even if public edge responds200; this prevents cache/edge responses hiding an unhealthy origin.
3. With all origins healthy, only timeout/connection/DNS or502/503/504/520–524 are transient retry candidates: at most3paired rounds, with5s then15s delays. Persistent failure ends `HOLD_NO_GO_EXTERNAL_UNATTRIBUTED`, never pass or a claim of candidate defect.
4.403/401/404/429/500 external-only errors do not qualify for automatic transient retry. TLS, unsafe redirect, diagnostic failure, missing comparison or nonzero process exits also fail closed. No blanket ignore rule for Cloudflare exists.
5. `qualify()` stops accepting qualification after120elapsed seconds (checked after each bounded capture); it is not a preemptive120-second interrupt of arbitrary injected callbacks. Production integration must preserve hard subprocess deadlines and bounded worker inspection too. No unbounded retry loop exists.
6. Terminal HOLD is **not permission to keep an unqualified release accepted**: stop further changes, retain evidence and request operator disposition. A future deployment controller must explicitly implement the approved response to persistent external-only unavailability (operator decision or conservative worker-only rollback marked unattributed). Until that control-flow integration and simulation are reviewed, deployment remains NO-GO. Existing rollback capability is retained, not removed or bypassed.

This separates rollback necessity from fault attribution. A future conservative rollback can still be appropriate for unresolved availability even when candidate causation is unknown. No automatic retry, redeployment or Cloudflare modification is part of this proposal.

## Validation and present production state

**98tests passed in0.34s**:56new availability/controller/capture/privacy tests plus42existing diagnostic/configuration/window/HTTP-capture regressions. Tests simulate Cloudflare-like timeouts,403/502/503, connection/DNS/TLS failures, transient recovery, persistent failures, origin failure with public200, broken/unknown worker, missing evidence, redirects/loops, spoofed API200, hard process timeout, nonzero exit, evidence-write failure and redaction. Existing order-independent volume comparison and genuine-drift checks remain green. Initial default pytest-temp fixture access failed in the sandbox; rerunning with an explicit workspace basetemp resolved it. No safety assertion was relaxed.

The387application regressions and8isolated PostgreSQL checks passed for the earlier candidate attempt; they were **not rerun** for this checker-only change. No application/schema/data modification is proposed here. They must be freshly revalidated if required by a future deployment authorization.

Fresh collection began **2026-10-18T13:11:40.429904+08:00**. Running worker image remains:

`sha256:13cf410886a3c8a2eb4a253aec699e0f3abd8c7ebfafd29704090bc0ee2d97d7`

Container `e787345e072bebd0e6b6d6030c0a53bf36b705d260c566274447746b1cce3655` is healthy, RestartCount0. All8tracked container identities/configuration fingerprints match the final rollback snapshot (**True**); seven unrelated services remain unchanged. API/frontend/beat/PostgreSQL/Redis healthy; tunnel/Discord running without configured healthchecks. Both new discovery flags remain disabled; live normal consumer responds with48application task registrations, only `celery` consumed, dedicated manual list absent/length0 and no manual consumer. The isolated manual task remains absent from the normal worker registry. Historical legacy scheduled automation was preserved; this report does not claim all pre-existing discovery/enrichment is off.

Final anonymous public GETs returned200 with Ray IDs; all3independent internal-origin GETs returned200 and expected content prefixes. This verifies **current restored-service availability**, not the removed candidate. Celery inspection exchanged normal transient control replies; no application task was dispatched and no queue configuration was changed. No production SQL writes or migrations were issued; routine background jobs were not paused, so no claim of an unchanged whole database is made.

## Remaining gates and stop point

Unknown original response/endpoint/Ray ID and missing exact-time homepage origin comparison cannot be recovered from the available evidence. No definitive Cloudflare-edge incident or candidate causal fault is established; Engine historical events/resource telemetry are incomplete. Nginx error diagnostics were intentionally disabled already. No authenticated/full-browser feature certification was attempted.

Next preparation should review the proposed terminal-HOLD disposition, integrate the tested paired probe/worker guards into a separately reviewed deployment controller and simulate its rollback-command boundary without touching production. Then establish a fresh baseline and quiet window. **Do not run the old single-public-probe monitor for another release.** No new deployment authorization is inferred from this report.

Evidence: `evidence.json`, `historical-log-refresh.json`, `healthcheck-definitions.json`, `probes.jsonl`, `pytest-results.txt`, and source/tests in the investigation directory; original retained evidence stays in `ops/manual-pilot-authorized-deployment-20261018/`. Stopped after read-only investigation and local preparation, awaiting explicit authorization.
