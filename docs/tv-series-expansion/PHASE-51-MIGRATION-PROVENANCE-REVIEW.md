# Phase 51 — Migration provenance and dependency graph review

28 October 2026, Asia/Singapore. **Read-only review COMPLETE; root cause CONFIRMED; provenance PARTIAL; full revision graph INVALID.** Protected migration UNCHANGED. Remediation is a conditional proposal, not an approved patch. Applied status UNKNOWN; isolated PostgreSQL UNVERIFIED. **P1 blockers resolved this phase: 0; remaining: 9. Production UNCHANGED; deployment NO-GO.**

## Scope and evidence boundary

Repository: `C:\Users\anadh\Development\indian-ott-tracker`.

Reviewed the Phase 49 audit, Phase 50 consistency report/current register, Phase 24–26 concurrent-file/provenance findings, Phase 9 migration/schema rehearsal metadata, Phase 33/34/46 isolation gates and selected historical backup verification metadata. Inspected local Git history/index/tree and revision sources. No migration module, Alembic env.py, application startup/settings or database driver was imported by the new checks. Source was parsed as text/AST only. No production or Docker command was issued; no database was connected, queried, stamped, upgraded, downgraded or restored.

Evidence lives in `ops/tv-series-phase51/`: `review-evidence.json` contains all revision metadata, Git command results, fingerprints and graph edges; `retained-metadata.json` contains selected historical records and a bounded exact-ID reference index; `backup-metadata-summary.json` contains historical backup metadata only. `validation.json`/`diagnostic-tests.log`, baseline/protection and artifact hashes distinguish tests from qualification. Historical evidence/registers were preserved.

## Exact affected source and root cause

- File: `alembic/versions/20241027_add_pinterest_columns.py`.
- Recovered revision literal: **20241027_add_pinterest_columns**.
- Recovered declared parent: **<previous_rev>**, an unresolved placeholder, not a real revision.
- depends_on and branch_labels: None.
- Direct dependent revisions: **none declared** among all inspected revision/down_revision/depends_on metadata. Therefore no declared transitive descendants either. This does not make the file harmless: Alembic discovers/imports revision files before selecting the requested TV path.
- Size: **1,776 bytes**.
- SHA-256: **4076ad4b2a873ee32e55b42115da7bb6ba770886ce94fcf8b3095d21bee14079**.

Actual `ast.parse` fails with **SyntaxError: invalid syntax, line 1, offset 12**. Line 1 begins with SQL-style `-- Alembic migration ...`, which is not a Python comment. In-memory analysis commenting only that line exposes **IndentationError: unexpected indent, line 14**, at the indented top-level down_revision assignment. Commenting the first line and dedenting line 14 **only in an analysis string** makes AST parsing succeed, but leaves the missing parent unchanged. No corrected migration file or executable repair patch was written.

The file is an unfinished proposal in the active revision directory, not merely a misplaced comment. Assigning a guessed parent or appending a new migration cannot safely repair it. Its DDL also duplicates columns and its reversal is not safe for those pre-existing columns.

## Git and creation provenance

Current `git status --short -- <exact path>` is `??`; `git ls-files` and `git ls-tree HEAD` contain no entry. `git log --all -- <exact path>` and the bounded `git log --all -S 20241027_add_pinterest_columns -- alembic` content history contain no commit. No remote was fetched or altered. The repository reports non-shallow, but these conclusions still cover only available local objects/refs, not every external repository, deleted/unreachable object or deployment artifact.

Observed HEAD: **aa13a7c57ac6a12cb4c4b8bb0d9ea2c782cbc6c1**, authored 30 September 2026, message `feat: complete OTTTracker production hardening and account/support release`. This identifies the checkout history, not the deployed image or author of the untracked file.

**Is the failure committed?** It is not present at this path in HEAD/index or the available path/content history. **Was it introduced by a tracked local edit?** There is no tracked original to diff against: it is an untracked addition. That is evidence of working-tree introduction, not evidence identifying a person/process or proving it was never shipped elsewhere. **Does it differ from its original committed version?** No original committed version was found; this comparison cannot be made. Do not describe a missing Git base as a verified identical committed version.

The Phase 24 concurrent observation states that the file was absent from that phase's opening baseline and later appeared untracked; that task did not create or execute it. It recorded the same size/hash, creation time **27 October 2026 15:58:08.1408347 SGT** and modification time **15:58:08.1413499 SGT**. Phase 25/26 repeated that fingerprint and documented both syntax errors, the placeholder and DDL overlap. The new read-only scan found **15 retained fingerprint records, all matching current bytes**. This establishes content continuity across those retained captures, not author identity or trustworthy creation time. Filesystem/header dates are not audit-grade authorship; the filename's 20241027 and header's 2026 date must not be treated as reliable migration ordering.

Phase 24 reported a possible separate Pinterest automation workstream origin, but explicitly left filesystem attribution unverified. This review does not upgrade that possibility into proven authorship. No other chat was messaged, no development session stopped, and no writer exclusivity was assumed. Provenance is consequently **PARTIAL**: current bytes and retained continuity are verified; original authorship, approval and canonical committed source are not.

## Applied/unapplied status and backup evidence

**The affected revision's applied status is UNKNOWN in every environment not supported by a current authoritative record. No reviewed record proves this ID was applied; no reviewed evidence proves it was never applied.** A syntactically invalid current file does not prove non-application: another version, a manually executed SQL change, a stamp, a changed image or another worktree could have existed. A version ID alone also cannot authenticate the executed bytes or identify manually applied DDL.

Selected retained evidence:

- Phase 9's **historical 24 October** record reports production revision `c13a2026dream`, with pending `c14a2026auth`, `c15a2026auth`, `s01a2026series`. Its source-only/schema rehearsal installed s01 in disposable QA and marked PASS_SCHEMA_ONLY; full production backup restore was NOT TESTED. These observations predate the later draft observation and are not current production state.
- Phase 9 schema metadata retains schema SHA-256 `f0d8e5f60fae3561a811d91e45ff9e90cf413755c723eb11e5cd5e6a689811a1` and revision-dump SHA-256 `58b6c44a126e2fb4826ed95ee69947077f29277e305d13da80910116683b4854`. They bind historical artifacts; they do not establish this draft's later application or a currently qualified QA endpoint.
- `docs/existing-backup-verification-20261011.md` reports an earlier restored revision `f1a4c8d20501`, archive size 151,466,495 and archive SHA-256 `96b9610dcc93086c92d2b76123eada27f51d9c9d0795efc48641a33f244ad8e4`. This is historical verification metadata. The archive was not opened, rehashed or restored in Phase 51, and this older backup cannot establish later draft execution or current recovery readiness.
- A bounded exact-ID search across local ops/docs JSON/Markdown found **37 reference files** after excluding repetitive selected baselines and own output. Reviewed references describe source fingerprints, drift, proposals and blocked tests; none establishes an approved application of this ID. This is a local evidence search, not an exhaustive environment census.

Production schema/alembic_version, local running databases, backup contents, secrets and deployed image contents were not queried. Required missing evidence is an owner-authorized environment/source census, with installed revisions plus migration fingerprints and execution journals, and separately approved schema metadata if a possible manually applied change needs reconciliation. Do not assume the historical c13 sample is today's installed revision.

## Static dependency graph

**Full graph: INVALID; runtime Alembic loading is blocked.** The source failure prevents genuine revision-map construction. Literal recovery is explicitly labeled and not used to execute migrations.

All **50** revision files were inspected. **49 parse; 1 fails**. Including the bad file's recovered declarations yields:

- Known base: `18ee4436bfb5`.
- Apparent heads: `s01a2026series` and orphan proposal `20241027_add_pinterest_columns`.
- Missing parent/dependency ID: `<previous_rev>`.
- Duplicate revision IDs: none detected.
- Declared ancestry/depends_on cycles: none detected.
- Direct references to the bad revision: none detected.

The **49-file parseable subset only** has one base and one head `s01a2026series`, no missing declared references, duplicate IDs or detected cycles. All those files define upgrade and downgrade functions; function presence does not prove reversibility. This subset is a diagnostic view, **not an exclusion applied to Alembic or permission to ignore the protected file**. Earlier Phase 49 parsed-only results must not be mistaken for a valid full graph.

Relevant dependency sketch (complete edges and revision/source hashes are in review-evidence.json):

```mermaid
flowchart TD
    base["18ee4436bfb5 and earlier canonical chain"] --> pins["a1b2c3d4f5e6: existing Pinterest tables"]
    pins --> older["remaining canonical ancestors"]
    older --> f1["f1a4c8d20501"]
    f1 --> reader["c10a2026read"]
    f1 --> chess["c11a2026chess"]
    reader --> merge["c12a2026merge"]
    chess --> merge
    merge --> dream["c13a2026dream"]
    dream --> sessions["c14a2026auth"]
    sessions --> recovery["c15a2026auth"]
    recovery --> tv["s01a2026series"]
    missing["UNRESOLVED: previous_rev"] --> draft["20241027_add_pinterest_columns: invalid source"]
```

Ordering cannot be qualified for the orphan because its intended parent is unknown. The series branch depends on held authentication/recovery prerequisites; this file being outside its declared ancestry does not remove the import failure or those holds. No reparent, merge, stamp or downgrade around security revisions was performed or proposed as a shortcut. The old e95 compatibility amendment discussed in Phase 9 is a separate reviewed historical exception, not authority to amend this draft or restore every file from HEAD.

## Upgrade/downgrade and schema-contract risks

The draft attempts to relax pinterest_pins.template nullability/change its default, create `uq_pinterest_movie_board_template` on `(movie_id, pin_type, template)`, and add retry_count, last_error and cost_estimate_usd.

Existing `a1b2c3d4f5e6_add_pinterest_tables.py` already creates **retry_count and last_error**. A normal canonical replay would encounter duplicate-column operations if this proposal were simply attached after that schema. The intended real parent must be established from source/schema evidence, not guessed from a filename or today's head. Column type/default/constraint compatibility and possible existing schema changes still need qualification.

The draft's downgrade drops retry_count and last_error even though they predate this proposal: that can destroy unrelated existing Pinterest state. It also restores NOT NULL after allowing NULL templates, which can fail if NULLs exist; removing a server default does not prove restoration of the original default. A newly added unique constraint can fail on existing duplicates, and nullable-template uniqueness needs an explicit policy. Altering a server default does not backfill existing values. These are static risks, not a claim that production currently contains duplicates/NULLs or lacks the proposed columns. No production data check occurred.

No migration's upgrade/downgrade correctness is passed by detecting method pairs or an acyclic textual graph. PostgreSQL constraints, data preservation and reversal remain separate acceptance gates.

## Isolated PostgreSQL feasibility

**UNVERIFIED; no qualified endpoint is available in the supplied evidence.** Phase 46 recorded the current-host Docker daemon as production-hosting and did not establish exclusive non-production lifecycle control. Phase 33's global writer/exclusivity gate remains open; Phase 34 requires a dedicated second-PC daemon, whose setup remains postponed. Prior disposable QA experiments and historical schema rehearsals are not proof of a safe currently owned endpoint.

This phase did not enumerate or connect to PostgreSQL ports, start old test containers, create a new namespace on the shared daemon, generate credentials, change firewall/daemon policy or install software. No completely isolated target could be positively established from retained evidence, so PostgreSQL validation stopped before connection or creation. UNVERIFIED is deliberate: it does not claim every possible isolated target is physically unavailable.

A later target needs accountable ownership, credentials/connection/mount/network exclusion from production, enforced lifecycle control against bypass writers, bounded resources, immutable images and independently accepted isolation. Exact provisioning/bootstrap/migration scopes require separate approval. Historical backup/synthetic SQLite results cannot replace these gates.

## Remediation alternatives and recommended minimal action

**No unconditional protected-file correction is safe with current provenance/applied-state gaps.** The following are reviewable alternatives, not actions taken:

1. **Correct the existing file in place.** A two-line comment/dedent edit is insufficient: parent remains unresolved and DDL conflicts remain. A real correction requires the approved original identity/parent/contract, explicit treatment of pre-existing columns and data-safe reversal. If any environment applied an earlier version, preserve revision identity and establish its authentic original bytes before considering a narrowly reviewed historical compatibility amendment. Do not silently change already-applied migration semantics. Current evidence does not justify this option now.
2. **Create an append-only corrective migration.** Appropriate for a proven schema delta after a valid canonical graph exists, but **cannot repair a SyntaxError or missing parent that prevents graph loading**. Appending a revision, adding a merge or stamping a DB would not solve this import barrier safely. Any eventual Pinterest delta must exclude already-existing column additions and define NULL/default/uniqueness/data preservation rules against an approved baseline.
3. **Restore a known-good historical version.** Preferred when authentic canonical bytes and applied history can actually be recovered and reviewed. No such committed version of this file was found in the available Git refs. The retained copies match the same invalid draft, so restoring them would restore the defect. Restore is presently unsupported, not a repair to invent.
4. **Preserve and quarantine an owner-confirmed unapplied draft outside active revision discovery in a separately approved candidate.** This is the smallest change if the owning workstream can establish that this file is only an unapproved draft and is not required by any deployed/applied history. Preserve the exact 1,776-byte source plus its hash and attribution evidence as an inert `.PROPOSED.txt` outside `alembic/versions`; do not rewrite its bytes or erase the proposal. Then validate the complete remaining candidate graph without a custom ignore rule. Any required Pinterest schema delta would be a separately reviewed new migration. **This move/exclusion is a protected-file change and is not authorized or performed in Phase 51.** Absence of declared children alone does not justify it.

**Recommendation:** first obtain owner-applied-state/provenance reconciliation. If the draft-only/unapplied condition is proved and accountable owners approve, choose option 4 rather than guessing a parent or polishing duplicate DDL. If prior application is found or unresolved, do not quarantine/rewrite it; pursue authentic historical source and an explicit compatibility/reconciliation design. This is a conditional proposal, not a declaration that the file is unapplied.

## Exact authorization required before any remediation

A later approval must identify:

- The Pinterest/migration owner and approved source of authority; exact source path, 1,776-byte size and SHA-256 above; current Git/index state and exclusive write coordination.
- An environment census and installed/applied source identities, or bounded authorization for the owner to obtain read-only revision/source/schema metadata. No application rows, credential dump or production write is required by this proposal.
- The chosen branch of remediation. For draft quarantine: explicitly authorize preservation plus removal from active source discovery, a reviewed inert destination outside versions, hash verification and restoration procedure, and a separate candidate manifest. For historical amendment: specify authentic source, exact parent/ID and a reviewed diff; no guessed parent or semantics rewrite.
- Permission for isolated candidate graph/source checks. No custom scanner exclusion, import bypass, stamp, unreviewed reparent or whole-tree reset is acceptable. Coordinate existing development work; do not move files between worktrees or stop sessions implicitly.
- Separate approval and qualified target for any future PostgreSQL upgrade/downgrade/data-preservation rehearsal. Production changes, Docker lifecycle actions, backup/restore and deployment remain outside this proposal and require their own gates.

A concrete conditional operation record is retained in `ops/tv-series-phase51/REMEDIATION-PROPOSAL.json`. Its prospective inert preservation path is `ops/tv-series-phase52/preserved-drafts/20241027_add_pinterest_columns.PROPOSED.txt`, in a separately approved candidate, with no overwrite permitted. That directory/file was not created. The JSON is a proposal, not an execution authorization or migration.

No permission question is raised to perform a repair in this phase: the authorized deliverable is this proposal, and the protected source stays unchanged.

## Fresh static verification

Commands: `python ops/tv-series-phase51/run_checks.py`; implementation helpers are `static_review.py` and `test_static_review.py`.

- **Diagnostic characterization tests: 15 passed, 0 failed.** These assert that the known defect/placeholder/DDL risks and unknown applied state are detected; they do not assert migration readiness. Synthetic graph tests check the cycle and duplicate detectors.
- **Actual revision-source parse:** 49 pass, **1 fails**.
- **Static graph/check ledger:** four pass, **three fail** (all-source parsing, all references resolving, single full-graph head). The wrapper exits **1** and records revisionGraph=INVALID; it was not made green by ignoring the file.
- **Migration execution:** zero. PostgreSQL runtime/schema/data/rollback tests BLOCKED/unexecuted. No source-only check is relabeled as a successful Alembic upgrade or independent security approval.
- Frontend/backend/browser application suites were **NOT RERUN** because no product code was changed. Phase 50's 535 passing/1 failing/9 skipped is historical context, not a new Phase 51 execution.

The syntax variations were evaluated only as Python strings/AST, never executed and never written over the protected file. No Alembic graph import workaround or production configuration was used. Test logs and red validation results remain explicit.

## Protection, blocker register and next phase

`protection.json` compares **8701 pre-existing paths: **0 changed, 0 missing**. The target fingerprint still matches its retained Phase 24 hash. All application, protected migration, authentication/recovery, Pinterest, shared Celery and production Docker/environment artifacts are unchanged by this task. Existing dirty/untracked work was neither reset nor staged, committed, renamed or deleted. No Git history was modified, no remote fetched, no secret loaded into an application/service and no database/Docker/production operation occurred. New files only: this report and Phase 51 read-only analysis/tests/evidence/manifests/register.

`ops/tv-series-phase51/release-blockers.json` carries forward the Phase 50 ledger by hash and annotates **P1-05 OPEN** with this evidence. **P1 resolved this phase: 0; P1 remaining: 9.** Phase 50's P1-01 local resolution is preserved; no additional gate was closed. Native Narrator remains BLOCKED, independent security pending, database readiness FAIL and deployment NO-GO.

**Recommended Phase 52: owner-authorized applied-state and canonical-source reconciliation**, followed by a separately approved, exact protected-migration candidate change only if the evidence selects a safe option. First settle whether the draft was ever shipped/applied and identify its owner; do not begin by editing two syntax lines. Any candidate graph repair must be followed by complete source/graph validation, qualified isolated PostgreSQL upgrade/rollback/movie-and-Pinterest preservation tests, and all remaining recovery/security/release gates. No deployment authorization is issued.
