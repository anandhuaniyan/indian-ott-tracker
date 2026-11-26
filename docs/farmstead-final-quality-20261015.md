# Farm & Build — final local quality pass

15 October 2026. **No production deployment or production modification.**
The existing graphics, animations, eight contracts, irrigation, rotation, completion
storage, and original editions were retained. No mechanics were added.

## Demonstrated defects repaired

1. Repeated planting in different plots previously reused identical live-region text.
   Screen readers could receive no changed announcement for the second action.
   Status text now identifies the plot/day; harvest status includes delivery totals.
   The persistent status region is explicitly polite and atomic.
2. New-contract and result focus previously used `preventScroll`, which could leave
   keyboard focus outside the viewport. Focus now scrolls into view. The contract
   heading has a visible keyboard focus indicator and controls have scroll margins.
3. Identically named gallery actions lacked a contract description. Each now refers
   to its contract heading. Results expose their title and summary through accessible
   relationships. This preserves the established button labels and visual design.
4. Added component-level safe-area bottom padding, supplementing existing shared game
   safe-area gutters. This is not physical Safari/notch certification.

UI Styling and UI/UX Pro Max guided these narrow accessibility fixes. No dependencies,
shared game styles, original scoring code, backend, SEO, or production configuration
were changed. The existing artwork was not rebuilt or replaced.

## Physical devices and screen-reader scope

The user confirmed access to **both Android Chrome and iPhone Safari**. Neither phone
is connected to an agent-controlled testing surface and no physical results have been
received. Both are **PENDING**, as are actual TalkBack/VoiceOver spoken announcements,
real Safari, browser-bar/notch behavior, thermal behavior and battery impact.

The automated preview binds to loopback and uses Playwright-intercepted API fixtures;
it is not a phone-accessible preview. That setup must be approved/prepared before the
user runs the [physical checklist](C:/Users/anadh/Development/indian-ott-tracker/docs/farmstead-phone-checklist-20261015.md).
Do not test this undeployed build against production or enter real credentials.

Chromium's actual accessibility tree was inspected for plot names, native seed-picker
semantics and a polite live region. Keyboard Enter/Space/Tab, the 3px focus ring,
onscreen contract/results focus and reduced-motion behavior passed. Unit tests verify
contract descriptions and the result title/summary. These checks are **not** a spoken
screen-reader audit or full WCAG conformance certification. A 200% Farmstead base-text
scaling probe had no page overflow; this is not OS Dynamic Type/browser-zoom certification.

## Long-session findings — actual elapsed test

A production-optimized local bundle ran for **600.437 seconds** under Chromium/Edge
**4x CPU throttling**, at 390x844 with touch emulation:

- **98 primary completion/replay cycles**, plus 19 gallery/reselection flows and nine
  Classic-menu unmount/remount flows, each with another legal contract completion.
- Repeated planting, day-advance watering/growth, harvesting and result navigation
  remained usable. No scores were posted; only synthetic GET fixtures were used.
- Every settled checkpoint had zero tracked 1200ms visual timers, zero transient effect
  nodes and zero running document animations. Unmount checks found no retained visual
  timer. Timers from unrelated libraries are not represented by this targeted counter.
- Completed collection remained exactly `farm-1` without duplicate entries; reload
  preserved the delivered status. The follow-up matrix covers all eight contracts.
- Post-GC JS heap: **4,574,376 → 5,683,772 bytes**, a rise of **1,109,396 bytes
  (about 1.06 MiB)**. DOM elements stayed **354 → 354**; retained DOM nodes were
  **638 → 629**. There is no claim of zero heap growth or proof against indefinite
  leaks. The run passed its predeclared review thresholds of less than 5 MiB retained
  heap growth and fewer than 100 extra retained DOM nodes; neither threshold was relaxed.

The soak's periodic frame sampler ran **after** transient effects settled. A separate
4x-throttled probe explicitly sampled **360 frames during active transitions**:

- Planting: median 20.0ms, p95 20.2ms, maximum 20.3ms; moving effects observed.
- Watering/growth: median 20.0ms, p95 20.2ms, maximum 20.3ms; up to 28 concurrent
  CSS animations observed, including the bounded droplets.
- Harvest/reward: median 20.0ms, p95 20.2ms, maximum 20.3ms.
- Completion: median 20.0ms, p95 20.1ms, maximum 20.4ms.

This headless compositor ran near **50fps**, not proven 60fps. Results describe this
Windows PC under synthetic throttling, not a low-powered Android GPU or iPhone.
Longer physical profiling remains outstanding, including investigation if heap keeps
growing beyond warm-up on a phone.

## Automated regressions and builds

- **1,053 tests passed across 83 frontend files**, maximum two workers.
- **20 focused Farm tests passed across three files**, including all contract
  solvability, resource/irrigation/rotation rules, completion/replay/next, local storage,
  visual timer cleanup, accessible descriptions/announcements and original scoring.
- Isolated QA production build and normal production build both passed, **185 modules**.
  Existing React Router `use client` and outside-root output-directory warnings remain
  nonfatal. No image was built and no output was deployed.
- **77/77 final browser checks passed** in Chromium/Edge, Firefox and WebKit, using
  compiled assets without HMR. Viewports: 320x740, 360x800, 390x844, 430x932,
  667x375, 740x360, 768x1024 and 1440x1000; Chromium also rotated each size.
  All eight contracts completed through legal UI actions; replay/next, reload
  persistence, reduced motion and original-edition score isolation passed.
  There were **zero unexpected console/page errors, HTTP errors or remote requests**.
  No audited Farmstead control was clipped and no page overflow was measured.

Original Classic/Remix/Daily engine, Mastery/Remix, date/seed, catalogue, storage and
score lifecycle source files remain unchanged. The standard browser matrix exercises
a timed wheat harvest worth 80 points in each original edition with synthetic API
fixtures; Classic alone may POST to that fixture. Farmstead never starts/submits a
ranked session. No production scores, notifications or user accounts were used.

Other-game preservation is checked with the previous frontend-source/game-asset SHA-256
manifest and the complete regression suite. This is not a fresh manual playthrough of
the other 24 games. The reviewed catalogue retains 25 entries.

## Review media and raw evidence

- [Large-text mobile screenshot](C:/Users/anadh/Development/indian-ott-tracker/tmp/farmstead-final-quality-20261015/mobile-large-text.png)
- [Mobile result/focus screenshot](C:/Users/anadh/Development/indian-ott-tracker/tmp/farmstead-final-quality-20261015/mobile-results-focus.png)
- Refreshed normal desktop/tablet/mobile screenshots are in
  `tmp/farmstead-polish-20261015/after-playing-1440-detail.png`,
  `after-playing-768-detail.png`, `after-mobile-field.png` and the full-page counterparts.
- `tmp/farmstead-final-quality-20261015/results.json`: elapsed soak, all heap/DOM/timer
  samples, keyboard/accessibility checks and error arrays.
- `tmp/farmstead-final-quality-20261015/accessibility-tree.json`: Chromium AX tree.
- `tmp/farmstead-final-quality-20261015/active-animation-results.json`: frame intervals.
- `tmp/farmstead-polish-20261015/browser-results.json`: final viewport/gameplay matrix.

API/auth responses are synthetic. The pre-existing remote Google Fonts stylesheet is
explicitly replaced with offline fixture CSS; screenshots use fallback fonts. Unexpected
console errors, application failures, HTTP errors and remote requests remain test failures.

## Changes and release preparation

Runtime changes this pass: `Farmstead.jsx` and `farmstead.css` only. Tests/tools added
or updated: `Farmstead.test.jsx`, `farmstead_browser_qa.cjs`,
`farmstead_final_quality.cjs`, `farmstead_animation_probe.cjs`, and
`farmstead_prepare_review.cjs`. Reports/checklists/plans and the five-file source-only
review bundle are task-owned additions. No existing game or unrelated work was removed.

The [frontend release/rollback plan](C:/Users/anadh/Development/indian-ott-tracker/docs/farmstead-frontend-release-plan-20261015.md)
requires a frozen current-production frontend baseline, five-file reconciliation,
candidate asset-graph/nginx/CSP checks, fresh immutable candidate/rollback image IDs,
and approval before frontend-only replacement in the original Compose project.
API, workers, beat, Redis, PostgreSQL, volumes and Cloudflare are protected.

`ops/farmstead-quality-20261015/source-manifest.json` and `source/` hold the exact
five runtime review inputs. Their status is **SOURCE_REVIEW_ONLY_NOT_DEPLOYABLE**.
The full dirty-tree QA builds are not release candidates. Current production image
IDs/health were not queried or assumed. The historical root precheck still expects
revision `f1a4c8d20501`; it was read only and must not be used/bypassed as a current
release gate. A reviewed fresh baseline/precheck is required before deployment.

## Remaining defects, limitations and verdict

- The two demonstrated announcement/focus defects are repaired and covered by tests.
- No new mechanics or visual redesign were introduced.
- Physical Android/iPhone, spoken screen-reader output, true browser zoom/Dynamic Type,
  safe-area/browser bars, sustained low-end GPU/thermal/battery checks remain pending.
- Completion-only storage is preserved; unfinished contracts are not autosaved. This is
  an existing limitation, not a new regression or a request to expand scope.
- Heap rose during the soak; longer physical profiling is still needed before claiming
  indefinite-session memory stability.
- Production-baseline reconciliation, candidate/CSP checks, fresh rollback identity
  and separate deployment approval remain mandatory.

**Provisional quality: 8/10 as a casual browser farming game.** The evidence supports
better accessibility and bounded ten-minute desktop behavior, not a 10/10 claim.
The score remains provisional because the user's highest-priority physical and spoken
accessibility checks have not been performed. Local review can proceed; production
release and physical-device sign-off are **not complete**.
