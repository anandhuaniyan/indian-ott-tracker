# Phase 26 — Workstream ownership and safe isolation plan

27 October 2026, Asia/Singapore. **PARTIAL; checkpoint UNSTABLE; ownership PARTIAL; isolation BLOCKED; protection FAIL; production deployment NO-GO.**

## Stop condition and evidence

Read the Phase 25 reconciliation report and its evidence. Source observations ran from `2026-10-27T16:23:08.871101+08:00` to `2026-10-27T16:24:02.359660+08:00`. The task file's modification timestamp advanced from `2026-10-27T16:23:03.009361+08:00` to `2026-10-27T16:23:25.456166+08:00`. Its sampled content hash stayed the same. This establishes metadata instability, not proof of a particular code edit or author; a same-content save/touch or intermediate rewrite cannot be distinguished. The conservative checkpoint gate is UNSTABLE. Inspection stopped before isolation or repairs. No writer was interrupted.

The source observations cover 679 application/frontend/test/migration and explicit non-secret configuration files, including 420 scoped Git status records. Hashes, byte lengths, timestamps and per-path Git status are in `ops/tv-series-phase26/CHECKPOINT-MANIFEST.json`; dependency edges, branch/commit and worktree registry are included. The manifest has the Windows read-only attribute, with its SHA-256 in `CHECKPOINT-SHA256.txt`. This protects against accidental editing, not privileged tampering; it is not a signature, source archive, backup, repository lock or independent security authority. `checkpoint-start.json` retains the first observation. No secret/configuration values were copied.

All 679 sampled content hashes matched between observations; one modification timestamp changed. Branch, commit, scoped Git status and worktree registry matched. This bounded result is not an owner-acknowledged freeze and cannot prove no intermediate writes occurred. Do not call it a stable transferable checkpoint. Existing Phase 24/25 reports and evidence were preserved.

## Repository and worktrees

Current branch: `codex/otttracker-production-domain`. Commit: `aa13a7c57ac6a12cb4c4b8bb0d9ea2c782cbc6c1`. The working tree contains extensive uncommitted TV, Pinterest and unrelated work; HEAD alone does not contain the TV implementation. No branch switch, commit, stash, reset, clean or checkout was performed.

Registered worktrees at observation:

- `C:\Users\anadh\Development\indian-ott-tracker` — `codex/otttracker-production-domain`, `aa13a7c57ac6a12cb4c4b8bb0d9ea2c782cbc6c1`.
- `C:\Users\anadh\.codex\worktrees\otttracker-release-reconciliation\indian-ott-tracker` — `codex/otttracker-release-reconciliation`, `00ba934fb800fa5b88bd021049180b510f1a7692`.
- `C:\Users\anadh\Development\indian-ott-tracker-maintenance-deploy` — detached `b674bee7b48987ede40227ef2412b613696697bb`.
- `C:\Users\anadh\Development\indian-ott-tracker-ott-deploy` — `codex/ott-calendar-notify-deploy`, `8490053b204e0ba032681bb5486429cab17640c7`.


These are registry observations only; their contents, ownership and production authority were not inferred. Neither proposed target directory was found by the initial existence check. Recheck before any future creation; never reuse an occupied destination automatically.

## Current drift identities

- `C:\Users\anadh\Development\indian-ott-tracker\alembic\versions\20241027_add_pinterest_columns.py` — Git `??`, 1776 bytes, SHA-256 `4076ad4b2a873ee32e55b42115da7bb6ba770886ce94fcf8b3095d21bee14079`; created `2026-10-27T15:58:08.140835+08:00`, modified `2026-10-27T15:58:08.141350+08:00`.

- `C:\Users\anadh\Development\indian-ott-tracker\app\tasks\pinterest_publish.py` — Git `??`, 5215 bytes, SHA-256 `8cdfb7d20d6ad1b00f52d3adab7e5de4fb336a1adc0ae77837ab52fae9ac3c7a`; created `2026-10-27T16:00:16.347823+08:00`, modified `2026-10-27T16:23:25.456166+08:00`.

- `C:\Users\anadh\Development\indian-ott-tracker\app\workers\celery_app.py` — Git ` M`, 8871 bytes, SHA-256 `900ab725f992af01a7a2b3700e736b644d12a28dfb89406ecc41d69be8d1862c`; created `2026-08-26T22:47:02.112739+08:00`, modified `2026-10-27T16:11:57.003890+08:00`.

All three content hashes equal the last Phase 25 checkpoint. The task timestamp advanced since Phase 25 and again during Phase 26; earlier Phase 25 task hashes were superseded, not discarded. Migration and Celery content remain as previously inspected. The full Git HEAD diff is not equivalent to the post-Phase-24 delta.

## Ownership classification and limitations

**TV Series feature scope confirmed:** `frontend/src/features/tv/`, `app/models/series.py`, `app/schemas/series.py`, `app/repositories/series_repository.py`, `app/api/v1/series_public.py`, `app/api/v1/series_account.py`, series metadata/ingestion/availability/jobs services, `app/workers/series_tasks.py`, `tests/test_series_phase*.py`, and revision `s01a2026series_add_series_domain.py`. Content, API relationships and the Phase 2–4/20–23 reports establish feature scope. Series inclusion, isolated queue/schedules and signal exclusions in shared Celery were already in the Phase 24 baseline. This is not confirmation of an accountable human owner.

**Pinterest feature scope confirmed:** `app/tasks/pinterest_publish.py` and the invalid Pinterest revision operate on Pinterest/movie publication state. Dependencies include `app/models/pinterest.py`, `app/api/v1/pinterest.py`, the `app/services/pinterest/` package and its token/client/image services. Phase 25 records matching older task content and a reported Celery edit from the chat titled **Pinterest Pin Automation** (`6ae054d3-5a88-83ec-834d-2866208d692b`), which relays Antigravity work. This corroborates a possible originating session; it is not independent proof of the exact writer or current revision ownership. No session was messaged.

**Shared infrastructure:** `app/workers/celery_app.py`, `app/workers/tasks.py`, `app/config/settings.py`, `app/main.py`, `app/models/__init__.py`, `frontend/src/app/App.jsx`, common styling/navigation, build configuration and Alembic integration require hunk-level ownership. The movie reconciliation schedule/signals have separate prior evidence in `docs/missing-movie-reconciliation-20261012.md`. Shared files cannot be assigned wholesale to either new workstream.

**Ownership unresolved:** accountable Pinterest, TV and shared-worker reviewers, current filesystem writer, permission to transfer each dirty dependency, and all unrelated dirty hunks. Authentication/recovery, Journey, Chess, Instagram, OTT corrections and held historical migrations remain outside this plan. No filename, timestamp or chat report alone establishes authorship or approval. No owner is designated here.

## Conditional worktree structure — not created

After a stable owner-acknowledged checkpoint and explicit approval, propose:

- `C:\Users\anadh\Development\otttracker-tv-series`, proposed branch `codex/tv-series-isolated`.
- `C:\Users\anadh\Development\otttracker-pinterest`, proposed branch `codex/pinterest-isolated`.


Both would start from the explicitly approved common Git base (the observed HEAD is a development candidate, not a qualified production baseline). Worktrees do not inherit dirty tracked files or untracked files. A bare worktree creation would omit the implemented TV work. No existing worktree or branch will be repurposed.

Lossless transfer procedure for later approval:

1. Obtain explicit acknowledgement from the active writer and TV/shared-worker reviewers that the named files/hunks will not change during capture. Recheck all hashes, Git/index status, branch and worktrees before and after capture. Stop on any difference.
2. In a new local evidence directory, retain exact original bytes for every selected tracked/untracked file and the approved Git base. Capture binary tracked differences against that base, covering staged and unstaged content, with separate index-state metadata. Do not use plain `git diff` alone: it omits staged/untracked work. Exclude credentials, `.env`, databases, media, live ingestion settings and quarantined runtime files. Preserve file modes and symlink identity where relevant. No capture is complete until its manifest verifies.
3. Obtain a path/hunk allowlist for each workstream. Shared files need reviewed split patches and before/after hashes, not blanket copies. Preserve the original full shared-file bytes outside executable paths so a split cannot lose unrelated hunks.
4. Create new worktrees only after approval. Transfer tracked patches with precondition checks in destinations and byte-verified copies for approved untracked files; never overwrite pre-existing destination files. Leave all originals and the original index untouched.
5. Do not transfer the invalid untracked revision into either executable `alembic/versions` chain. Preserve its exact bytes only as evidence outside that chain (for example a `.PROPOSED.txt` file). No source is deleted/moved from the shared tree. A corrected Pinterest revision needs separate approval.
6. Verify the destination against the per-workstream manifest, inspect dependency closure and run synthetic tests with unique Compose projects/ports/volumes, live credentials absent, publishers and schedules off. Do not attach production media or databases. Quarantined authentication dependencies cannot be copied or repaired implicitly; an unmet dependency blocks qualification.
7. Do not commit or clean the original repository. Proposed new commits, if needed, require separate explicit approval. Rollback for transfer errors means stop using the destination and preserve its diagnostic state; original source/index and evidence remain authoritative. Do not recursively delete new work without approval.


## Shared Celery proposal

The exact post-Phase-24 addition is `, "app.tasks"` on the Celery constructor include list. The hash-confirmed prior list is `["app.workers.tasks", "app.workers.series_tasks"]`. No other post-baseline Celery change was found. Content and the matching chat report link the addition to intended Pinterest task discovery, but current author/owner remains unconfirmed.

Including the namespace `app.tasks` does not explicitly import `app.tasks.pinterest_publish`; task registration and `on_after_configure` callback timing remain unqualified. Unexpected future code placed in this shared namespace could acquire import side effects. Loading the actual task module can register hourly/15-minute publishing callbacks and use the default queue, existing movie models/services, database sessions and global success/failure handlers. Thus no unconditional claim that movie jobs are unaffected is justified.

**Minimal TV correction proposed only in the future TV worktree:** remove exactly `"app.tasks"` from the include list, preserving the TV include, `series_schedule()`, isolated routing, series signal handling and existing movie-reconciliation hunks. The TV worktree would not receive the Pinterest task module. No change is proposed to the shared original until its owner separately approves it.

**Pinterest destination:** do not replace the namespace include with an unconditional child import. Prepare a separate reviewed patch for explicit `app.tasks.pinterest_publish` registration only behind a default-off flag, disabled external publishing, a dedicated queue and gated deterministic Beat entries. This requires owner-approved changes to the task file/settings and shared-worker hunks; exact patch/hashes must be reviewed before application. It is a follow-on design, not permission to repair now.

Independently test the TV correction against the preserved baseline using synthetic registry/schedule/queue/signal fixtures: movie task names and schedules unchanged, TV still registered with schedules OFF, no Pinterest task/import/periodic dispatch, no production access. Pinterest ON/OFF registration, callback duplication, failure signals and queue isolation require separate tests. No worker was started for this plan.

## Pinterest migration correction proposal

The current revision still has SQL-style `--` at line 1 and an indented top-level `down_revision`. Its parent is `<previous_rev>`. These are syntax/graph blockers; no execution was attempted. Existing revision `a1b2c3d4f5e6` already creates `retry_count` and `last_error`, so adding them again is unsafe. Downgrade would delete those pre-existing columns and their data. Nullable-template changes also conflict with the model and can make NOT NULL rollback fail; proposed uniqueness needs duplicate/NULL semantics and model agreement.

Proposed strategy: preserve the invalid untracked draft as non-executable evidence, exclude it from both new replay chains, and have the Pinterest owner approve a fresh additive revision based on a statically reviewed actual migration graph and a consistent synthetic schema. Do not invent a parent, stamp the graph or alter historical migrations. Add only genuinely missing, required fields such as cost tracking after the model contract is approved; never re-add existing retry/error columns. Define exact upgrade preconditions and downgrade operations that remove only objects introduced by that revision. Reversing any newly stored data requires an explicit loss policy; do not call it lossless.

A later revision cannot cure an earlier invalid Python draft left in the executable graph. Resolving the original shared-tree draft would require separate approval to edit or relocate it with byte-preserved evidence. This phase authorizes neither. Fresh replay, populated-schema upgrade/downgrade, duplicate/NULL handling and movie/TV/Pinterest data preservation need disposable PostgreSQL tests after an exact patch is approved.

## Precise approval inventory

All entries below are proposals, not actions taken. Human owners are not yet assigned.

1. **Both proposed directories and branches:** create isolated worktrees and byte-verified transfer packages from an approved checkpoint. Reason: stop shared-source collisions. Required owners: TV and Pinterest leads plus repository owner. Risk: missing dirty dependencies or copying held work. Rollback: original tree/index remain unchanged; stop using destinations, retain evidence, no automatic deletion.
2. **TV destination `app/workers/celery_app.py`:** remove only the `app.tasks` include addition. Reason: isolate unrelated discovery. Required owners: TV/shared-worker reviewers. Risk: accidental loss of shared hunks. Rollback: restore only this approved destination patch from exact saved bytes; never use a broad Git revert.
3. **Pinterest draft migration:** preserve an evidence-only copy outside executable migration paths; later author a separately approved corrected revision in the Pinterest destination. Required owners: Pinterest/schema reviewer. Risk: invalid graph, duplicates and downgrade loss. Rollback: discard no originals; retain proposal and disposable test evidence. No production rollback is proposed.
4. **Pinterest task/settings/worker hunks:** prepare, then seek approval for an exact default-off registration/schedule/queue patch. Required owners: Pinterest/shared-worker reviewers. Risk: unwanted publishing and movie-worker side effects. Rollback: revert only approved destination patch to saved bytes and keep publishers OFF. The current request does not authorize writing that runtime patch.
5. **Shared TV integration files and dependencies:** approve explicit hunk/path manifests before transfer. Required owners: TV and affected feature reviewers. Risk: importing auth/Journey/movie changes without approval. Rollback: preserve originals, reject incomplete destination candidates rather than modify quarantined code.


Because the checkpoint is UNSTABLE, no isolation/repair implementation approval is being treated as actionable. The immediate owner action is to identify responsible reviewers and confirm a stable capture interval. Once obtained, revalidate hashes and present the final per-path/hunk transfer manifest and exact runtime patches for explicit approval. Do not grant a blanket approval that bypasses ownership or stability checks.

## Final gates and safety

**Checkpoint UNSTABLE; ownership PARTIAL; worktree isolation BLOCKED (conditional structure documented); Celery reconciliation BLOCKED (minimal proposal documented); Pinterest migration BLOCKED (repair strategy documented); protection FAIL; production deployment NO-GO.**

Only the Phase 26 report and local manifest/evidence were created. No application files, prior reports, protected artifacts or Git state were intentionally modified; the observed timestamp change is external/unattributed. No worktree was created and no plan was executed. No deployment, database access/write, migration, container/worker restart, credentials/auth change, media access, spending or hold removal occurred. Production unchanged means unchanged by this task, not a live production audit. Existing 137 frontend tests and 28 browser scenarios remain historical passes; no runtime changes justified rerunning them. Manual screen-reader verification remains blocked.

## Continuation — completion claim reverified, 27 October 2026

**New bounded checkpoint: STABLE. Ownership: PARTIAL. Stage A isolation proposal: prepared for approval. Full reconciliation: BLOCKED. Protection: FAIL. Production deployment: NO-GO.** The earlier unstable evidence remains unchanged.

### Processes, sessions and observation

The initial sandbox CIM query could not access host processes; its empty process result was not accepted as inactivity evidence. Authorized read-only host inspection found 13 Antigravity IDE processes, two language servers and other Node processes. Metadata was saved without command lines or credentials in processes-start.json and processes-end.json under ops/tv-series-phase26/reverification-20261027/. Presence and whole-process I/O counters cannot identify repository writers. No process was stopped.

The related chat titled Pinterest Pin Automation was idle in the Codex inventory. Its latest retrieved turn contained an attachment notice, not independently verified completion evidence. The Codex API does not expose Antigravity's execution state. Other listed Codex tasks were inactive apart from this task. No chat was messaged or interrupted. Completion is therefore not independently verified as a session state.

A 90.39-second observation controller captured ten full-file hash samples of 913 application, frontend, script, test, migration and selected non-secret configuration files. Sample endpoints were 2026-10-27T16:45:43.986426+08:00 and 2026-10-27T16:47:11.132428+08:00; controller duration includes initial capture. FileSystemWatcher covered the full observation. **All sampled content hashes, metadata, Git status, branch, HEAD and worktree registry matched; zero relevant filesystem events and zero watcher errors occurred.** The watcher was disposed and subscriptions removed.

This supports no observed source writing during that interval. It does not prove every development session has ended, identify arbitrary writers, or guarantee future stability. Running IDE processes alone are neither a failed checkpoint nor proof of completion. Obtain an owner acknowledgement not to write during capture and recheck immediately before any future transfer.

The new read-only STABLE-OBSERVATION-MANIFEST.json binds complete-file hashes, timestamps, per-path Git status, branch/commit and worktree registry. Ten samples and filesystem-events.json preserve the underlying evidence. VERIFICATION.json lists all 31 Pinterest-named source/script/test/migration files plus detailed comparisons. No prior manifest was overwritten or relaxed. Scope excludes credentials, backups, media and unrelated external files; this is not a full backup or independent immutable authority.

### Drift and migration findings

The Pinterest task changed since the earlier Phase 26 checkpoint; its current static parse passes. Celery and the invalid migration retain their Phase 25 hashes. The migration still fails static parsing at line 1. No task or migration was imported or executed, and syntax PASS is not functional qualification.

An additional protected difference was found: app/core/session_policy.py changed since the earlier checkpoint. Only hash/metadata comparisons were performed on that authentication file; its content was not inspected or changed. It is excluded from proposed transfers. Ownership and authorization remain unresolved, and this difference is not attributed to Pinterest. The exact before/after hashes are in VERIFICATION.json. Historical 137/28 test results do not qualify this new authentication drift. Protection remains FAIL.

The unchanged migration still has invalid Python, an indented top-level parent assignment, the placeholder parent, duplicate retry/error additions and destructive downgrade risks documented above. A syntax-only repair is insufficient. Preserve it outside executable migration chains in any new destination. Its corrected schema, actual parent, model agreement and exact upgrade/downgrade patch require separate Pinterest/schema-owner review. No repair is approved or applied.

### Exact Stage A proposal — not executed

ISOLATION-TRANSFERS.PROPOSED.json in the new evidence directory enumerates 75 proposed transfer entries: 43 TV-exclusive paths, 31 Pinterest-related paths and one TV destination Celery transformation. Each specifies source hash, exact destination, action, owner status, risk and rollback. Pinterest migrations, including the invalid draft, are proposed as evidence text outside executable migration paths. Originals are preserved. This is a review proposal, not a complete runnable release.

Proposed scaffolding remains the two previously named directories and branches: otttracker-tv-series on codex/tv-series-isolated and otttracker-pinterest on codex/pinterest-isolated, based on observed commit aa13a7c57ac6a12cb4c4b8bb0d9ea2c782cbc6c1. Neither was created. Before creation confirm destination/branch vacancy, unchanged hashes/Git identity and an owner write hold. Worktrees do not inherit uncommitted work, so verified transfers are necessary. Preserve source/index, staged and unstaged state, original bytes and line endings. Never commit, stash, reset, clean or overwrite existing work implicitly.

TV-CELERY-ISOLATION.PROPOSED.patch removes only the app.tasks include from the future TV destination. It retains existing TV registration, isolated queue/schedules/signals and movie-reconciliation changes. Preconditions and resulting full-file hash are in the transfer proposal. The shared original and Pinterest destination remain unchanged. Do not reverse the entire HEAD diff or introduce an unconditional Pinterest child-module import. Runtime task registry, Beat, routing and movie equivalence remain untested.

Stage A deliberately excludes blanket transfers of mixed settings, main application/model registration, React router, worker tasks, requirements and Compose changes. Their exact hunk splits, dependency closure and any quarantined dependencies remain Stage B blockers. Do not start services or claim these worktrees are independently runnable from Stage A alone. The initial proposal preserves feature files for isolation review; it does not silently import authentication, Journey, Chess or unrelated features.

### Required approvals and stop conditions

1. Confirm accountable Pinterest, TV and shared-worker reviewers and acknowledge a capture interval without writes. Do not stop other sessions without authorization.
2. Approve Stage A only: the two named worktree/branch creations, the 75 enumerated transfers with evidence-only migration handling, and the exact TV-destination include patch. Revalidate all source hashes immediately before execution and abort on any difference. Original-source and production modifications are excluded.
3. Keep Stage B blocked pending exact shared-file patch review, protected authentication drift ownership review, and separate Pinterest migration/task scheduling proposals. Standalone runtime qualification and any commits require their own explicit scope approval.

Rollback for Stage A means leave original source/index intact, stop using an unqualified destination, and retain diagnostic evidence. Do not automatically delete destinations or discard subsequent edits. No production rollback is in scope.

**Conclusion:** bounded stability is demonstrated and a precise Stage A isolation proposal is ready for owner review. A universal absence of active writers and Antigravity session completion are not proven. Full isolation/reconciliation is not unconditionally ready. Production remains unchanged by this task, deployment NO-GO, and all holds remain. Only reports/evidence and a proposed patch were written; no application changes, worktrees, migrations, publishing, production access or container operations occurred.

### Exact closing identities for the continued checkpoint

- `C:\Users\anadh\Development\indian-ott-tracker\app\tasks\pinterest_publish.py`: SHA-256 `137e2897bf26ca0c45d6f72f44d82ba15128b1d74becf23a4cb5d349e800a9a0`, 5346 bytes, Git `??`; created `2026-10-27T16:00:16.347823+08:00`, modified `2026-10-27T16:36:16.144693+08:00`.

- `C:\Users\anadh\Development\indian-ott-tracker\app\workers\celery_app.py`: SHA-256 `900ab725f992af01a7a2b3700e736b644d12a28dfb89406ecc41d69be8d1862c`, 8871 bytes, Git ` M`; created `2026-08-26T22:47:02.112739+08:00`, modified `2026-10-27T16:11:57.003890+08:00`.

- `C:\Users\anadh\Development\indian-ott-tracker\alembic\versions\20241027_add_pinterest_columns.py`: SHA-256 `4076ad4b2a873ee32e55b42115da7bb6ba770886ce94fcf8b3095d21bee14079`, 1776 bytes, Git `??`; created `2026-10-27T15:58:08.140835+08:00`, modified `2026-10-27T15:58:08.141350+08:00`.

- `C:\Users\anadh\Development\indian-ott-tracker\app\core\session_policy.py`: SHA-256 `2ffe4cc4cffac1b438953496bf3f7705c29824babef8254a4292f7cb39e37b4d`, 868 bytes, Git `??`; created `2026-10-21T07:36:42.597363+08:00`, modified `2026-10-27T16:39:37.568532+08:00`.

## Final pre-execution review — 27 October 2026

The owner tightened Stage A exclusions. PHASE-26-STAGE-A-PREEXECUTION-REVIEW.md supersedes the earlier execution-readiness implication: 0 execution-eligible / 75 excluded, 42 TV-owned conditional candidates, worktree safety FAIL, checkpoint STABLE in bounded samples. No worktrees, copies or patches executed. Exact decisions are in ops/tv-series-phase26/stage-a-preexecution-review/TRANSFER-DECISIONS.json.
