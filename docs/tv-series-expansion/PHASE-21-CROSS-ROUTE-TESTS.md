# Phase 21 — Cross-route test evidence

27 October 2026, Asia/Singapore. Synthetic local qualification only. Production NO-GO; independent infrastructure deferred.

## Baseline and intended behavior

Continued the completed Phase 20 checkpoint. Before changes, 152 retained Phase 9 build files and all 183 entries in the Phase 20 artifact manifest matched their hashes. Recorded 5,806 source/document/historical TV package paths in `ops/tv-series-phase21/before.json`. No existing Phase 21 checkpoint was found.

The frontend design requires spoilers hidden by default and filters/cursors preserved during browser history navigation. This phase makes the following behavior explicit:

- A normal series, season or episode link starts at that destination's default hidden-spoiler state and first page. It does not inherit another destination's state.
- Explicit spoiler opt-in is represented by `spoilers=true` in the current URL. Back/Forward restores that choice, and refresh or copying that explicitly opted-in URL preserves it. A fresh URL without that parameter is hidden. The parameter contains only a boolean, not synopsis text, and is not an authentication permission.
- Turning spoilers on or off resets episode pagination because the API binds its cursors to that flag. Country and other existing parameters are retained by that toggle.
- Each season/episode-list history entry stores its own prior-cursor trail, scoped to pathname and non-cursor query parameters. Back/Forward restores it. A direct paginated URL or a fresh copied link has no fabricated Previous-page destination; valid Next remains available.
- The API uses opaque cursors, not integer page numbers. Malformed, negative-offset-shaped, out-of-range and wrong-scope synthetic cursors produce an explicit error; no offset or cursor security rule is relaxed.

## Reproductions and root causes

The initial 21-case suite produced **11 failures and 10 passing controls** (`defects-before.json`). These failures establish three defects, not eleven unrelated bugs.

1. **Episode spoiler leakage.** Reveal Episode 1, then navigate within the mounted router to Episode 2, another season or another series. The checkbox stays checked and the destination is requested with spoilers enabled. Component-local state was not scoped to route identity. Fixed by deriving the choice from the current URL; ordinary links omit the opt-in.
2. **Transient season spoiler leakage.** Reveal Season 1, then use its selector to open Season 2. An effect eventually clears state, but the destination's first episode request already uses the old `true` value. Replaced the post-render reset with the same URL-owned choice, so the first destination request is hidden.
3. **Pagination history leakage/loss.** Visit episode pages 1, 2, 3; browser Back to page 2; press Previous. The local stack can point at page 2 again. Switching series can retain a previous series' season-list stack, while returning to a season can lose its Previous control. Replaced only the detail-list pager's component stack with history-entry state, bound to pathname and sorted non-cursor query parameters.

No backend application defect was established; cursor mismatch rejection is correct behavior.

## Final automated coverage

`frontend/src/features/tv/Phase21.test.jsx`: **23/23 passed**. The final suite adds refresh and loading/error controls after the initial reproduction run.

- Episode switching within a season, across seasons and across series; no destination spoiler-enabled request without opt-in.
- Season switching from revealed state, checking both checkbox state and outgoing request flags.
- Back/Forward, route replacement, fresh deep links and simulated refresh with explicit URL opt-in.
- Page 1 → page 3 → season switch → Back → Previous; separate series' season-list history.
- Spoiler-dependent pagination and history across on/off choices.
- Direct first and later pages of a 300-episode synthetic season, bounded to 24 rendered records.
- Invalid/wrong-scope cursors, empty season and one-episode season.
- Delayed season and spoiler-bearing episode responses, including a mock deliberately completing after abort; old identities never overwrite the destination.
- Rapid navigation, loading without a previous title, 503/error clearing and route replacement.
- All Series → Discover → Calendar → Series → Season → Episode identity and links.

Existing TV suite **24/24**, Phase 20 regression suite **11/11**, movie Public/Search/MovieCollections **48/48**: final frontend total **106/106** (`frontend-final.json`). Phase 20 date rendering, calendar ranges/boundaries and spoiler cursor reset remain covered.

`tests/test_series_phase21.py`: **2/2 passed** against actual FastAPI routes and synthetic in-memory SQLite (`api-contract.xml`, `api-contract.log`). Verified default episode synopsis omission, explicit reveal, valid hidden/revealed pagination and HTTP 422 for cross-season or changed-spoiler cursor reuse. This is not PostgreSQL contention, real account authentication or recovery qualification. No held migration was run.

## Browser evidence

**40/40 passed**: ten workflow groups × Chromium/WebKit × 320/1440-pixel viewports (`browser-results.json`). Groups:

1. Episode/season/series spoiler isolation, including keyboard Space on the checkbox.
2. Season selector spoiler isolation and first-request flag.
3. Browser Back followed by Previous-page correctness.
4. Season selection followed by return to page 3 and Previous.
5. Series isolation for paginated season lists.
6. Spoiler Back/Forward, real browser reload and route replacement.
7. Spoiler-dependent cursor history.
8. Direct later page, reload, empty/one-episode seasons and invalid cursor error.
9. Cross-section navigation through details to the correct episode.
10. Delayed response, rapid navigation and 503/retry recovery.

The QA-only driver uses React Router `navigate` around the actual unchanged `App`; browser Back/Forward/reload are real browser actions. It adds no production navigation feature. Its separately built HTML/entrypoint is absent from normal ON/OFF build inputs. API responses and artwork are fixtures; all off-origin browser requests are blocked. There is no live metadata, analytics or production service qualification.

Each group checks one TV H1, named controls, no horizontal document overflow and no uncaught page errors. Mobile/desktop season screenshots are retained; the mobile screenshot was visually inspected. Keyboard checkbox operation passed. This is automated/accessibility spot checking, **not** manual Safari/VoiceOver or WCAG conformance qualification.

## Harness corrections and provenance

Retained failures are not counted as passing runs. The initial browser bundle needed its QA HTML root inside the QA build root. Node fixture imports needed an explicit `.js` suffix. A unit loading assertion initially matched the QA driver's `<output>` status as well as the product loading status; it now scopes to the product region. Browser checkbox assertions now click and wait for the asynchronous URL/data state. The cross-section test initially inspected a transition before the destination episode H1 was ready; waiting for that H1 resolved the transient label finding. No product label or safety check was removed to pass those checks.

Evidence and corrected test sources are preserved under `ops/tv-series-phase21/`, with `ARTIFACT-MANIFEST.json` binding final paths and hashes. Historical packages were read/hashed only; no old test runner or historical evidence-output path was used.
