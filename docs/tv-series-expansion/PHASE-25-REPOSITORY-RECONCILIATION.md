# Phase 25 — Repository drift investigation and reconciliation proposal

Observed 2026-10-27T16:18:55.220694+08:00 (Asia/Singapore). **Investigation COMPLETE; ownership PARTIAL; protection FAIL; deployment NO-GO.** Reconciliation is proposed only. No application, migration, schedule, credential or production change was made.

## Scope and method

Read both Phase 24 reports, their baseline and continuation evidence. Inspected current files, Git status/history/diffs, references, dependencies and source configuration defaults. Used `ast.parse` without importing application modules. No Alembic command, migration, Celery task, scheduler, worker, database connection or container command was run. No protected backup or secret was accessed. Timestamps describe filesystem metadata, not reliable proof of authorship.

## Exact drift inventory

### `alembic/versions/20241027_add_pinterest_columns.py`

Exact path: `C:\Users\anadh\Development\indian-ott-tracker\alembic\versions\20241027_add_pinterest_columns.py`. Git status `?? alembic/versions/20241027_add_pinterest_columns.py`; 1776 bytes. SHA-256 `4076ad4b2a873ee32e55b42115da7bb6ba770886ce94fcf8b3095d21bee14079`. Created `2026-10-27T15:58:08.140835+08:00`; last modified `2026-10-27T15:58:08.141350+08:00`.

Untracked; no path history returned by `git log -- <path>`. This does not establish the creator or rule out history under another name.

### `app/tasks/pinterest_publish.py`

Exact path: `C:\Users\anadh\Development\indian-ott-tracker\app\tasks\pinterest_publish.py`. Git status `?? app/tasks/pinterest_publish.py`; 5214 bytes. SHA-256 `38ddecd85f48db48162dfdbda0a147904307482f6409df3e1bed4c6486979123`. Created `2026-10-27T16:00:16.347823+08:00`; last modified `2026-10-27T16:16:46.412714+08:00`.

Untracked; no path history returned by `git log -- <path>`. This does not establish the creator or rule out history under another name.

### `app/workers/celery_app.py`

Exact path: `C:\Users\anadh\Development\indian-ott-tracker\app\workers\celery_app.py`. Git status `M app/workers/celery_app.py`; 8871 bytes. SHA-256 `900ab725f992af01a7a2b3700e736b644d12a28dfb89406ecc41d69be8d1862c`. Created `2026-08-26T22:47:02.112739+08:00`; last modified `2026-10-27T16:11:57.003890+08:00`.

Tracked with uncommitted changes. Latest path commit is `aa13a7c` (2026-09-30, production hardening/account support); older returned commits `c58888e` and `6d8974f`. Committed history cannot identify the author of the current working-copy edits.

The migration content matches Phase 24. The task file has changed since the Phase 24 hash `639a4c0cf1d22a0e8ad11d13347ba648c7e521579c36123d2d30c4eec181737b` (4,149 bytes); current content is 5,214 bytes and adds ZoneInfo/advisory-lock handling. The Celery hash still matches the Phase 24 continuation. No file was reverted to either historical state.

## Invalid migration findings and dependencies

The proposed revision `20241027_add_pinterest_columns` attempts to alter `pinterest_pins.template`, add a unique constraint on `(movie_id, pin_type, template)` and add `retry_count`, `last_error` and `cost_estimate_usd`. It does not directly alter TV or movie tables.

Confirmed static blockers:

- `ast.parse` fails at line 1: SQL-style `--` comment is invalid Python.
- A leading space before top-level `down_revision` is another syntax problem, masked by the first failure.
- The dependency is the unresolved string `<previous_rev>`, not a qualified migration parent. Do not guess a parent from the date or filename.
- Existing revision `alembic/versions/a1b2c3d4f5e6_add_pinterest_tables.py` already creates `retry_count` and `last_error`. A normal replay reaching this proposal would attempt duplicate columns even after syntax repair.
- The model still declares `template` non-nullable, unlike the proposal. The new cost column has no matching model field. The existing uniqueness rule covers `(movie_id, pin_type, platform)`; the proposed constraint name mentions board but contains no board ID. These are unresolved schema-contract decisions.


The default change does not backfill existing values. Downgrade drops retry/error columns that predate this proposal and would destroy unrelated historical Pinterest state; reapplying NOT NULL can fail after NULL templates are admitted. New uniqueness can fail on existing duplicates and nullable template values need an explicit uniqueness policy. These require synthetic PostgreSQL upgrade/downgrade tests within the Pinterest workstream after approval. No data checks or migrations were executed here.

Because Alembic loads revision source to construct its graph, this file can block shared revision discovery before TV upgrades are considered. A later additive migration cannot repair an earlier Python import failure. Preserve it pending owner coordination; do not run or silently repair/remove it to pass the TV gate.

## Celery drift: distinguish HEAD from the Phase 24 baseline

A retained Phase 9 image-context copy has SHA-256 `d65ad66c046c8d60ca88518c3e0979c0c911f0feb6159ef088f237db50cac129`, exactly matching the Phase 24 baseline entry. Comparing that verified copy with current source produces one changed line: adding `app.tasks` to `include`, alongside existing `app.workers.tasks` and `app.workers.series_tasks`. The exact diff is retained in `ops/tv-series-phase25/phase24-celery-diff.txt`.

The much larger diff against Git HEAD also contains earlier changes:

- TV: inclusion of `app.workers.series_tasks`, suppression of series success/failure signals from movie operation notifications, conditional `series_schedule()` and routing `series.refresh` to `series_ingestion`. Phase 4 ingestion report explicitly documents these changes. They were already in the Phase 24 baseline.
- Movie discovery: conditional `movies.missing_reconciliation` schedule and its signal exclusions. Existing `docs/missing-movie-reconciliation-20261012.md` and `docs/clean-reconciled-release-20261012.md` document that work; it also predates the Phase 24 baseline.


Do not revert the entire shared file or its entire HEAD diff. Doing so would remove independently developed TV and movie behavior. Current source defaults keep series ingestion/schedules and movie reconciliation disabled; actual production configuration was not inspected or inferred.

`app/tasks` currently contains `pinterest_publish.py` without an `__init__.py`. The include names the namespace package, not the task module. No explicit import of `app.tasks.pinterest_publish` or matching task dispatch references were found in the inspected app/tests. Namespace-package importability does not imply child-task discovery. No reliable worker registration or Beat execution PASS is possible without isolated runtime tests.

If the child module is loaded, it defines hourly candidate generation and 15-minute publishing through `on_after_configure`, without a local off-by-default publishing gate. Callback timing, duplicate registration and queue isolation are unqualified. There is no dedicated Pinterest task route in this file; new tasks may share the default movie queue. Existing task-success/failure handlers would also see Pinterest tasks and write operation status/notifications. These are potential shared-worker effects, not evidence of production execution.

## Task dependencies and concrete risks

The task imports the shared Celery app, `SessionLocal`, settings, `Movie`, `PinterestPin` and existing `create_pin_candidate`/`publish_pin` helpers. Those helpers may commit, generate image files and call Pinterest through token/client helpers. Do not import or invoke the new task simply to check registration against a live environment.

Current statically observed problems requiring owner review:

- Requirements pin SQLAlchemy 2.0.51; the advisory-lock calls pass plain SQL strings to `Session.execute`, which requires explicit textual SQL wrapping. These task paths have not been runtime-qualified.
- Session-level advisory locks must remain pinned to the same physical database connection. The called helpers commit; relying on a pooled Session without connection-affinity proof risks ineffective locking or leaked locks. Unlock in `finally` can also mask an earlier failure and prevent `close()` if unlock raises.
- Generation uses UTC midnight for movie selection but SGT midnight for its publishing counter, so their day boundaries differ.
- Generation and publishing use different lock IDs; the full eligibility/budget/idempotency lifecycle is not proven by two isolated locks.
- Publishing selects `READY_FOR_REVIEW` records. The helper can submit pins when a board and token exist without an explicit approval-state check at this call boundary. Preserve the existing review and rights policies until the owner explicitly reconciles them.
- API publish success followed by local transaction failure requires reconciliation/idempotency proof before retries are safe. No actual duplicate publication is claimed here.


Dependency Git status is already dirty for `app/models/pinterest.py`, `app/services/pinterest/client.py`, `app/services/pinterest/oauth_state.py`, `app/services/pinterest/publishing.py`; `app/services/pinterest/token_manager.py` and `app/workers/series_tasks.py` are untracked. These are dependency context, not additional newly detected Phase 24 drift: the baseline comparison below identifies the new exceptions. None was edited here.

## Ownership classification

**A. Confirmed TV feature scope:** the series-specific shared-worker hunks and `app/workers/series_tasks.py`, corroborated by the Phase 4 report and hash-matched Phase 24 baseline. This confirms technical workstream scope, not the human author.

**B. Confirmed Pinterest feature scope:** the two unexpected files concern Pinterest tables/candidate publishing. Functional content and helper references establish scope. Phase 24 records read-only evidence from the chat titled **Pinterest Pin Automation** (`6ae054d3-5a88-83ec-834d-2866208d692b`): user-pasted Antigravity output includes the exact task path, matching older code and a reported Celery edit. It discusses migration planning, but does not prove this exact migration writer. This is corroboration of a possible originating development session, not OS-level creation evidence.

**C. Shared infrastructure:** `app/workers/celery_app.py` has TV, movie reconciliation, and Pinterest-related scope. The new `app.tasks` include is consistent with the reported Pinterest edit; preserve pre-existing TV/movie hunks.

**D. Unknown ownership:** exact filesystem writers, accountable current owner, authorization of these particular live working-copy revisions, and any later edits remain unverified. No session was messaged/interrupted. No one has been designated owner by this investigation.

## Proposed reconciliation — not executed

1. **Migration: preserve unchanged and coordinate.** Ask the Pinterest workstream owner to confirm ownership and desired schema. After explicit approval, isolate an exact copy in a separately authorized worktree/branch; prepare a reviewed replacement/repair proposal with a real parent, nonduplicated columns, model agreement and nondestructive downgrade. Do not automatically move/delete the shared original.
2. **Task module: preserve unchanged and coordinate.** Have the owner qualify current code in synthetic isolated fixtures with network publishing disabled. Propose exact fixes for SQL text, connection-affine locks, day boundaries, review/rights state, retries, queues and default-off scheduling. Apply nothing until its file scope is approved.
3. **Shared Celery configuration: preserve unchanged pending joint review.** Propose isolating only the Pinterest include hunk in the Pinterest patch, preserving all baseline series/movie hunks. Decide explicit child-module registration and gated schedules with the worker owner; validate task registry, Beat entries and signal side effects in an isolated broker/database before any adoption.
4. **Dependencies: investigate further; preserve.** Inventory Pinterest service/model changes with that owner. Do not treat already-dirty dependencies as disposable or silently include them in a TV release.
5. **TV isolation: require approval for an exact copy/export or separate worktree.** Build a file/hunk-specific release manifest from a verified baseline, retaining intended TV and approved movie changes. No broad reset/clean/checkout, automatic stash, destructive move or blanket allowlist acceptance.
6. **Requalification after approved changes:** test migration graph/fresh replay/upgrade/downgrade and data preservation with disposable PostgreSQL; test disabled/enabled registration and queues with disposable Redis/workers and synthetic Pinterest clients; rerun only affected TV/movie ingestion regressions. Record new hashes and the approved provenance before reviewing the protection gate.

## Safety, preserved evidence and decision

A read-only comparison against Phase 24 finds 6,677/6,678 original paths matching. The unexpected paths are exactly the two Pinterest additions and shared Celery file; their presence remains **FAIL**, not a baseline exception. Phase 24 reports/evidence were not overwritten or relaxed. Snapshot scope is bounded and cannot guarantee other concurrent work has stopped.

Existing 137 passing frontend regressions and 28 browser scenarios are preserved historical results, not rerun or relabelled as new Phase 25 passes. No UI change warrants repeating them for this investigation. Manual reader verification remains BLOCKED from Phase 24.

**Production unchanged by this investigation:** only local report/evidence files were written. No production connection or live-health inspection was attempted, so this is an action-scope assurance rather than a new production fingerprint attestation. No database writes/migrations, workers, containers, schedules, credentials, authentication, TV activation, advertising, cloud resource or release hold was changed.

**Independent workstreams affected:** a malformed shared Alembic graph can block TV and other releases; the shared worker may affect movie, notification and series execution if deployed. Pinterest is a separate workstream and must retain its files. No runtime effect on production was tested or asserted.

**Actions requiring explicit owner approval:** establish ownership/coordination, approve exact per-file or per-hunk repairs, approve any copy/isolation worktree and manifest adoption, then approve isolated runtime qualification. Production authorization is separate and not requested. Current approval authorizes this investigation/report only.

**Next action:** obtain Pinterest/shared-worker ownership confirmation and explicit approval for the scoped isolation-and-repair proposal above. Until then preserve all files and all holds. **Deployment remains NO-GO.**

## Closing concurrent-change exception

The task file changed again while Phase 25 was inspecting it. At 16:20:48 SGT, its closing hash was `8cdfb7d20d6ad1b00f52d3adab7e5de4fb336a1adc0ae77837ab52fae9ac3c7a`, different from the initially inspected `38ddecd85f48db48162dfdbda0a147904307482f6409df3e1bed4c6486979123`. Migration and Celery hashes matched at that closing check. `closing-verification.json` deliberately retains the mismatch. Phase 25 did not modify the task.

A subsequent bounded observation at `2026-10-27T16:21:20.214209+08:00` records SHA-256 `8cdfb7d20d6ad1b00f52d3adab7e5de4fb336a1adc0ae77837ab52fae9ac3c7a`, 5215 bytes, creation `2026-10-27T16:00:16.347823+08:00`, modification `2026-10-27T16:20:50.808455+08:00`, Git status `?? app/tasks/pinterest_publish.py`; PASS static parse only. See `concurrent-task-update.json`. These are time-specific observations, not a frozen release.

The task-specific risk analysis above describes the initial inspected snapshot, not a claim that later edits retain or resolve those problems. The latest task implementation remains UNQUALIFIED; do not apply a repair derived from an obsolete hash. Ownership provenance remains PARTIAL and protection FAIL. Arrange an explicitly agreed stable review checkpoint with the owning workstream, then inspect its exact final diff before seeking modification approval. Do not interrupt or overwrite concurrent work. No repeated runtime tests or automatic reconciliation were attempted.
