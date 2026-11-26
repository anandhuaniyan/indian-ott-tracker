# Local safety-test import diagnosis and correction — October 19, 2026

## Recommendation

**GO for fresh deployment preparation only.** The local import defect is corrected and all requested test sets pass. No production deployment authorization is created, no stopped operation was retried, and no hold was released. The stopped operation remains closed; its original source manifest intentionally no longer matches the corrected shared test. A future operation must be freshly qualified with a new manifest and explicit human authorization.

## Confirmed root cause

The exact original 158-test command reproduced **157 passed / 1 failed**, with the same AttributeError. Full stdout/stderr/traceback, command, sys.path, test collection order, module cache state, __file__ and attributes are retained.

Pytest default prepend mode collected the availability file, then the final Chess maintenance test file. At collection completion the final Chess directory was ahead of the availability directory in sys.path. The privacy test’s runtime `import collect` therefore resolved to:

`C:\Users\anadh\Development\indian-ott-tracker\ops\final-chess-worker-qualification-20261018\collect.py`

That module has no summarize function. The intended module remains:

`C:\Users\anadh\Development\indian-ott-tracker\ops\availability-investigation-20261018\collect.py`

Its summarize definition is still at line 27, unchanged. The function was not renamed, deleted or moved. Seven operational collect.py files were found; only the intended availability implementation defines summarize. No collect package/distribution resolves in a clean process. Some unrelated generated output scratch directories were access-denied during the broad rg inventory; the relevant seven operational source paths and all actual import paths were inspected. Two additional collect.py files in diagnosis scratch are deliberately hostile regression fixtures.

Before correction: the single test alone passed; the original collection order failed; reversed group order passed all 158; explicitly preloading the foreign Chess module into sys.modules caused the single test to fail. Thus discovery order is sufficient to cause the error, and module caching can independently preserve the wrong resolution. This was not merely a missing function or a production-worker defect.

All stopped-operation source hashes matched before this diagnosis. All seven collector implementations remain byte-for-byte unchanged. After correction only the shared availability test differs from the stopped source manifest. The workspace already had many unrelated modified/untracked files; none was reverted or altered. There is no evidence that concurrent local edits caused this failure. These ops files were untracked, so Git cannot establish full historical rename/provenance; the retained qualified hashes provide the direct evidence.

## Exact correction

Existing file changed: **ops/availability-investigation-20261018/test_availability.py**, in test_historical_logs_retain_status_but_no_queries_or_content. Replaced generic `import collect` with importlib loading of `Path(__file__).resolve().with_name("collect.py")` under the unique module name `otttracker_availability_evidence_collector`. Added an exact resolved-path assertion. The existing HTTP status and privacy assertions are unchanged. No sys.path mutation, sys.modules eviction, skip, fallback, rating/metadata change or production code modification was introduced. Minimal patch retained in minimal-fix.patch.

Instrumented after-state records the executed summarize frame from the correct file under the unique module name, even while generic find_spec("collect") still points at the foreign Chess module. This demonstrates the fix does not depend on incidental path ordering or deleting a foreign cached module.

New regression file: **ops/test-import-diagnosis-20261019/test_import_isolation.py**, two subprocess cases. One preloads a foreign cached collect module; the other inserts a hostile path after collection so pytest cannot accidentally mask it. Both run the original privacy test and require success. The cached foreign module must remain untouched. Diagnostics and QA runner copies live only under that diagnosis directory; trace_import.py/trace_import_after.py capture before/after paths, and qualify_images.py uses a pinned local PostgreSQL image instead of inspecting production. pg_qualification.py is an unchanged test-helper copy.

## Validation

- Formerly failing test independently: **1 passed**.
- Original complete test group: **158 passed**, repeated; reversed group **158 passed**.
- Original exact command, including its original fixed basetemp: first corrected replay **158 passed**; third corrected replay **158 passed**.
- All guard tests: **31 passed**.
- All exact-window tests: **8 passed**.
- Complete safety suite: **197 passed**, repeated **197 passed** in fresh processes/scratch directories.
- New cache/path isolation regressions: **2 passed**, including after-collection path poisoning.
- Additional ninety-minute maintenance suite: **32 passed**.
- Exact candidate worker regressions: **387 passed**, 24 deprecation warnings, 29.42 seconds.
- Isolated PostgreSQL safety: **8 passed**; synthetic discovery_qa only, productionAccess=false; disposable container/network/storage removed.

The 197 safety tests retain negative cases for worker crashes/unhealthy/missing registration, restarts, missing diagnostics, public versus origin failures, persistent outages, genuine configuration/mount drift, nonzero/missing task inventories, redaction/evidence failure, late windows and conservative rollback. The real PostgreSQL checks still reject identity conflicts, stale metadata, lock contention and external-ID writer races and verify transaction/lock release. No safety assertion was weakened or removed.

## Separate transient Windows cleanup error

The second consecutive corrected replay of the *literal same command* encountered **WinError 32** when pytest tried to delete its reused fixed basetemp journal file. Result: 157 passed / 1 setup error; no collect AttributeError. Its full error is retained in after-identical-original-command-2.json. The locking process was not identified; antivirus/indexing or another owner must not be asserted as fact. A later unchanged exact replay passed all 158. The full 197 suite repeated cleanly with distinct scratch paths.

Recommendation for future preparation: use a new run-specific local scratch directory, preserve failed evidence and fail closed if scratch creation/cleanup fails. Do not reuse a stopped operation or silently retry a failed production preflight. No cleanup/safety gate was relaxed here.

## Candidate and production preservation

Approved candidate remains **sha256:80a60d48ec71610c4ee2bfa266b9759638a3a4efaff4309dc5968a4af979ca96**. The exact local immutable image was inspected and executed with network disabled/read-only roots for regressions; it was not rebuilt, tagged, committed or modified. Its test-only ops change is outside the image. No production container, database, Redis, queue or service was accessed by this diagnosis. Docker operations were local image inspection and disposable isolated QA only; the PostgreSQL runner uses a known local digest rather than inspecting the production database container.

No production deployment, restart, database write/migration, application task dispatch, discovery activation, schedule/queue/Cloudflare change or hold release occurred. Synthetic QA necessarily writes only its disposable test database. Original failed report/commands/test logs and operation-closed marker are byte-for-byte preserved; original scratch was copied before exact-command replay.

## Next step and limitations

Fresh preparation may proceed only under separate authorization and must capture current production drift, holds, task/queue inventories, images, independent public/origin health and valid future deadlines. This report makes no new production health or coordination claim. Do not automatically retry the stopped deployment, reuse its manifest, lift holds or activate discovery. Stop after this local correction and test report.

Evidence: ops/test-import-diagnosis-20261019/, including qualification.json, minimal-fix.patch, before-order-matrix.json, trace-import-paths.json, trace-import-paths-after.json, full tracebacks/command logs, validation-commands.json, QA results and evidence-sha256.json.
