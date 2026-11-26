# Phase 21 — Final local readiness

27 October 2026, Asia/Singapore. **COMPLETE for authorized local cross-route qualification. Production deployment remains NO-GO.** Path B remains temporary; independent infrastructure is deferred without waiving any security hold.

## Outcome

Three reproduced defects fixed: episode spoiler state carrying across route identities, a transient spoiler-enabled destination request during season changes, and detail-list pagination trails becoming incorrect across browser history/series changes. All final selected tests pass. See `PHASE-21-CROSS-ROUTE-TESTS.md` for reproductions, intended behavior and evidence limitations.

Spoiler choice now belongs to the URL. Normal navigation starts hidden; explicit `spoilers=true` survives Back/Forward and refresh. Season/episode detail pagination uses history-entry state bound to pathname and query scope. No global preference, persistent storage, backend cursor bypass or authentication change was introduced. Existing layout and controls are retained.

## Exact changed files

Existing application runtime files modified:

- `frontend/src/features/tv/Details.jsx`
- `frontend/src/features/tv/components.jsx`

New test files:

- `frontend/src/features/tv/Phase21.test.jsx`
- `frontend/src/features/tv/test/routeFixtures.js`
- `tests/test_series_phase21.py`

New isolated QA package:

- `ops/tv-series-phase21/verify.py`
- `ops/tv-series-phase21/qa.vite.config.mjs`
- `ops/tv-series-phase21/qa.html`
- `ops/tv-series-phase21/qa-entry.jsx`
- `ops/tv-series-phase21/browser.cjs`
- `ops/tv-series-phase21/finalize.py`
- Final/failure JSON, JUnit/logs, hashes, screenshots and isolated review builds, inventoried by `ARTIFACT-MANIFEST.json`.

New documents: this report and `PHASE-21-CROSS-ROUTE-TESTS.md`. No existing historical report or frozen package was rewritten. Pre-existing dirty/untracked work was preserved; no staging, reset, stash, cleanup of unrelated paths or commit.

## Final verification results

- Initial reproduction: 21 cases, 11 failing / 10 controls passing; three confirmed product defects.
- Final frontend: **106 passed, 0 failed** — 23 new Phase 21 + 11 Phase 20 + 24 existing TV + 48 movie tests.
- Actual HTTP API contracts: **2 passed, 0 failed**, synthetic in-memory SQLite, 1.21 seconds. Production database/Redis targets explicitly disabled; existing fixture boundaries retained.
- **Total automated tests: 108 passed, 0 failed, 0 skipped** in the final selected runs. Earlier incomplete/failing harness runs and historical Phase 20 totals are excluded.
- Browser: **40 passed, 0 failed** final scenarios across Chromium/WebKit, mobile 320 and desktop 1440.
- Normal production-mode frontend builds: **TV ON PASS; TV OFF PASS**, isolated outputs under this package. Separate QA-driver build PASS. No production image rebuilt or release artifact overwritten.
- Accessibility: **PARTIAL** overall. Automated name/heading/overflow/error checks and keyboard toggle passed; native Safari/assistive-technology review remains outstanding. No claim of comprehensive WCAG compliance.
- API/application/schema changes: none. Existing movies, games/Chess, Dream Cast, readers, donations, Instagram, administration and shared SEO source remain unchanged.

## Protected scope and cleanup

Before changes, exact retained identities verified: **152 frozen Phase 9 ON/OFF build files and 183 Phase 20 package entries** matched their manifests. The 5,806-path baseline includes current application/frontend/migration sources, prior TV documents and historical TV packages. Final comparison: **5,804 original paths unchanged**, two authorized TV runtime changes, four new frontend test/fixture/document paths and **zero unexpected differences**. `protected-verification.json` records exact paths; `baseline-verification.json` records the starting identity checks. The new backend test is additionally included in the final artifact manifest. This is local preservation evidence, not a comparison of production against Git HEAD.

Owned browser contexts and loopback server closed after qualification. Fixture SQLite engines are in memory and disposed by the existing test fixtures. Workspace-local temporary browser/test files are removed; review builds, synthetic screenshots and redacted test evidence are deliberately retained. No Docker container or cloud resource was created in this phase. `cleanup.json` records the cleanup outcome.

No production deployment, container restart, database write, held migration, backup/credential access, Cloudflare change, public TV activation or release-hold removal occurred. No authentication/recovery/quarantine, Journey or other held workstream was modified. Production remains unchanged **by this task**; no new production health/drift audit is claimed.

## Remaining limitations and next task

Independent recovery/history durability, image admission, protected backup, secure rollback, held migration chain and real account/WebSocket qualification remain blocked/deferred in their existing workstreams. Local fixture success does not clear those requirements. Commercial metadata/artwork/provider permissions, reviewed real data, native accessibility acceptance, production compatibility and release authorization remain unresolved. No live ingestion or infrastructure approval work was restarted.

The browser fixture tests do not establish concurrent PostgreSQL capacity, provider correctness or production routing/cache behavior. Direct links containing an opaque cursor from another scope remain errors rather than silently resetting or guessing a page. Explicit spoiler URLs are shareable opt-in; normal links do not carry that flag.

**Next concrete local task:** apply the same browser-history qualification to catalogue/discovery and calendar pagination, including filter changes and Back/Forward. Their existing local cursor stacks were not redesigned in this phase; reproduce any failures before changing them. Keep authentication and infrastructure work on hold.

**Final decisions:** Phase 21 COMPLETE; spoiler-state isolation PASS; season pagination isolation PASS; tested cross-route navigation PASS; defects 3 found / 3 fixed; automated tests 108 PASS; browser scenarios 40 PASS; accessibility PARTIAL; protected artifacts UNCHANGED outside the two authorized TV runtime files; independent infrastructure DEFERRED; production deployment NO-GO; production UNCHANGED by this task.
