# Phase 60 — Final local development: malformed response resilience

29 October 2026. **COMPLETE for the approved local development task. LOCAL DEVELOPMENT COMPLETE within the documented approved scope; zero identified approved local tasks remain.** This is not overall TV-series release readiness. Nine P1 blockers remain, native Narrator is BLOCKED, Phase 58/VM/infrastructure is POSTPONED, current production revision/applied state remains UNKNOWN, and deployment is NO-GO.

## Initial investigation and scope

Reviewed Phase 59's request-boundary detail validation, existing Catalogue/Calendar/resource hooks, partial/empty/error behavior, accessibility feedback, backend public contracts and retained release ledger. Public discovery pageData validated the envelope/cursor only; SeriesGrid assumed every row had a usable id/name/language/date. Calendar assumed every event had safe identifiers, country/kind/state text and a valid timestamp for Intl.DateTimeFormat; provider/language option maps also assumed non-null records. A single malformed row could crash rendering, produce a bad link/date, or prevent unrelated valid rows from being used. Missing optional provider information must not fabricate a provider or discard a known date.

Before application changes, **54 of 57 new tests failed, 3 passed**; malformed-before.json/log retain this reproduction evidence. Final tests add seven edge cases and two focus tests, for 66 new frontend tests. No protected/back-end/movie source was changed to manufacture a passing result.

## Implementation and defects corrected

**D60-01 — discovery list-row resilience.** At the existing TV request boundary, require a record with a positive safe integer id and nonblank string name. Omit unsafe identities/titles rather than invent an Untitled label/link. Keep unrelated valid rows, original order and unchanged cursor bytes. Invalid optional air dates/precision become explicit UNKNOWN/null, preserving the title and displaying First air date unconfirmed. Malformed original-language format becomes null; malformed optional territory fields are removed with partial-data feedback. An explicit other-country availability_country is not presented under the selected country. No provider is invented when a summary contains none. Existing anime/web/discovery routes use the same scoped behavior.

**D60-02 — calendar event/choice resilience.** Omit events without safe event/series IDs, real civil dates/day precision, confirmed recognized event kinds, or country-format/scope evidence. Do not place an impossible date on the agenda or infer it from another field. Malformed scheduled_at values (including numeric/object/offset-free/invalid civil timestamps) become unknown time while the valid dated event remains. Valid explicitly zoned instants remain unchanged. Missing provider_id remains absent; malformed optional provider IDs become null, never guessed. Provider/language option lists omit unsafe/null entries while keeping usable choices. Country-specific streaming rows cannot leak from another requested country; ALL and original/global ZZ event semantics are tested. These are defensive presentation guards, not authoritative source qualification or replacements for backend filtering.

**D60-03 — new partial-data Reload focus loss in WebKit.** The first real-build run confirmed focus returning to BODY when the new Reload control disappeared. The correction focuses the stable results heading/frame and adds a one-animation-frame fallback only if focus is lost to BODY and the original target remains connected. It does not override a user who moved to another control. Two unit cases cover both branches; actual WebKit/Chromium retests pass. This was discovered and corrected in the new recovery path before phase completion, not claimed as a pre-existing production defect.

The TV-only public list normalizer runs after the preserved Phase 59 detail checks. Invalid top-level responses/envelopes/cursor types use the existing generic ErrorPanel/Retry path. Individual malformed rows do not become complete-page failures. New response_issues counts support a visible partial-data notice and existing atomic polite results live region. Reload remains keyboard-operable; no raw API text, stack trace or hidden row contents are echoed. An all-invalid page says No usable records, distinct from a genuinely empty result. Cursor state is preserved, even when safe rows underfill a page; no automatic extra fetch, cursor rewriting or client re-pagination occurs. Logical filtering remains server-side before pagination.

### Exact application/test files

Modified existing source:

- frontend/src/features/tv/api.js — public discovery/calendar/event/option row validation and conservative optional-field normalization; movie/private request paths and Phase 59 detail behavior remain scoped.
- frontend/src/features/tv/components.jsx — PartialResponseNotice, truthful all-invalid SeriesGrid state and guarded Reload focus.
- frontend/src/features/tv/Catalogue.jsx — partial notice/empty distinction using validated rows.
- frontend/src/features/tv/Calendar.jsx — partial event/option notices and all-invalid distinction, preserving navigation.
- frontend/src/features/tv/accessibility.jsx — announce partial counts through the existing results live region.

Added frontend/src/features/tv/Phase60.test.jsx. Added this report and ops/tv-series-phase60/ runners/configs/fixtures, source/build manifest, tests/logs/XML/JSON, screenshots/ARIA snapshots/traces, first-pass failures, preservation and updated blocker ledger. Historical Phase 48/58/59 reports and previous packages were not edited.

## Malformed-response coverage

66 focused frontend cases cover missing/null/zero/negative/string/unsafe IDs; missing/null/blank/object titles; null/array/object rows; invalid/leap-overflow dates; malformed language/country fields; absent provider data; mixed valid/invalid records; empty pages; wrong envelope/cursor types; invalid event kinds/states/precision/territory; invalid times; exact zoned timestamps; global/ALL country semantics; malformed provider/language choices; all-invalid vs genuinely empty states; partial Reload/focus; generic envelope Retry without internal disclosure; month navigation; and stale malformed search responses arriving after a newer valid result. No missing metadata is synthesized.

Sixteen new Chromium/WebKit checks (8 per engine) use the real isolated build: mixed discovery/cursor/announcement/Reload; all-invalid discovery; invalid discovery envelope/keyboard Retry; mixed calendar/invalid date-time/month navigation; all-invalid calendar; malformed provider/language options; invalid calendar envelope/keyboard Retry; stale malformed response after newer search. Existing 92 Phase 59 checks remain, including detail recovery and 50 responsive checks across 320/375/430/768/1024px. New partial notice layouts are additionally checked at 320/375px. Traces/screenshots/ARIA snapshots are DOM/browser evidence, never spoken Narrator output.

## Fresh final test results

- **Frontend: 284 passed, 0 failed** = 218 retained + 66 new. frontend-final.json/log. No previous tests removed or weakened.
- **Backend contracts: 228 passed, 0 failed, 0 skipped**; backend.xml/log. Includes current synthetic discovery/search/country/provider/language/calendar/expiry evidence cases.
- **Backend audit: 68 passed, 1 failed, 9 skipped**; backend-audit.xml/log. Combined **296 passed, 1 failed, 9 skipped**.
- **Browser: 108 passed, 0 failed**, 54 per Chromium/WebKit. playwright-accessibility/results.json, per-case screenshots/semantic snapshots and per-engine traces.
- **New malformed-response subset: 82 passed, 0 failed** = 66 frontend + 16 browser; overlaps main totals.
- **Accessibility subset: 42 passed, 0 failed** = retained 32 semantic/keyboard checks plus 10 selected new partial-data/Retry/announcement checks. IDs and observations recorded in accessibility-test-subset.json; overlaps browser total. Other UI cases also inspect semantics but are not counted again.
- **Security subset: 7 passed, 0 failed**, from fresh backend-audit.xml; security-test-subset.json. Session/user/CSRF/pagination/quarantine/revocation/recovery-denial checks remain intact. Overlaps backend total, not independent security approval or a dependency vulnerability audit.
- **Movie regressions PASS** within selected Public/Search/MovieCollections and backend movie-expiry suites. Fresh movie-calendar cases include date-grouped theatrical/confirmed OTT cards, language/month navigation and neutral retryable errors. No movie calendar/service component was edited. Movie Expired remains disabled/deferred.
- **Isolated build PASS**; only existing ReactRouter directive and Starlette/httpx deprecation warnings. No dependency installation/update, Docker stack or live API.

Unique selected final ledger: **688 passed, 1 failed, 9 skipped** = 284 frontend + 296 backend + 108 browser passes. Subsets and earlier attempts are not added again. test-summary.json provides the machine-readable accounting.

### Known protected failure — OPEN, unchanged

The one backend failure is test_lineage_planner_never_treats_old_parent_as_tv_only loading protected alembic/versions/20241027_add_pinterest_columns.py:1, SyntaxError on the SQL-style comment. It remains outside authorization. No xfail/skip/bypass, repair, parent change, stamp or migration execution was introduced. All nine skipped cases require disposable PostgreSQL (row locks, leases/coordination, concurrency/checkpoints and transactional DDL), not SQLite substitution. Production revision/applied source and graph readiness remain unresolved. These are release blockers, not new frontend regressions.

### Initial browser findings and retest provenance

First browser run: **105 passed, 3 failed**, retained completely under playwright-first-pass/ with screenshots/ARIA/traces/results. Two failures were a new harness mistake: waiting for native option elements to be visible while a select was closed. Corrected to wait for option attachment/presence; existing retained keyboard/select interactions remain. The third was actual WebKit partial Reload focus loss (D60-03). After its guarded fix and two focused tests, rebuilt/rebound source/build hashes and reran all 108 checks; final 108/0. No failure evidence was discarded or mixed into the final passing count. Final frontend 284/0 is after the focus correction; interim 275/0 and earlier 282/0 counts are not added to totals.

## Isolation and artifact preservation

Copied/adapted the existing approved local runners into a new phase package. Backend uses empty cwd, synthetic environment, plugin autoload disabled, in-memory SQLite fixtures and socket denial except the standard-library-owned Windows self-pipe. No production credential/environment is loaded. Browser uses a private loopback fixture server, restricted CSP, blocked off-origin HTTP/WebSockets, blocked service workers and hash-bound sources/build/fixtures. Final isolation probes pass twice (both engines), external requests blocked2 and WebSockets blocked2. All requests are mocked/synthetic; no live PostgreSQL/backend or provider lookup. Owned browsers/server close at completion. Supported tool escalation permits loopback testing only; no guard was weakened.

Baseline comparison covers **843 existing files**: exactly the five listed TV source files changed, none missing or unexpected. Protected migration/Pinterest/shared Celery/authentication/recovery/production Docker/movie sources and retained Phase 48/58/59 evidence remain unchanged. protection.json and final-verification.json record this task's observed preservation; no global exclusive-control claim over other sessions is made. Source/build/fixture fingerprints retained in playwright-candidate-manifest.json and final artifact manifest. Original development work is not reset or overwritten.

No production connection/SQL/write, Docker command/resource/service action, VM installation/creation, Windows virtualization change, backup/restore, migration or deployment occurred. Synthetic SQLite test SQL is not reported as zero SQL overall. Phase 58 remains POSTPONED. Native Windows Narrator acceptance remains BLOCKED and outstanding; no unsupported ComputerUse workflow was retried.

## Local completion and P1 reconciliation

**Identified approved local development backlog: 0.** The final Phase 59 task is implemented and verified. P2-01 is resolved for the approved detail/discovery/calendar rendering-resilience scope; this is not a promise that every conceivable JSON extension is valid or source data is accurate. P2-02's local cursor/cache notes were completed in Phase 59; actual proxy/cache/concurrent behavior requires qualified runtime. Private TV UI remains off and requires separate authorization/qualification. Movie Expired remains postponed/disabled pending an authoritative source. Do not create speculative features to extend development.

Updated ops/tv-series-phase60/release-blockers.json supersedes the Phase 59 ledger by hash. **P1 resolved this phase: 0; remaining: 9**:

- P1-02 BLOCKED — genuine human/native screen-reader acceptance.
- P1-03 BLOCKED — independent security/dependency review and approval of the exact candidate.
- P1-04 POSTPONED — isolated full-stack QA environment (owner's infrastructure deferral).
- P1-05 BLOCKED / known failure OPEN — protected graph/source/applied-state reconciliation and separately authorized remediation.
- P1-06 BLOCKED — real PostgreSQL migration/concurrency/rollback qualification; dependencies include isolation and graph.
- P1-07 POSTPONED — current backup/restore/recovery qualification with Phase 58.
- P1-08 BLOCKED — owning-workstream provenance/integration approvals; Pinterest/Celery/authentication holds remain.
- P1-09 BLOCKED — source-owner rights, real mappings/freshness and data qualification.
- P1-10 BLOCKED — operational images/bootstrap/load/caching/monitoring/resource qualification on a permitted target.

P1-01 remains previously RESOLVED with canonical availability regressions freshly passing. No blocked/postponed item is labeled resolved by this local test success. No production release authorization is issued.

## Recommended next action

Stop adding local features. The highest-priority next activity possible **without production access** is a genuinely independent security/dependency review of this fingerprinted local candidate (P1-03), with accountable reviewer provenance and explicit decisions. Local unit/security tests are evidence for that reviewer, not their approval. Keep native acceptance, protected migration investigation/remediation authorization and postponed QA/backup infrastructure as separate gates. Do not resume Phase 58, access production or repair the migration automatically.

Final: PHASE60 COMPLETE (local scope); DISCOVERY/CALENDAR RESILIENCE PASS; LOCAL DEVELOPMENT COMPLETE, backlog0; new malformed82/0; frontend284/0; backend296/1/9skipped; accessibility42/0; security7/0; browser108/0; P1remaining9; known migration failure OPEN; Phase58POSTPONED; protected artifacts/production database/services UNCHANGED; deployment NO-GO.
