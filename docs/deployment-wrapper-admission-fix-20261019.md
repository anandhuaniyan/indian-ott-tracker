# Deployment wrapper admission correction — October 19, 2026

**GO for fresh, separately authorized deployment preparation only.** No production deployment, restart, rebuild, database-record write, migration, discovery/task dispatch, activation or Cloudflare modification occurred. No new window was scheduled. Neither production hold was released. The stopped 20:05 operation remains closed and was not retried.

## Confirmed root cause

The original failing test was reproduced independently with its original node ID:

`ops/worker-release-20261019-2005/test_phased_admission.py::test_preflight_wrapper_enforces_whole_operation_and_completion_gates`

It searched wrapper source for the exact text `validate_operation_start()` before child execution. The generated wrapper instead parsed `preparation-started.json['at']` and passed it to `validate_operation_start(datetime.fromisoformat(started))`. The substring lookup raised `ValueError: substring not found`. Full command/traceback/stdout/stderr/exit are retained in `ops/wrapper-admission-fix-20261019/original-failure.json`.

This was **not merely an obsolete test**. The wrapper's new behavior was not semantically equivalent to fresh admission: it trusted an editable audit timestamp and did not validate the current completion deadline until after launching the preflight child. A recorded valid start could therefore admit a late read-only preflight invocation. No receipt integrity, one-use invocation claim or closed-operation check existed in that wrapper. This does not establish that production mutation could bypass the separate final deployment window; those mutation guards were already present and remain intact.

The parent orchestrator had its own live start check and exclusive start-marker creation, but a persisted timestamp alone did not prove that the wrapper belonged to an ongoing authorized invocation. Changing only the test's substring would have concealed this distinction.

## Exact correction and files

Changed files under `ops/worker-release-20261019-2005/`:

- **New `entry_guard.py`**: closed/completed/consumed-operation checks; live-clock preflight admission; current completion-deadline checks before and after child execution; exclusive one-use preflight/deployment invocation claims. It checks audit timestamps for inconsistency, never uses them instead of current time, and binds the authorization and start-audit file hashes into the preflight claim so changes during execution fail closed.
- **`run_preflight.py`**: import-safe `main()` invokes admission before the hold check and before `capture(...)`, then completion validation afterward. It no longer supplies a file timestamp as the operation-start clock.
- **`prepare_operation.py`**: checks closed/consumed state before its existing current-clock admission and exclusive preparation marker.
- **`run_deploy.py`**: checks lifecycle and the live final-phase window before qualification checks, then creates an exclusive deployment-invocation claim before launching its child. No actual deployment entrypoint was run during qualification.
- **`preflight.py`**: direct invocation also checks lifecycle, current start range and current preflight deadline before its production inspection statements.
- **`deploy.py`**: direct invocation also rejects a closed/completed/consumed operation before its existing final-phase, fingerprint, image, queue, health and mutation-window checks. The rollback function was not changed or constrained by the admission window.
- **`test_phased_admission.py`**: the original test name remains. Brittle textual matching was replaced with AST checks of the wrapper/guard call order, explicit zero-argument current-clock validation, and post-child completion validation. Its safety intent was strengthened, not skipped or removed.

New local qualification scripts, 32 behavioral security tests and evidence are in `ops/wrapper-admission-fix-20261019/`. No worker/application source, Docker/production configuration or approved image was changed. Source hashes are in `qualified-source-sha256.json`. Historical failed outputs and `operation-closed.json` were preserved; no stopped-operation deployment manifest or admission marker was created.

## Before and after

**Before:** a syntactically valid earlier `at` value in a file could satisfy the wrapper's start-range check even when the wrapper itself was premature/late; current preflight expiry was checked only after child execution. The wrapper also lacked an exclusive one-use claim and lifecycle rejection.

**After:** the supported preflight admission takes **no caller-supplied current/start timestamp**. It invokes `validate_operation_start()` and `validate_preflight_completion()` against current host time before launch, checks the audit for inconsistent dates/timezones/future values, then claims invocation using exclusive file creation. Completion checks current time again and rejects authorization/audit changes. Existing claims are never cleared automatically. Closed, deployed, rolled-back or completed-operation markers reject entry without needing to trust their contents.

This is intentionally **stricter** than accepting a late child on the strength of a recorded parent start. The preflight wrapper itself must enter within the authorized start range. An admitted parent does not confer permission to resume this child after that cutoff. Future window planning must budget this admission accordingly; supporting a later child would require a separately designed and reviewed live-parent admission mechanism, not a timestamp-file exception.

## Clock and tampering trust boundary

Actual admission samples `datetime.now(SGT)` through the existing window clock, using timezone-aware Singapore UTC+08 policy constants. Production call sites do not pass the optional clock override used by unit tests. A read-only local cross-check showed the clock tool at **2026-10-19 11:56:26 UTC** and the Windows clock at **11:56:26.9847572 UTC**, consistent within the tool's second resolution and command latency.

Stale, early, future, naive or malformed recorded start values cannot move that clock. An externally provided `current` argument is not accepted by the admission API. Even a plausible fabricated past audit value cannot extend the live start/deadline range or bypass a consumed invocation claim. Authorization and audit edits during the child are detected by the recorded hashes.

These are local operational safeguards, not cryptographic proof of human approval. Reviewed policy/source, the host OS clock, lifecycle files, exclusive owner coordination and the supported entrypoints remain trusted. An administrator who rewrites clock/code/policy/claims, deletes the ledger or clones authorization into another directory is outside that boundary. An audit value fabricated to look identical to an ordinary valid value cannot be distinguished by file content alone; critically, it supplies **no admission authority**. A future execution must still independently verify current time, authorization, source hashes, holds and all production guards.

## Validation

The full requested local qualification passed **twice**, with fresh UUID scratch directories and separate processes for identically named historical test modules:

- Original failing node: **1 passed independently**, in each repetition.
- Docker/configuration/process guards: **31 passed**.
- Window tests: **8 passed**.
- Remaining safety group: **158 passed**. Together these are **all 197 safety tests**.
- Maintenance-window tests: **32 passed**.
- Import-isolation tests: **2 passed**.
- Integrated complete-response tests: **54 passed**.
- Earlier diagnostic tests: **20 passed**.

Those groups cover **all 305 checker/diagnostic tests**. Additionally **32 new admission/security tests passed twice**: **337 unique tests per repetition**. The separately rerun original node overlaps the 197-test group and is not counted twice in that unique total. A reversed-order run of the admission file and original failing node also passed **33 tests**. No new import-order or Windows temporary-file instability appeared in these qualified commands.

Behavioral tests use mocked child actions and controlled clocks, including premature, late and expired live clocks despite a valid recorded start; stale/future/naive/malformed audit timestamps; rejected caller clock arguments; closed/completed/rollback markers; repeat invocation after success or failure; atomic concurrent claim exclusion; authorization/audit changes during the child; deadline expiry/clock rollback during the child; direct-entrypoint lifecycle guards; and continued closure of the real stopped operation. Assertions prove rejected admission does not reach the child callback. Existing Docker, worker, Celery, Cloudflare, responsive health, retry and conservative rollback assertions remain enabled.

The unchanged approved image passed **387 worker regressions** and **8 PostgreSQL safety checks**. These ran in disposable isolated synthetic QA, not production services, databases or volumes. Exact-image regression count, 24 existing warnings, PostgreSQL checks and cleanup commands are retained. Test database/container/network removal completed successfully. No production data was used as a write target.

Approved candidate verified:

`sha256:80a60d48ec71610c4ee2bfa266b9759638a3a4efaff4309dc5968a4af979ca96`

It was not rebuilt, pulled, retagged or deployed. No fresh production worker/queue/health inspection was performed under this local-only authorization, and historical readiness is not represented as current production qualification.

## Stop point and remaining limits

The actual `worker-release-20261019-2005` directory still has its original closed marker and no preparation-started, preflight-invocation, deployment-invocation, deployment-command or installed-image marker. The existing one-shot generator is historical evidence, not a future release template. Do not run it or reopen the closed operation.

A separate authorization is required before scheduling another worker deployment. Fresh preparation must use a new reviewed policy/directory, budget the stricter preflight admission cutoff, qualify its source manifest and refresh production state, coordination, idleness, startup and complete-response health. Nothing here activates discovery, repairs records, releases holds or reuses an earlier maintenance authorization.
