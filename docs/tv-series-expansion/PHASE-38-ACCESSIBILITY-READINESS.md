# Phase 38 — TV accessibility and local release-readiness

28 October 2026. **COMPLETE for authorised local audit and corrections.** Overall accessibility qualification remains partial; production deployment remains **NO-GO**.

## Review and findings

Read Phase 37 and inspected its country propagation, season-choice pending state and selected-timezone date corrections, together with Phase 37 regression tests. Reviewed TV accessibility helpers, shared components and detail rendering. Retained the existing Phase 21–23 history, spoiler, request-ordering, error and announcement coverage. No completed provisioning phase was repeated.

**One confirmed defect fixed:** detail pagination and error Retry removed the focused control without transferring focus. The shared focus helper only looked for the catalogue/calendar results heading, which does not exist on detail routes. Five new regressions reproduced this before correction: season-list paging, episode-list paging, series Retry, season-list Retry and episode Retry. All five failed before the fix and pass afterward.

The helper retains the existing results-heading behavior and falls back to the persistent TV main region on detail pages. It makes that region programmatically focusable with the existing visible focus style before the request removes its controls. It does not change normal filter focus, route transitions, native select operation or spoiler policy. Main-region focus is deliberately stable through loading; this does not claim spoken announcement acceptance.

## Verification

- **Frontend: 103 passed, 0 failed.** Dedicated envDir:false Vitest configuration, synthetic fetch fixtures, narrow child environment and no production proxy. Includes the prior 98 cases plus five new cases. Pre-fix failures are evidence, not final failures.
- **Backend: 13 passed, 0 failed.** Existing Phase 21/22 HTTP contracts using synthetic SQLite and an empty working directory. Network connections denied except construction of the standard library's owned Windows asyncio socketpair. No migration selected. The runner was executed outside the Windows sandbox for its known self-pipe restriction. One existing Starlette TestClient deprecation warning remains.
- **Synthetic browser build: PASS.** Dedicated configuration disables environment discovery, external API origin, analytics and ads. No production configuration loaded.
- **Browser: 28/28 scenarios PASS**, seven public routes × 320/1024 px × Chromium/Edge and WebKit. This is a focused follow-up; Phase 37's five-width 70-scenario matrix was not unnecessarily repeated.
- Browser assertions cover named controls/links, one H1, no horizontal overflow, uncaught errors, country-preserving keyboard card activation and keyboard spoiler reveal/hide. Season-list and episode-list scenarios additionally verify keyboard pagination focuses the persistent main, has a non-none computed outline, and supports browser Back/Forward.
- **28 browser accessibility snapshots** captured from the TV main region, asserting navigation and heading semantics. These are browser-generated ARIA snapshots, not native screen-reader transcripts. No comprehensive WCAG rule engine ran: axe-core was unavailable in the checked frontend and bundled runtime dependency roots. No package was installed. Accessibility automation is therefore **PARTIAL**, despite all selected assertions passing. Contrast, every focus-order combination, zoom and all assistive-technology interactions remain unqualified.

The retained tests verify country across hierarchy/calendar navigation, delayed season choices without false empty states, frozen-clock timezone rollover, search/filter bindings, cursor pagination/history, episode details, spoiler resets/opt-in history, loading/error/retry and stale-response exclusion. Calendar navigation and ARIA summaries are covered by existing component tests; this phase does not claim new native calendar spoken-output testing. Browser snapshots cover loaded routes; delayed/error focus is verified by the new mocked regressions, not an exhaustive browser state matrix.

## Native screen reader

**BLOCKED / not performed.** No running NVDA or Narrator process was observed. The three conventional NVDA executable locations checked were absent; this does not prove there is no portable installation elsewhere. Windows Narrator availability does not establish a controlled spoken-output qualification workflow. No reader was launched or installed and no spoken output was accepted. WebKit automation does not qualify Safari/VoiceOver. Phase 24 manual acceptance remains held.

## Functional completeness and remaining blockers

The existing public TV capabilities remain present: overview, seasons, episode data, availability, release dates, search, supported filters, calendar and spoiler protection. No missing capability or additional product defect was demonstrated in this audit. Previously documented calendar provider/language controls and discovery availability-status UI remain feature gaps outside this correction scope. Real provider data/rights, PostgreSQL runtime, private-account qualification and release gates remain unqualified or held. Synthetic success is not live release-date/provider correctness.

Highest priority: an owner-assisted native screen-reader pass on this isolated synthetic candidate, covering detail pagination/retry, route focus, status/error announcements, season selection, calendar and spoilers. Use the Phase 24 qualification procedure; any installation requires its separate approval. Production remains NO-GO.

## Files and protection

Existing runtime file changed: `frontend/src/features/tv/accessibility.jsx` only. New regression file: `frontend/src/features/tv/Phase38.test.jsx`. New dedicated tooling/evidence is under `ops/tv-series-phase38/`: isolated frontend/backend runners and configurations, synthetic browser entry/build/runner, pre-fix/final results, browser snapshots/screenshots, native capability checks, baseline and protection record. This report is new. Phase 37 tooling was copied into a new phase directory; its historical evidence was preserved.

Compared **6,949 task-opening baseline paths**: exactly the authorised accessibility helper changed; **zero unexpected differences**. Protected Pinterest, shared Celery, authentication/recovery, migrations, production Docker/env files and historical evidence remained byte-identical within that baseline. Existing uncommitted work was preserved. No Git reset/stash/checkout/commit was performed. Frozen provisioning source manifests were not refreshed; later source transfer reviews must account for the new candidate identity.

No Docker command, resource creation/modification, migration, production connection, credential access, second-PC operation or deployment occurred. Production unchanged describes task actions, not a production health audit.

Evidence: `ops/tv-series-phase38/frontend-before.json`, `frontend-final.json`, `backend.xml`, `browser-final.json`, `*.aria.txt`, `native-capabilities.json`, `protection.json`. Frontend/backend/build logs retain warnings. No selected final test failed. Generated owned build/temp/cache evidence stays inside the Phase 38 package.
