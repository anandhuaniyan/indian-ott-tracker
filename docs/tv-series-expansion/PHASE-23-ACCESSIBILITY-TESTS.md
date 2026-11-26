# Phase 23 — TV accessibility and keyboard evidence

27 October 2026, Asia/Singapore. Synthetic local QA only; production NO-GO and independent infrastructure deferred.

## Baseline and interaction policy

Read the Phase 20/21 final reports and both Phase 22 reports. No pre-existing Phase 23 checkpoint was found. Before changes, **6,421 paths** recorded; **183 Phase 20, 262 Phase 21 and 265 Phase 22 manifest entries**, plus **152 frozen build files**, matched their recorded identities. Existing accessibility guidance was applied to TV controls only.

Policy for the tested `/series/*` routes:

- Filter edits, submission and calendar week controls retain the user's stable control. Background completion does not automatically focus results.
- Pagination and Retry would remove their initiating control. Before that update, focus moves to a stable, programmatically focusable results heading. It remains there while results load. Tab continues into normal document order; no trap or new shortcut is added.
- A TV pathname change initiated by a series/section link focuses the destination H1. Query-only updates do not invoke route focus. Direct initial loads keep normal browser behavior. If a user deliberately moves focus while details load, completion must not steal it.
- Loaded summaries report the number **on this page**, page position where known, and active query context. They do not claim a total number of matching records. A direct opaque-cursor link without a known trail is described as a linked page with an unavailable page number.

## Reproduced defects — three

Initial seven-case test run: **six failures and one passing control** (`defects-before.json`).

1. **Focus lost when transient controls disappear.** Focus Next page, activate it while its request is deferred: focus falls to body when the pager unmounts. The same happens to Retry. Root cause: no stable focus destination before replacing these controls. Fix: a persistent results heading, with scoped pager/Retry transfer before the update.
2. **Completion announcements absent.** After loaded or empty results, the count is plain text and no status region remains. Calendar has the same missing completion semantics. Fix: one stable atomic polite status region per catalogue/calendar view; current-page count and query context are announced after a 200 ms settling interval. Loading is announced after 500 ms. Cleanup and request identity suppress obsolete timers; existing error alerts remain the error announcement, without repeating the error in status. Visual loading remains, with its separate live role disabled only where this shared status owns announcements.
3. **Destination focus missing on TV navigation.** Keyboard-activate a series card; the old link unmounts and focus does not reach the destination H1. Fix: a TV-only pathname observer transfers focus when appropriate, waits for a heading if needed, disconnects on completion/navigation and respects a subsequent deliberate user focus choice.

The previously passing filter-focus control remains passing. No global route/focus system, custom dropdown or unrelated UI was redesigned.

## Final automated tests

**137 frontend tests passed, 0 failed, 0 skipped** (`frontend-final.json`): seven Phase 23 + 24 Phase 22 + 23 Phase 21 + 11 Phase 20 + 24 existing TV + 48 movie Public/Search/MovieCollections cases. Baseline failures and historical totals are excluded.

New coverage: pending pagination focus, Retry focus, one atomic result summary with filters/page, empty/calendar completion, series-link destination focus, stable filter focus and stale response suppression without focus theft. Prior date/calendar validation, rapid calendar query merging, cursor history and spoiler isolation remain passing. No API/backend implementation changed; unrelated authentication/database suites were not rerun.

Both normal production-mode frontend builds (TV ON/OFF) and the separate QA-driver build passed. All output is under `ops/tv-series-phase23/`; no historical candidate or production image was rebuilt or replaced.

## Browser verification

Final **28/28 passed**: seven groups × Chromium/WebKit × mobile 320 / desktop 1440 pixels (`browser-results.json`). An earlier passing 28-case run is retained separately; it is not added to the final count. Final assertions additionally check focus after query Back/Forward.

1. Next with Space, Previous with Enter; meaningful focus during pagination, Back/Forward focus and page announcements; computed focused-heading outline is 3 px solid.
2. Tab/Shift+Tab between supported controls; native select ArrowDown/Enter and Escape; Enter to submit; empty-result announcement; Space on Clear; focus stays with the chosen control.
3. Enter on a series card; destination H1 focus; Tab can leave it; route Back/Forward focus.
4. Calendar week controls with Space, country native keyboard selection, Escape and Enter pagination; stable control versus results focus follows policy.
5. Failed request exposes one alert; Enter on Retry transfers focus meaningfully and successful completion clears the alert.
6. A delayed older search completes after a newer one: no obsolete query summary, duplicate observed summary or filter focus theft. One atomic status region remains.
7. A deliberate focus choice during delayed details survives completion; a slow filter exposes loading feedback without moving focus; leaving it prevents a late result from announcing on the destination route.

Every group checks one TV H1, named controls, no horizontal document overflow and no uncaught page errors. Native inputs/selects/buttons/links retain their widget behavior. There is no TV custom dialog in these workflows; custom-dialog Escape/trap behavior is not applicable and was not invented. Existing focus rings remain; programmatically focused headings receive a TV-scoped visible ring. Decorative backdrops and poster alternative/fallback semantics were inspected and retained.

The QA driver wraps the actual unchanged `App` with React Router navigation. Real browser keyboard/history operations are used, with synthetic API/artwork responses and off-origin traffic blocked. This is not a production or live-provider test.

## Screen-reader status and limits

**PARTIAL; manual testing pending.** No actual NVDA, Narrator, JAWS or VoiceOver interaction session was performed. Automated browser/DOM semantics cannot prove spoken output, announcement timing or usability in a real screen reader. WebKit automation is not native Safari/VoiceOver certification. No local axe-core installation was available in the checked frontend/runtime locations; automated checks here are explicit DOM, focus, keyboard and mutation assertions, not an axe scan or WCAG certification.

The 200/500 ms windows coalesce rapid changes within those intervals; they cannot predict a later user action or guarantee every assistive technology will announce identically. Errors use the existing immediate alert. The separate legacy `/anime` entrypoint and unrelated app routes were not newly keyboard-qualified. Exact native scroll restoration, full contrast audit and manual assistive-technology acceptance remain outstanding. No new infrastructure or production permission is implied.

Evidence and final source hashes: `ops/tv-series-phase23/ARTIFACT-MANIFEST.json`. Historical package bytes are unchanged; live TV source entries in historical manifests are intentionally superseded by this authorized development, not rewritten in those manifests.
