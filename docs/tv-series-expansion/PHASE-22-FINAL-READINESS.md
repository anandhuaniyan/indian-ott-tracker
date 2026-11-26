# Phase 22 — Final local readiness

27 October 2026, Asia/Singapore. Local development and synthetic testing only. **Production NO-GO; independent infrastructure DEFERRED.**

## Implementation outcome

Three defects reproduced and fixed:

1. Catalogue/Discover Previous-page history was incorrect after Back or a details round trip.
2. Calendar Previous-page history had the same failure in its separate implementation.
3. Rapid calendar edits or week clicks overwrote a pending selection during deferred router navigation, confirmed in WebKit and deterministic component tests.

Only two existing runtime files changed: `frontend/src/features/tv/Catalogue.jsx` and `frontend/src/features/tv/Calendar.jsx`. Both reuse the unchanged Phase 21 history-entry pager. Calendar additionally merges rapid query updates and reconciles intermediate commits/Back/Forward. Existing date/range checks, first-page resets, spoiler behavior and server cursor validation remain intact. No UI redesign, new filter or backend change was introduced.

Detailed scenarios, reproductions, root causes and limitations: `PHASE-22-CATALOGUE-CALENDAR-TESTS.md`.

## Files and artifacts

New tests/fixtures:

- `frontend/src/features/tv/Phase22.test.jsx`
- `frontend/src/features/tv/test/catalogueFixtures.js`
- `tests/test_series_phase22.py`

New local tooling under `ops/tv-series-phase22/`: `verify.py`, `prepare_browser.py`, `browser.cjs`, `browser-cases.cjs`, `qa.vite.config.mjs`, `qa.html`, `qa-entry.jsx`, and `finalize.py`. The build config/driver and browser shell reuse copies of the qualified Phase 21 tools; originals remain unchanged. Only this phase's outputs are writable targets. Logs, JSON/JUnit, synthetic screenshots and isolated review builds are retained with final path/hash inventory.

New reports: this document and `PHASE-22-CATALOGUE-CALENDAR-TESTS.md`. No historical report/evidence was overwritten. No Git staging, commit, reset, stash or cleanup of unrelated work occurred.

## Tests and limitations

Final frontend: **130 passed, 0 failed, 0 skipped**. Actual in-memory HTTP contracts: **19 passed, 0 failed, 0 skipped**. Combined final automated selection: **149 passed**, excluding historical totals, baseline failures and targeted pre-fix selections. Both TV ON/OFF production-mode builds pass in isolated directories; the separate browser-driver build also passes. These are local review builds, not deployed images or approved release candidates.

Browser: **40 passed, 0 failed** final scenarios, Chromium/WebKit at 320/1440 pixels (`browser-results.json`). Unsupported calendar platform/language and discovery availability-status controls are **not implemented/not tested**, not invented passing filters. The public calendar's DAY/TIME distinction and actual API territory/timezone contracts remain covered. Date-only events still display time unconfirmed.

Accessibility remains **PARTIAL** overall: automated names/headings/overflow and browser-error checks do not establish assistive-technology conformance. Native browser scroll behavior is observed, not promised to restore an exact pixel offset. Provider correctness, live content, real authentication/recovery and PostgreSQL load are outside this synthetic scope.

## Preservation and production safety

Before changes: **6,157 paths** recorded; **183 Phase 20 manifest entries, 262 Phase 21 entries and 152 frozen build files** verified against recorded hashes. Closing comparison: **6,155 original paths unchanged**, exactly two authorized runtime edits, five new scoped test/fixture/report paths and **zero unexpected differences** (`protected-verification.json`). Authentication/recovery, held migrations, movie/game/Chess, Dream Cast, readers, donations, administration, shared SEO, Journey and Instagram implementations remain unchanged. Existing feature flags remain OFF by default.

No Docker or cloud resource was created. Browser contexts/server closed after testing; in-memory fixtures disposed their engines. Workspace-local temporary QA files were removed (`cleanup.json`); review evidence is intentionally retained. No production deployment, restart, write, migration, protected-backup or credential access, Cloudflare change, TV activation, spending or hold removal occurred. “Production unchanged” describes this task's actions, not a fresh production drift/health audit.

## Remaining blockers and next task

Independent authority/history durability, protected backup, secure rollback, held migration chain and real authentication/account/WebSocket qualification remain under their existing holds. Commercial metadata/artwork/provider permissions, reviewed real data, native accessibility review, production compatibility and release approvals remain unresolved. These local results do not clear production gates.

**Next concrete local task:** add keyboard-focus and result-announcement tests across TV filtering/pagination, then fix only reproduced accessibility defects. Do not restart infrastructure approvals or production preparation.

**Final decisions:** Phase 22 COMPLETE for local scope; catalogue pagination PASS; supported discovery filters PASS; calendar pagination/navigation PASS; tested Back/Forward PASS; async response isolation PASS; defects 3 found / 3 fixed; automated tests 149 passed / 0 failed / 0 skipped; browser scenarios 40 passed; accessibility PARTIAL; protected artifacts UNCHANGED outside the two authorized TV runtime edits; independent infrastructure DEFERRED; production deployment NO-GO; production UNCHANGED by this task.
