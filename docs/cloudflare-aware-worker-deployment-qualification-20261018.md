# Cloudflare-aware worker deployment safety qualification — 18 October 2026

## Recommendation and authorization boundary

**GO for a separately authorized fresh worker-only preflight and conditional attempt. No production deployment is authorized by this preparation.** The exact candidate remains unchanged. Tests and read-only qualification passed; the first failed diagnostic rehearsal is retained and explained below. No service was deployed, restarted, rebuilt or replaced, no production SQL write/migration or application task dispatch occurred, no new discovery path was activated, and no Cloudflare, queue or Beat configuration changed. Existing background work was allowed to continue.

The old deployment attempt remains closed and rolled back. Its attempt markers and expired 02:12 window were **not** cleared/rearmed. Future authorization must create a fresh evidence/run directory and explicitly authorize a future valid window; it must not rerun the closed attempt. The proposals here are neither scheduled nor reserved.

## Exact release and preserved functionality

- Approved candidate: `sha256:80a60d48ec71610c4ee2bfa266b9759638a3a4efaff4309dc5968a4af979ca96`.
- Observed production worker and available rollback: `sha256:13cf410886a3c8a2eb4a253aec699e0f3abd8c7ebfafd29704090bc0ee2d97d7`.
- Production Compose project: `indian-ott-tracker`; existing worker/name/normal Celery command retained.
- Current image is healthy and source/configuration-identical to the restored baseline. Eight tracked container IDs, image IDs, start/restart values and full configuration/mount/network fingerprints matched at start and close. Seven unrelated services were unchanged.

Fresh image inspection verified the immutable IDs, original base-layer prefix and runtime configuration. Complete `/app` file hashes differ **only** by the two approved additions: `app/workers/manual_discovery_pilot.py` and `app/services/manual_discovery_pilot.py`. No existing file was modified/deleted; no dependency, asset, migration or schedule was added. This preserves the production Reader's Corner, Dream Cast, Games, Instagram and OTT functionality inherited from the current base. Historical production Git provenance remains unknown; local Git is not asserted to be the running release.

Only the worker would need release. API, frontend/Nginx, beat, PostgreSQL, Redis and Cloudflare Tunnel need no release. Candidate image was not rebuilt or retagged. Both worker-only Compose overrides rendered correctly; actual worker command, environment/credentials, user, read-only root, restart policy, volumes and network matched rendered deployment configuration. Credentials were compared in memory and not exported. Rollback retains `--no-deps --no-build --pull never worker`; it cannot start the image's default API/migration command.

## Integrated local code changes

Actual operations scripts in `ops/manual-pilot-authorized-deployment-20261018/` now use the shared `availability_guard.py`:

1. `preflight.py` invalidates any old pass **before** starting checks, then requires paired availability before recording a pass. A policy-version check rejects an old single-public-probe pass.
2. `deploy.py` repeats the paired gate before final queue/idle checks; repeats full runtime drift comparison immediately before mutation; retains the existing in-window, exact-image, zero-backlog/active/reserved/ETA/unacked, queue isolation, environment, security and order-independent mount guards. No gate was removed.
3. `monitor.py` is import-safe and uses the shared post-install policy. It preserves worker identity, health/startup grace, restarts, registrations/schedules, error/task logs, disabled flags, manual queue, protected database state and unrelated-container checks. Worker/registration/protected-state checks run before and after every availability round, including retries. A recovered availability fault resets the **entire continuous ten-minute clock**. Normal enrichment must succeed; an overall 30-minute qualification limit prevents indefinite resetting.
4. `report.py`, new-policy rollback reporting and generated `availability-decision-report.md`/JSON include policy decisions and evidence file hashes. Historical response-less rollback prose is never reused for a new-policy failure. Preflight STOP and post-install rollback both retain reports. The restored-worker observation helper also captures both public and origin diagnostics; it cannot dispatch a second rollback.
5. `availability.py` and `capture_probe.py` in the investigation directory provide reusable sanitized capture. Header metadata is emitted as flushed progress frames; a later body/process timeout retains any received status/headers/Ray ID. Parent process termination still fails closed; retained partial HTTP metadata is not treated as a completed successful request.

The candidate image does **not** contain these host-side deployment-tool changes; its approved bytes remain identical. Qualified host-source hashes and all required shared modules are listed in `qualified-source-sha256.json`. Prior monitor/preflight/deploy source was backed up locally; original production attempt evidence/reports were not rewritten.

## Final decision policy

- **Before replacement:** any failed/unverified gate stops without deployment or rollback. A preflight failure is structurally forbidden from dispatching rollback.
- **Confirmed critical worker, restart, registration or protected-state failure after replacement:** immediate worker-only rollback request; no HTTP retry delay once confirmed.
- **Internal API or Nginx failure:** one five-second confirmation opportunity; a second origin failure requires rollback even if public/cache responses are 200.
- **Isolated public timeout, connection/DNS, 403 or 502/503/504/520–524 with all origins healthy:** at most three paired rounds, five then fifteen seconds between rounds. No queue/task retries are sent. 403/Cloudflare 1010 is recorded as public admission/connectivity evidence, never proof of an unhealthy origin.
- **Persistent public unavailability, uncertain diagnostics, TLS/unsafe redirect, incomplete comparison or evidence failure:** fail closed. Post-install this invokes conservative worker-only rollback; fault attribution remains unknown/external-or-tunnel as appropriate. There is **no terminal HOLD that silently leaves an unqualified candidate accepted**. Preflight simply stops.
- An exclusive rollback marker allows one callback and forbids automatic retry, including after a rollback failure. The pre-existing worker-only rollback command/image check remains the mutation boundary. Successful callback, failed callback and no-repeat behavior were simulated; no production rollback ran here.

There is a three-round limit and a 120-second elapsed decision deadline checked between bounded operations. It is not a preemptive interrupt of an arbitrary worker callback; individual HTTP subprocesses and existing Docker diagnostics have their own deadlines. Unresolved deadline/evidence failures cannot produce a successful qualification. Rollback-command failure or unavailable evidence storage stops for operator intervention; no repeated mutation is attempted.

## Retained diagnostics and independent reachability

Each anonymous GET records timestamp/URL, HTTP status or null, redirect chain/per-hop sanitized headers, Cloudflare Ray ID when present, transport/error category, safe error details, request/process durations and exit codes. Raw response bodies/cookies/authentication headers are withheld; response excerpts contain only fixed recognized error labels, including Cloudflare error 1010. Only allowlisted health/homepage URLs and headers/formats are allowed; redirect loops/cross-host redirects fail closed. API 200 with HTML challenge content fails the content-type/prefix check. HTTP errors may have Python process exit 0, which is recorded separately and not misrepresented as a curl exit.

Two public checks (`https://otttracker.in/`, `/api/v1/home?language=ta`) are compared with three direct internal checks from the existing API container: Nginx `/`, Nginx-proxied homepage API, and FastAPI-direct homepage API. Five probes are independently captured concurrently; worker-only critical checks bracket the round. No movie detail, authenticated search or Dream Cast path is opened.

All rounds, not only successful samples, are durably retained before a decision, together with bounded-retry/rollback reason and attribution. Missing headers/evidence, wrong destination, nonzero/unknown process exit or malformed envelopes cannot pass. Journals and report summaries link the public/origin comparison; an outside failure is not automatically labeled a worker defect.

## Failed rehearsal and timeout calibration

The first read-only rehearsal at **13:26 SGT** failed on the experimental capture helper's **three-second** request budget. Static pages were 200; API calls timed out, leading to a preflight STOP after three paired rounds. **Nothing deployed or rolled back.** All failed frames remain in `availability-readiness-initial-failed.jsonl` and `availability-three-second-failed.jsonl`; they were not deleted or converted to passes.

Investigation confirmed the actual previous deployment used `curl --max-time 20`. The final operations gate therefore preserves **that original 20-second total process budget**, not an expanded timeout beyond the existing production criterion. This is an explicit local calibration correction, not a bypass of an original safety requirement. The 3-second standalone diagnostic default remains distinct from the integrated 20-second production gate. Invalid or unbounded budgets are rejected and tested.

Sequential diagnostic comparison using the original budget returned API-direct 200 in 1.3471s and public API 200 in 1.265s. Subsequent concurrent integrated checks returned all five 200s; one round's public API took 3.75s, Nginx-proxied API 3.0258s and API-direct 2.8531s, demonstrating why 3s could reject otherwise successful responses. Concurrent probing adds load; this is not proof of zero production latency variability. The final streaming-capture implementation also passed a fresh paired rehearsal. No status/error was ignored to make it pass. The original 02:14 incident's cause remains unconfirmed; this later calibration finding does not reconstruct its missing HTTP response.

## Tests and live read-only results

- **387 application regressions passed**, 24 warnings, 29.53 seconds, against the exact approved image. Synthetic SQLite/fake providers and network disabled.
- **8 PostgreSQL safety checks passed** against a disposable internal-only `discovery_qa` database with synthetic identities/fake provider results. Cases include commit/undated preservation, replay, conflict rollback, advisory lock, concurrent drift, row/external-ID lock and process-death rollback. Temporary QA container/network/anonymous database storage were removed. No production database was used.
- **152 local tests passed**: 54 new actual-monitor integration/policy tests, 56 existing prepared-capture tests and 42 corrected diagnostic/configuration/window/legacy HTTP tests. These include 31 corrected process/mount/queue guards and 8 expired-window boundary tests. Docker/HTTP/rollback are mocked in monitor tests; no actual production task or rollback was dispatched.
- Coverage includes healthy paired responses, transient/persistent tunnel-like failures, 403/1010, 502/503, origin failure with public 200, worker crash/restart/registration drift, missing inventory/evidence, protected database drift, normal background writes, recovered-clock reset, successful/failed one-time rollback, stale attempt refusal, hard-timeout progress retention and redaction. A simulated monotonic clock starting at zero exposed a truthiness bug; it was corrected to explicit `is not None` and retested.

Closing read-only baseline: **2026-10-18T13:32:57.395743+08:00**. Worker healthy, restart count 0; both new flags absent/off; normal registry 57 entries (48 application plus 9 Celery built-ins), schedule hash unchanged; separate manual task absent. Only normal `celery` consumed. Active/reserved/ETA-scheduled counts were **0/0/0**; normal/manual queue lengths 0/0, unacknowledged hash/index 0/0. These are time-specific observations, not future promises. Standard read-only Celery inspection exchanges transient control/reply traffic; it is not application task dispatch or queue activation.

Recent two-hour logs showed eight enrichment/data-health successes, both notification recovery jobs succeeding 24 times, normal research/maintenance and two hourly audit/recovery successes; no captured worker error signal. Normal hourly OTT catalogue audit took up to 170.04 seconds, so the combined :36 burst is excluded from recommended replacement slots. Broader legacy schedules remain enabled; only the new correction/manual paths are disabled. No entire-database freeze/unchanged-data claim is made.

## Future quiet-window proposals — not scheduled

Generated **2026-10-18T13:38:58.436069+08:00** using current running Beat definitions, retained dispatch phase and observed durations. Unknown interval phases remain for: **ott-intelligence-weekly, ott-gold-set-evaluation, cleanup**. Their missing dispatch history, ad-hoc jobs, retries and scheduler drift prevent a guaranteed reservation. Next job projections and all missing-phase entries are in `quiet-window-proposals.json`.

- **Primary:** 2026-10-18T14:12:00+08:00 through **2026-10-18T14:15:15+08:00** for replacement/initial verification. Latest recommended replacement initiation: **2026-10-18T14:12:45+08:00**, reserving the full 150-second startup grace. Next predicted dispatch **2026-10-18T14:16:22.551606+08:00**, at least 68 seconds after initial-verification cutoff.
- **Fallback proposal only:** 2026-10-18T14:27:00+08:00 through **2026-10-18T14:30:15+08:00**, latest initiation **2026-10-18T14:27:45+08:00**. Next predicted dispatch **2026-10-18T14:31:22.551606+08:00**, margin 68 seconds. It must be separately included in any future authorization; never automatically move to it after rollback/failure.

Complete long tests/static checks beforehand; obtain fresh public/origin, runtime/image/environment/mount, queue/registration and active/reserved/ETA/queued/unacknowledged gates immediately before replacement. Every relevant count must be zero. Do not interrupt a legitimate job or alter a schedule to manufacture the window. If startup cannot fit its reserved margin, stop before replacement. The replacement slot is not a ten-minute task-free window: normal jobs occur every five minutes. After healthy startup, preserve them and observe at least ten continuous healthy minutes plus successful scheduled enrichment; any recovered availability fault restarts that clock.

## Remaining limits and required next authorization

Original outage attribution remains unresolved. Current positive probes certify the restored image, not a live candidate release. Full production browser/authenticated flows were not exercised and no manual pilot was run. Unknown schedule phase and future task arrivals can invalidate these proposals; expired evidence must not be reused. Historical Git provenance remains unknown.

The rollback implementation verifies restored image immediately; subsequent health, registration, disabled flags, queue and unrelated-service verification/reporting remain required. Disk failure can prevent durable marker/report storage or the existing rollback intent writer; in that exceptional case operator intervention is required rather than an automatic retry. No claim of guaranteed automated recovery from a failed Docker/storage subsystem is made.

Evidence/source bundle: this report, `qualification.json`, immutable source manifest, exact-image/PG test logs, `pytest-checkers-and-monitor.txt`, image integrity and rendered rollback readiness, start/closing runtime fingerprints, live registry/queues/schedules, safe Beat/worker summaries, complete failed and passing availability journals, and pre-change source backups in `ops/manual-pilot-cloudflare-qualification-20261018/`.

**Stopped after local implementation, isolated testing and read-only preparation. Explicit deployment authorization is still required. No discovery activation, import, movie repair or new schedule is authorized.**
