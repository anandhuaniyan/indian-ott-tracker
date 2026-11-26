# Phase 52 — Applied-state and canonical-source reconciliation

28 October 2026, Asia/Singapore. **PARTIAL.** The authorized read-only investigation is documented, but the draft's authoritative source, applied state and correct parent cannot be fully established from available evidence. Canonical source PARTIAL; applied state UNKNOWN; parent UNRESOLVED; duplicate-column risk CONFIRMED; remediation plan PARTIAL/conditional. Protected artifacts UNCHANGED. P1 blockers resolved: **0**; remaining: **9**. Production UNCHANGED; deployment NO-GO.

## Scope and evidence inventory

Repository: `C:\Users\anadh\Development\indian-ott-tracker`.

Reviewed the Phase 49–51 reports and Phase 51 records, earlier Phase 24–26 provenance/ownership observations, the actual migration sources, current local Git refs/history, selected release/migration/backup metadata and retained schema-only/version-only snapshots. No protected file was edited, moved, deleted, renamed or stamped. No migration module or Alembic env.py was imported. No database connection, credential creation, Docker command, service action or production query occurred. The prior historical read-only production observations do not authorize reopening their connections now.

New evidence under `ops/tv-series-phase52/`:

- `branch-source-review.json`: 14 available local/cached-remote refs, their commit IDs and bounded migration-source searches, including `pinterest/mock-dev-phase-1a`. No remote fetch occurred. These are refs, not 14 independent environments.
- `canonical-comparison.json`: exact worktree/HEAD blob fingerprints for the existing Pinterest table migration and the draft's absence from HEAD.
- `migration-record-search.json`: selected **43 migration/provenance/schema/backup/release metadata JSON files**, **472 revision-literal observations**, and no target revision observation in that bounded set. Planned/local-head labels were not treated as deployment receipts. Full file/field references are retained; no application-row dump was scanned.
- `schema-snapshot-review.json`: fingerprints and extracted Pinterest table/constraint/index DDL plus alembic_version rows from the already-retained Phase 9 schema-only/version-only files. No live database or full backup archive was opened.
- `fresh-graph-review.json`: fresh text/AST graph analysis, Git path/content history, current fingerprint and retained fingerprint matches. The reader is the existing Phase 51 stdlib-only helper, invoked without its output-writing main entrypoint.
- `draft-classification.json`, `schema-delta-review.json`, `remediation-decision-matrix.json`: explicit findings and conditional decisions.
- Diagnostic logs/results, baseline/protection, artifact manifest and a successor release-blocker ledger. Previous reports, snapshots and registers remain unchanged.

The search is not an authoritative census of all deployments, other worktree contents, manually executed SQL, unknown backups, external repos or other owners' environments. No claim of global non-application is made.

## Affected migration and preserved identity

**Filename/path:** `alembic/versions/20241027_add_pinterest_columns.py`.

**Recovered revision:** `20241027_add_pinterest_columns`. **Declared down_revision:** `<previous_rev>`. depends_on=None; branch_labels=None. No inspected revision declares this ID as parent or dependency.

**Errors:** actual Python SyntaxError at **line 1, offset 12** (SQL-style `--` header). Commenting that line only in memory exposes **unexpected indent at line 14**, the indented top-level down_revision. In-memory removal of both syntax defects still leaves an unresolved parent and conflicting DDL. No corrected source was written or executed.

**Git status:** untracked (`??`), not a tracked local edit. No index/HEAD entry or available local path/content history for this revision was found. It is a **protected cross-workstream Pinterest migration proposal** under the retained Phase 24–26 holds; protected here describes the change-control boundary, not a claim about the Windows read-only attribute.

**Original preserved fingerprint:** 1,776 bytes; SHA-256 `4076ad4b2a873ee32e55b42115da7bb6ba770886ce94fcf8b3095d21bee14079`. It still matches the Phase 24–26 observations and the 15 pre-Phase-52 retained fingerprint records reviewed by the helper. The first Phase 24 record says it appeared after that phase's opening baseline, with unverified writer attribution. Filesystem/header dates are not proof of authorship, abandonment or application.

## Canonical-source findings and classification

All 14 available ref tips lack the draft at its exact path and lack the target/proposed cost/default/constraint terms in their Alembic sources. Fresh available path/content Git history also supplies no original committed draft. The dedicated Pinterest mock branch name supplies no authority on its own. No authenticated known-good historical version of this draft was recovered. Another unavailable artifact could exist; absence from local refs does not prove none exists anywhere.

The related existing migration **a1b2c3d4f5e6_add_pinterest_tables.py**, parent **f7c8d9e0f1a2**, exactly matches its committed HEAD blob:

`d923f1635616c597d5cae9527d5072de26171e3968ba67ce12300562f9cc52da`.

Its latest available path commit is `aa13a7c57ac6a12cb4c4b8bb0d9ea2c782cbc6c1` (30 September 2026). That verifies this local baseline's relationship to Git; it does not authenticate every later deployed migration file or declare current HEAD the production release source. It already creates retry_count/last_error and the existing platform-based uniqueness rule.

Classification:

- **Incomplete local migration: CONFIRMED.** Invalid Python, placeholder parent and untracked status are directly observed.
- **Abandoned migration: UNKNOWN.** No accountable abandonment/supersession decision was supplied. Do not delete it based on inactivity or no children.
- **Duplicate migration: PARTIAL.** Two column additions duplicate established schema operations; the default/nullability/cost/uniqueness changes are different proposals, so the whole file is not proved redundant.
- **Replacement for a missing revision: UNSUPPORTED.** The parseable 49-file graph resolves its named parents, and no inspected revision refers to this ID. A placeholder is not evidence of a lost parent revision.
- **Previously applied migration: UNKNOWN.** No authoritative applied receipt/source mapping was found. Untracked and currently invalid does not prove never applied under another version, image, stamp or manual SQL procedure.

Canonical source remains **PARTIAL**: there is verified source for related baseline operations and matching historical schema, but no approved canonical draft/replacement/parent or complete deployed-source lineage.

## Applied-state findings

No existing connection was explicitly authorized for this investigation. The instruction prohibits new production connections/direct production queries; none was attempted. No credentials or protected DB files were sought. Available read-only artifact evidence was used instead.

The retained `ops/tv-series-phase9-20261024/production-schema-only.sql` and `production-version-only.sql` are historical artifacts, not a current connection. Their current hashes match the Phase 9 schema-restore receipt:

- Schema SHA-256: `f0d8e5f60fae3561a811d91e45ff9e90cf413755c723eb11e5cd5e6a689811a1`.
- Version-only SHA-256: `58b6c44a126e2fb4826ed95ee69947077f29277e305d13da80910116683b4854`.
- Extracted version row: **c13a2026dream**.

That confirms the contents/integrity of those retained files relative to their receipt. It does not independently authenticate their collection or refresh their date. Phase 9's separately recorded QA rehearsal installed s01a2026series; it did not establish the later draft ID. The historical full-backup metadata reviewed in Phase 51 records older f1a4c8d20501, not this proposal. No archive was rehashed/restored and no current backup gate was cleared here.

The bounded 43-file metadata review found zero matching target revision literals among selected migration-version fields. A local head, pending order or intended migration in a journal is not an applied record. Absence of this ID from historical records cannot exclude later/manual application or another environment. The exact target is therefore **UNKNOWN**, not verified unapplied. Current production, current QA/test hosts, other worktrees and any manually changed schemas still lack an authoritative owner-approved source/version/effect census.

Matching schema effects alone would not prove which source/revision performed them. Conversely, an alembic_version value without artifact fingerprints and execution history would not prove which bytes were executed. Both source and applied-state evidence are required before altering historical identity.

## Parent and revision graph reconciliation

The fresh static scan finds **50 source files: 49 parse, one fails**. Including textually recovered declarations from the bad file yields a missing `<previous_rev>` and two apparent heads: `s01a2026series` and the orphan draft. No duplicate revision IDs, declared cycles or children of the draft were detected. The 49 parseable files alone have base `18ee4436bfb5`, one head `s01a2026series`, and no missing named references. This is an analytical subset, not a custom exclusion applied to make Alembic pass.

The valid TV tail still passes through c12a2026merge → c13a2026dream → c14a2026auth → c15a2026auth → s01a2026series. Existing Pinterest table operations are earlier in that chain. The draft's intended attachment cannot be inferred from that chain, a date, the latest head, or the historical c13 snapshot. No down_revision change, merge, stamp or reparent occurred.

**Correct parent: UNRESOLVED. Full graph: INVALID.** There is no genuine Alembic load/upgrade success to report. Naming a plausible parent would conceal a provenance gap and could force unrelated held migrations or duplicate DDL.

## Duplicate columns, constraints and schema evidence

The historical Pinterest table DDL provides additional evidence beyond source inspection:

1. **retry_count:** already exists as integer DEFAULT 0 NOT NULL, matching the established creation migration. Draft ADD is a confirmed duplicate-column risk on that reviewed baseline. Its downgrade would drop pre-existing state.
2. **last_error:** already exists as nullable text. Draft ADD is likewise a confirmed duplicate-column risk; downgrade would destroy existing error history.
3. **cost_estimate_usd:** absent from the reviewed historical table and current ORM. Draft proposes numeric(10,4), nullable/default 0. This is a new, unapproved schema/model contract; absence in an old snapshot does not establish today's live schema.
4. **template:** historical table and current ORM are varchar/String(32) NOT NULL, without the proposed branded_template server default. Draft relaxes nullability and changes a future-insert default. It does not backfill NULLs. Downgrade back to NOT NULL can fail if NULLs were admitted; current live NULL counts/defaults were not queried.
5. **Uniqueness:** historical/current canonical key is `uq_pinterest_pin_idempotency(movie_id,pin_type,platform)`. Proposed `uq_pinterest_movie_board_template(movie_id,pin_type,template)` is **a different key, not an established exact duplicate constraint**. Its name mentions board but omits board_id. Whether both constraints are intended, how NULL templates behave, and whether existing rows conflict require owner policy and isolated data checks. No duplicate data was presumed or deleted.
6. **Indexes:** draft has no explicit create_index operation. No exact duplicate index is established from the reviewed snapshot. New uniqueness enforcement and its cost/compatibility still need validation; do not drop existing indexes speculatively.
7. **Related source parity limitation:** the snapshot contains api_environment DEFAULT production NOT NULL. The local file named `4301165dabd9_add_api_environment_to_pinterest_pins.py` has pass bodies for upgrade/downgrade; the name/ID alone cannot explain the observed column. The draft does not add that column either. This is another reason to obtain actual deployed source/journals, **not evidence that this draft replaces a missing revision or permission to repair 430 here**.

Data-preservation requirements for any later candidate include retaining existing Pinterest retry/error/offer identity history and movie/board relationships; explicit duplicate/NULL/default handling; no unrelated table changes; preserving source/revision identity where applied; and a tested application/schema rollback policy. Dropping pre-existing retry/error columns is not an acceptable rollback of a new delta. No schema or row operation was executed.

## Remediation decision matrix

The machine-readable matrix is `ops/tv-series-phase52/remediation-decision-matrix.json`. Each option uses the same criteria below. **No option is currently approved for execution.**

### A. Repair protected draft

- **Preconditions:** Authentic source/owner, resolved actual parent and applied history, approved exact diff and schema contract
- **Applied-state implications:** If previously applied, preserve ID/history and reconcile exact executed bytes; UNKNOWN prevents an unconditional amendment
- **Risks:** Syntax-only fix leaves invalid parent and duplicate DDL; changing historical semantics can diverge environments
- **Rollback requirements:** Preserve exact original bytes/source manifest; source rollback is not database rollback; no reverse DDL without separate data-safe scope
- **Required approval:** Explicit protected Pinterest/migration-owner source-change approval after provenance evidence; separate DB/release approvals
- **Validation requirements:** Complete source/graph, isolated PostgreSQL fresh/populated upgrade and guarded rollback, sentinel preservation, ORM/default/uniqueness agreement
- **Current disposition:** BLOCKED_ON_SOURCE_PARENT_AND_APPLIED_STATE

### B. Replace with canonical migration/source

- **Preconditions:** Recover an authenticated approved source artifact, matching revision identity/parent and execution receipts, or define a genuinely new approved delta after existing history is reconciled
- **Applied-state implications:** Do not replace a referenced/applied ID with a new ID or remove history; no canonical replacement for this ID was found
- **Risks:** Invented known-good history, lost revisions, reapplying old operations, wiping unrelated dirty/untracked work
- **Rollback requirements:** Keep original/proven canonical fingerprints and candidate-only restoration plan; preserve already-applied history and schema
- **Required approval:** Explicit owner-approved exact replacement and provenance acceptance, never wholesale HEAD reset
- **Validation requirements:** Artifact/hash/ID continuity, all environment mappings and graph checks, separate isolated DB compatibility and rollback tests
- **Current disposition:** NO_AUTHENTIC_REPLACEMENT_ESTABLISHED

### C. Remove confirmed abandoned draft from active discovery, preserving inert evidence

- **Preconditions:** Accountable abandonment/supersession decision and authoritative applied-state census showing the draft is not required by relevant histories; approved exclusive candidate source control
- **Applied-state implications:** Untracked/no children does not prove unapplied. If applied or uncertain, do not quarantine the required history
- **Risks:** Hiding a needed applied revision or destroying another workstream proposal; deletion without evidence is unacceptable
- **Rollback requirements:** Preserve byte-identical 1776-byte draft by SHA256 outside active discovery before any approved candidate move; restore source only under owner control, no implied database rollback
- **Required approval:** Separate explicit preservation/move/exclusion approval for exact source/destination/candidate; not authorized in Phase 52
- **Validation requirements:** Preservation hash, reviewed candidate manifest, genuine default Alembic graph without custom ignore rules, environment-history reconciliation; DB delta separate if needed
- **Current disposition:** CONDITIONALLY_PREFERRED_ONLY_IF_DRAFT_ONLY_UNAPPLIED_STATUS_IS_PROVED

### D. Append-only corrective migration

- **Preconditions:** Resolve the invalid source/parent barrier first through an approved A/B/C path; approved authoritative baseline, model and Pinterest schema delta
- **Applied-state implications:** Cannot repair Python import failure or missing parent merely by adding a later revision; existing versions cannot be stamped around the error
- **Risks:** Duplicate retry/error columns, conflicting uniqueness/null policy, invalid parent selection, schema drift and destructive downgrade
- **Rollback requirements:** Retain pre-existing columns/history, guard newly populated fields, define application rollback separately from schema reversal; no destructive NOT NULL restoration without data qualification
- **Required approval:** Separate owner-approved new migration and target-specific isolated DB validation; production execution is another gate
- **Validation requirements:** Full graph plus fresh/populated PostgreSQL replay, duplicate/NULL/default/idempotence cases, movie/Pinterest sentinels and rollback/reapply
- **Current disposition:** NOT_TECHNICALLY_SUFFICIENT_AS_FIRST_ACTION

### Safest evidence-supported approach

**Stop before remediation and obtain the missing owner/source/applied-state receipts.** If an authoritative relevant-environment census plus owner decision establishes an abandoned/unapplied draft, option C—byte-preserving quarantine outside active discovery in an explicitly approved candidate—is the minimal source change. It must not be selected merely because the file is untracked. The inert destination proposed in Phase 51 remains uncreated and unapproved; no file was moved.

If application or required history is found, recover authentic historical source and preserve its identity before selecting A/B and designing any later D. If uncertainty remains, keep the file protected and stop. A new corrective migration **cannot** repair an earlier Python import error or missing parent. No guessed parent, empty replacement revision, stamp, custom ignore rule, source deletion or wholesale Git reset is a safe shortcut.

The decision matrix is complete as an investigation deliverable, but the actionable remediation plan is **PARTIAL** because no branch's preconditions have been met. No executable repair patch, corrected protected migration or production command was produced.

## Unresolved questions and required authorization

Required missing evidence, rather than another repetition of the same local scan:

- Who owns/approved this draft, and is it explicitly abandoned, superseded or still intended? What is the canonical signed/reviewed source artifact and correct parent?
- Which relevant production/QA/test/worktree environments must be reconciled, and what exact migration files/images were used? Did any run this ID, a different version, manual SQL, or a stamp?
- What owner-approved version/source execution records and schema manifests establish those facts? The currently reviewed historical snapshots are not a current environment census.
- Which source or operation created api_environment in the recorded schema, given the current no-op file? Resolve source parity before claiming a reproducible canonical migration history.
- What are the approved template/null/default/deduplication/cost-field requirements? Are retained columns/data and rollback protections explicitly accepted?

Next authorization should first cover **owner-provided authoritative evidence or separately bounded read-only evidence collection**. This phase has no approved production connection and did not open one. Any later protected edit/replacement/quarantine requires separate explicit approval naming the source hash/path, owner, exact candidate diff or move/destination, preservation/restore procedure and write coordination. PostgreSQL provisioning/connection/rehearsal, protected backup/restore, production changes and deployment remain distinct gates; approval to investigate is not approval to implement.

## Fresh diagnostics and limitations

`python ops/tv-series-phase52/run_diagnostics.py` executed:

- **15 existing source/provenance diagnostic tests rerun freshly**, all passed; not reused historical counts.
- **12 new reconciliation diagnostics**, all passed, checking ref coverage, canonical blob comparison, target fingerprint, schema/version receipt hashes, duplicate columns, distinct constraint keys, schema/source parity, metadata limits and unresolved parent/applied classifications.
- **Combined diagnostics: 27 passed, 0 failed.** These validate evidence extraction and correct detection of an invalid/unknown state; they do not validate a repaired graph.
- Fresh actual source parse: **49 passed, 1 failed**. Full graph remains INVALID. No protected source was imported or corrected to get green diagnostics.
- Database connections: **0**; migrations executed: **0**. No PostgreSQL integration/upgrade/downgrade/restore proof. No installation, Docker, browser session or Computer Use operation.
- Application/frontend/backend/browser regression suites were **NOT RERUN**, because product code did not change. Phase 50's 535 passed/1 failed/9 skipped remains historical context and is not a Phase 52 result. Native Narrator acceptance remains BLOCKED.

The scripts use stdlib text/AST/Git/JSON reads; subprocess test children receive a limited environment and do not load app settings or .env. Historical schema metadata was extracted only for the Pinterest table/constraints/indexes and the version-only record; no application rows or secrets were inspected. The metadata scan is bounded by file category/prefix/size and cannot prove global non-application.

## Protection, blocker status and disposition

Protection baseline: **8701 existing paths checked, **0 changed, 0 missing** (`protection.json`). The affected protected file retains its original 1,776-byte SHA-256. Application, Pinterest, migrations, authentication/recovery, shared Celery, production Docker/environment and historical artifacts remain unchanged by this task. Existing dirty/untracked work and Git history/index were preserved. Only this report and new `ops/tv-series-phase52/` analysis/evidence/test/manifest/register files were added.

`release-blockers.json` is a new hash-linked successor to Phase 51; it annotates P1-05 OPEN and leaves all other dispositions intact. **P1 resolved this phase: 0. P1 remaining: 9.** Duplicate-column risk is confirmed, not cleared; source/applied/parent gaps prevent claiming the migration blocker resolved. No new source repair or release gate approval is invented.

**Phase 52 PARTIAL.** Further local repetition will not establish missing owner/deployment evidence. Recommend a subsequent owner-evidence qualification phase only when those receipts are supplied or separately authorized; do not implement a correction first. Production UNCHANGED; deployment NO-GO. This report grants no implementation or deployment approval.
