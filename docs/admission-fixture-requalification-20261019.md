# Admission fixture correction and complete requalification — October 19, 2026

Local work only. The stopped October 19 22:45 operation remains permanently closed. Its authorization, closure record and production wrapper logic were not changed. No maintenance period is proposed or scheduled, no deployment entrypoint invoked, and neither production hold released.

## Confirmed failure causes

The exact supplemental command was reproduced: `python -m pytest ops/worker-release-20261019-2245/test_admission_security.py ops/worker-release-20261019-2245/test_approved_deadlines.py -q -p no:cacheprovider`. Full traceback output is preserved in `ops/admission-fixture-requalification-20261019/original-reproduction.txt`.

The originally failing test is `test_real_closed_operation_remains_closed`. Copying the historical suite changed `S` to the new operation directory. The test then read `S/operation-closed.json`, incorrectly requiring a fresh operation to be closed. This was a test fixture error, not incorrect production rejection. After the previous attempt was stopped, its closure marker existed, so the unchanged test no longer reproduced that original missing-file failure. This state dependence is precisely why testing the live operation directory was incorrect.

All **26 setup errors** reproduced before their fixture/test bodies ran. Every traceback ended in pytest's default numbered temporary-directory allocator failing after ten attempts under the Windows sandbox `AC/Temp/pytest-of-anadh` path. Instrumenting `Path.mkdir` exposed the swallowed underlying exception: **PermissionError, errno 13, WinError 5 — Access is denied**. This is a sandbox temporary-path access problem; the evidence does not identify a module collision or a Windows file-lock race. `setup-error-analysis.json` maps all 26 test IDs; `temp-allocation-events.json` retains the underlying failures and `instrumented-default-temp-*` retains full diagnostic output/exit. That intentionally reproduced default-temp failure is separate from the final qualification commands.

## Exact source changes

Under `ops/worker-release-20261019-2245/`:

- `test_admission_security.py`: use isolated synthetic authorization/start-audit files; exercise an isolated copy of the historical closure marker while checking the original bytes remain unchanged. Anchor historical evidence explicitly to the permanently closed `worker-release-20261019-2245` directory so copying tests into another fresh directory does not reintroduce the error. Make stale, premature, future and naive audit timestamps relative to the tested policy. Preserve all replay, concurrency, clock, tampering, entrypoint and closed-state assertions.
- `test_approved_deadlines.py`: replace an ineffective conditional source assertion with an actual ordering assertion: Compose call, replacement-completion deadline validation, then installed-evidence publication. No assertion is skipped or relaxed.
- `host_qualify.py`: include all **35 supplemental admission/deadline tests** in the exact host command used by `prepare_operation.py`; retain the existing 305 tests and its per-stage unique workspace-local `--basetemp`. Add a qualification-only `--reverse-order` switch to reverse test-file argument order within applicable groups.
- `qualify_images.py`: add a qualification-only `--reverse-order` switch for the 13 worker regression test files. The immutable image, test count, network isolation, disposable PostgreSQL checks and cleanup remain intact.

New local evidence runner: `ops/admission-fixture-requalification-20261019/qualify_all.py`. It runs the wrapper's exact host and isolated-image qualification commands, preserves stdout/stderr, timestamps and exits separately, repeats with reversed file order, checks candidate identity before/after, and verifies protected production wrapper/policy/closure hashes. It never invokes `prepare_operation.py`, `run_preflight.py` as an executable, `run_deploy.py`, `deploy.py` or any production task.

## Qualification commands and counts

The exact component commands used by the deployment orchestrator are:

```powershell
python -B ops/worker-release-20261019-2245/host_qualify.py
python -B ops/worker-release-20261019-2245/qualify_images.py
```

The second run adds `--reverse-order` to both commands. The host qualification keeps separate pytest processes for groups that contain conflicting historical import names. Complete HTTP fixture tests require loopback access; approved qualification ran with that access. No production connection is required by the local HTTP fixtures.

Per complete run:

- 31 Docker/configuration/process guards.
- 8 window tests.
- 158 other safety tests, completing the existing 197-test safety group.
- 32 maintenance-window tests.
- 2 import-isolation tests.
- 54 complete-response tests.
- 20 timeout/diagnostic tests.
- 35 supplemental admission/deadline tests.
- **340 host tests total**, including all original 305.
- **387 worker regressions** against the unchanged approved image.
- **8 isolated PostgreSQL safety checks**: commit/unknown-date preservation, run UUID replay, external-ID conflict transaction rollback, advisory-lock exclusion, metadata drift holds, NOWAIT row locking, external-ID writer concurrency and process-death rollback/lock release.

The PostgreSQL checks use a newly named disposable database on a newly named internal Docker network with `productionAccess: false`. These local QA containers are removed with their anonymous volumes and the temporary network is removed. No production database, queue, schedule, application endpoint or container is targeted.

A separate copy-resilience check places the fixture and supporting modules in a fresh temporary directory with **no authorization or closure marker**; its historical-closure test passes using only an isolated copy of the explicitly anchored evidence. Result: **1 passed**, evidence `future-directory-copy-test.json`.

Final outcome and preservation verification are recorded below after completion. Full command records are in `results.json`; per-run outputs are prefixed `run1-` and `run2-`. Earlier intermediate successful two-run evidence is preserved separately and is not substituted for the final results.


## Final result — GO for fresh preparation only

Both final runs passed **735 checks each**: 340 host tests, 387 worker regressions and 8 PostgreSQL checks. **Zero failures, zero setup errors.** The second run reversed test-file import order for multi-file host groups and the worker suite. The copy-resilience check passed separately. Worker regression output reports 24 dependency deprecation warnings; they did not fail qualification. No new product or dependency changes were made to address those warnings.

Candidate before and after: `sha256:80a60d48ec71610c4ee2bfa266b9759638a3a4efaff4309dc5968a4af979ca96`. No image builds, tag changes or image modifications occurred. Protected production wrapper modules, timing policy, authorization and permanent closure marker retained identical SHA-256 values. Only the four local test/qualification source files listed above were changed; new runner, report and evidence files were added. Disposable PostgreSQL container/anonymous-volume and internal-network cleanup succeeded for both final runs.

This is **not production deployment clearance**. No fresh production availability, queue-idle or release-owner status is claimed by these local tests. A future preparation must use a new operation with newly approved policy and source manifest, refresh production drift/holds/queues/health, and obtain separate deployment authorization for a valid future window. The closed 22:45 operation and expired authorization must never be reopened or reused. Both holds remain unreleased; no new deployment was scheduled. No production database writes, migrations, discovery activation/task dispatch, service replacement/restart or Cloudflare change occurred.
