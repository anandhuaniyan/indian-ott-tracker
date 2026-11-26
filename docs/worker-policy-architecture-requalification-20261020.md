# Reusable worker deployment policy — local correction and qualification

## Root cause and scope

The previous wrapper coupled reusable deployment logic to a dated operation directory. Its `window.py` and `entry_guard.py` encoded the expired admission period independently; the directory was permanently closed. Approval of a different window could not change that code or reopen the operation. The prior readiness recommendation overstated executable readiness. The closed implementation is preserved as historical evidence, not edited into a new attempt.

This correction adds a reusable safety core and qualification command. It creates **no production adapter, production operation, approval, maintenance proposal or schedule**. All execution exercised here is local simulation or disposable isolated QA. No production service, database, queue, schedule, Cloudflare configuration or hold was modified.

## Operation-specific dependency inventory

Machine-readable inventory: `ops/policy-requalification-20261020/historical-dependency-inventory.json` — **223 source references**, each with file, line and original text. The following distinguishes values that must be independently supplied from invariants that must be preserved.

- **Maintenance policy** (`window.py`): full date/SGT offset, operation/admission open and close, final-check open, idle-check open, replacement open, preflight completion, replacement completion, startup absolute cap, monitoring deadline, rollback deadline and hard maintenance end. Old names include `OPERATION_START`, `LATEST_OPERATION_START`, `PREFLIGHT_DEADLINE`, `FINAL_CHECKS_START/END`, `IDLE_CHECK_START`, `START/END`, `APPROVED_REPLACEMENT_DEADLINE`, `MONITOR_DEADLINE`, `ROLLBACK_DEADLINE`, `MAINTENANCE_END` and the separate literal inside `validate_startup_deadline`. Every new operation needs its own approved full timestamp values; no Python date edit is needed in the reusable core.
- **Independent authorization** (`entry_guard.py`, `authorization.json`): old hard-coded start list, source/human approval reference, one-attempt scope and image IDs. The replacement uses distinct operation/approval UUIDs and a separate approval bound to the exact policy hash and scope. A stale approval never acquires authority merely because a directory or window was copied.
- **Directory identity** (`P`, `S`, `R` and historical 1725/2005/2245/discovery-release references): reusable runtime code no longer derives authorization or timing from its source directory. A future operation must occupy its unique canonical store location. Historical paths remain only in the preserved regression/evidence tooling; the new runtime core does not import the closed timing/admission modules.
- **Lifecycle and invocation records**: preparation-started, preflight-invocation, deployment-invocation, deployment-command, deployment-installed, rollback-intent, rollback, monitor-result, monitor-rollback-once and operation-closed files must never be copied or cleared to start a new release. New lifecycle receipts bind operation, approval and immutable input hashes; store-wide exclusive claims survive local receipt deletion, and permanent closure records reject replay. Recorded `at` values are audit data, never a clock authority.
- **Prepared receipts** (`prepare_operation.py`): dated `finalPhaseRequiredAt` and `replacementSlot` literals are historical only. New phase authority comes exclusively from the approved policy. A prior prepared/pass/result marker is not fresh approval or qualification.
- **Qualification manifest** (`qualified-run-source-sha256.json` and related manifests): a new independently approved policy must bind the exact reusable/adapter/transitive-dependency source manifest. Refresh hashes only after local qualification; never edit the approved worker image. The new core requires its own Python sources and the production callback source to be present in the approved manifest. Human review must establish the complete adapter dependency closure.
- **Baseline/configuration** (`runtime-baseline/before`, registry-before, Docker override paths, database-before, worker-state/Beat forecasts, release-hold receipts and journals): capture new evidence and bind its hash to the operation. Container IDs, images, config/mount/network fingerprints and registrations must match the reconciled live baseline. Baseline values can remain equal, but evidence cannot be assumed fresh because it was copied. The later reviewed adapter must read operation-bound inputs, not historical mutable output directories.
- **Tests**: historical literals and explicit closed-operation fixtures remain immutable regression inputs. New tests use isolated stores, synthetic past dates, simulation scope and test-only approval references; they cannot create a production authorization. Each test has independent claims and lifecycle records.
- **Release invariants**: approved candidate and rollback IDs, worker-only mutation scope, disabled discovery flags, no manual consumer, task/registration/schedule preservation, eight fingerprints, complete paired health policy, configuration/mount/DB guards, 210-second startup/schedule margin, 600 healthy monitoring seconds, 150-second startup grace, 1800-second monitoring cap and at least 20-minute rollback allowance are not loosened when changing operation dates. Different worker images require a separately reviewed release, not a window-data change.

## Old versus new architecture

**Old:** source-directory identity plus embedded Python dates, a second literal authorization start list, per-directory claims and mutable operation-local evidence. Reusing the code for a new period required editing qualified source and threatened accidental reuse of a closed directory.

**New:** stable `ops/worker_release/` logic; strict operation data; independent approval artifacts; exact policy/evidence/source hash binding; canonical operation UUID paths; persistent store-wide operation/approval claims; fresh operation-bound evidence; and permanent closed-operation rejection. No operation or approval generator is included.

Policy data must include all eleven phase timestamps as Singapore-offset ISO values, the exact allowed images, an eight-container baseline hash, source-manifest hash and hold hash. Invalid schemas, duplicate JSON keys, linked evidence paths, wrong IDs, out-of-repository source paths, incomplete source coverage, short monitoring/rollback allowances and mismatched approvals fail closed. There is no operation-start timestamp argument in the admission API.

Preflight samples live time before claiming and again after its callback, checks immutable bindings and every required guard, and closes on failure. Replacement requires bound successful preflight, live final-phase gates, fresh operation-bound all-zero task evidence, 210-second schedule margin, a one-use deployment claim and an exclusive replacement-attempt record. Deadline validation runs before and after replacement. Rollback cannot be called merely because an operation was admitted: it requires the matching global deployment claim and replacement-attempt record, and enforces the authorized deadline before and after the callback. A missed rollback deadline requires human emergency intervention; it never silently expands authorization.

Monitoring binds samples to the exact operation/policy and requires evidence no older than five seconds. It rejects critical worker failures, missing registrations/identity/readiness/queue/DB/unrelated-service/no-discovery-invocation evidence and restarts. It uses independently measured monotonic healthy time, requires existing enrichment success, resets the healthy interval after a recovered transient, enforces actual worker-start plus 150 seconds and the absolute startup cap, and requires completion within both the 1800-second monitoring cap and approved absolute monitoring deadline. Unresolved availability or incomplete monitoring invokes conservative worker-only rollback while authorized.

## Exact new files

- `ops/worker_release/policy.py` — strict policy/approval loading, identity/path/source/hold/baseline binding and live-clock phase checks.
- `ops/worker_release/wrapper.py` — reusable one-use lifecycle, safety evidence, replacement, monitoring and rollback orchestration.
- `ops/worker_release/qualify.py` — exact complete local release qualification runner with stdout/stderr/exit capture, immutable-image checks, historical protection and source hashes.
- `ops/worker_release/__main__.py` — **qualification-only** CLI; no deployment command is exposed.
- `ops/worker_release/__init__.py` — package marker.
- `ops/worker_release/tests/test_policy.py` — **84** isolated policy/lifecycle tests.
- `ops/worker_release/README.md` — architecture, adapter contract, approval and trust boundaries.

No historical wrapper, historical fixture, production application source, Docker Compose configuration or candidate image source was changed. Evidence and this report are additional local artifacts.

## Complete qualification

The new release wrapper qualification command is:

```powershell
python -m ops.worker_release qualify --output ops/policy-requalification-20261020/qualified-normal
python -m ops.worker_release qualify --output ops/policy-requalification-20261020/qualified-reversed --reverse-order
```

Each output directory is exclusive and is an evidence directory, not an operation directory. The command fails closed on a nonzero test exit. It runs the preserved wrapper’s exact 340-test host command, all new policy tests, the unchanged image’s 387 worker regressions and its 8 disposable PostgreSQL safety checks. It restores historical output files byte-for-byte and hashes historical source/policy/closure files. The reverse run reverses historical multi-file order, every new policy test node and the worker test-file list. It does not invoke an actual preflight, deploy, rollback or production monitoring entrypoint.

Required counts per final run: **305 original checker tests + 35 admission/deadline tests + 84 policy-isolation tests + 387 worker regressions + 8 PostgreSQL checks = 819**. The original 305 include 31 guard, 8 window, 158 other safety, 32 maintenance, 2 import-isolation, 54 complete-response and 20 diagnostic tests; none are skipped or removed.

The PostgreSQL checks use a uniquely named disposable database/container and internal QA network, not production records, volumes, credentials or queues. Candidate regression containers have production network access disabled. Before/after Docker image-ID inspection is read-only. QA cleanup results are retained.

Development evidence is kept separate from final qualification: an initial manual test command named a scratch directory whose parent had not yet been created, producing setup errors. Creating the evidence parent corrected that invocation. Initial dependency inventory decoding also required explicit UTF-8. Neither required relaxing a safety assertion or changing historical code. Earlier complete successful intermediate runs are retained, but only the final-source runs above determine qualification.

## Boundaries and next required authorization

Approval JSON records provenance on a trusted local host; it is not a cryptographic signature of the human. Administrators changing the OS clock, source, approvals or persistent ledger remain outside this boundary. A future preparation must independently establish the human approval reference and complete source provenance.

The runtime core deliberately has **no production adapter or deployment CLI**. Future separately approved preparation must bind reviewed worker-only adapters for live Docker/Celery/DB/hold/startup/health checks, replacement and verified rollback into the approved manifest. Those adapters must consume the preserved actual guards and qualified paired Cloudflare/public-origin policy, rather than fabricate booleans or reuse old dated scripts. Adapter integration, its transitive source coverage and exact operation data must be qualified before any production authorization can be executable. This report does not claim that missing future integration has already passed production qualification.

**GO for separately authorized fresh local preparation only; NO-GO for production execution now.** Do not reopen any historical operation, infer approval for a new period, create a real policy from simulation artifacts, activate discovery or release either hold. No executable/approved operation or maintenance proposal accompanies this correction.

## Final results and exact source hashes

Both final complete runs passed **819 checks each**: 305 original checker tests, 35 existing admission/deadline tests, 84 new policy tests, 387 worker regressions and 8 isolated PostgreSQL checks. **Zero failures, setup errors or skipped critical safeguards.** Reverse ordering passed. Worker output includes 24 existing dependency deprecation warnings, not test failures. Each run retained all five command exits as zero, verified candidate identity before/after and completed disposable database/anonymous-volume/network cleanup.

Verified candidate: `sha256:80a60d48ec71610c4ee2bfa266b9759638a3a4efaff4309dc5968a4af979ca96`. It was neither rebuilt nor modified. All **32 historical source/policy/closure files** in the protected operation and all **four historical closure records** retain their exact hashes. The canonical production operation store does not exist; no real approval or executable operation was created.

Exact new source hashes:

- `ops\worker_release\policy.py` — `a445e5614597a3b760b98f2051b0d586a2734568963c884bd400e9cc809c2d3c`.
- `ops\worker_release\qualify.py` — `b8ad59022b5a60ece3cbe49d3cd70d9a8b2eeaf05c5770734447d01b3c062da2`.
- `ops\worker_release\README.md` — `a12fa63aae53979bd091c1e466ddcfb71f99510c5d43cfc001bc769133562c24`.
- `ops\worker_release\wrapper.py` — `5cf1bef4cd6fd39e28a8aae30706427673bbc94419c887dd5bd10946d1d75f0a`.
- `ops\worker_release\__init__.py` — `15af6578ac66205de7700060f5beee8fdc448be24589999e5a2e119f1f673cbc`.
- `ops\worker_release\__main__.py` — `244d891e14906ffa4b1af7f3b94d06b5895f7ff40c68016d5a8a1f7b06ff0b1f`.
- `ops\worker_release\tests\test_policy.py` — `5dc2eb80618712945ece69cbfc47a4541e5bf319863105cb89fc70a53adedfba`.

Machine-readable evidence: `ops/policy-requalification-20261020/final-summary.json`, `final-source-sha256.json`, both `qualified-*` directories, `closed-history-before.json` and `all-closed-operations-before.json`. Full stdout, stderr and exit codes are retained.

**Stop here.** Await separate authorization for fresh local production-adapter integration/operation preparation; deployment requires its own later explicit authorization after that work is qualified. No holds were released.
