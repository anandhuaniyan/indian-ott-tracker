# Farm & Build — Farmstead presentation upgrade

Local implementation and verification completed on 15 October 2026. **Not deployed.**
No Docker operations, production API connections, scores, notifications, database changes,
migrations, authentication changes, or production configuration changes were performed.

## Player-facing changes

- Original SVG crop illustrations for wheat, carrot, corn, and strawberry, with distinct
  seed/sprout, vegetative, developing, and ripe presentations. Decorative graphics have
  no dependency on external assets. Text names and numeric growth remain authoritative.
- Textured soil beds, furrows, plot numbers, a layered farm landscape, barn, pond,
  irrigation artwork, resource icons, consistent button treatment, and illustrated
  contract cards. Farmstead styles are scoped; no shared game styles were edited.
- Finite planting, growth, watering, harvesting, coin-collection, and completion
  animations. Harvested artwork lifts from its original plot while the reward rises.
  Morning/watering feedback accompanies the existing day-advance action; there is no
  new manual-water rule or altered growth economy.
- Per-plot growth bars, explicit ripe labels, market-basket totals, selected-seed
  checkmarks, seed costs/harvest values, and contextual planting/harvesting advice.
- Container-relative layout fixes a real narrow-board defect discovered when the site
  sidebar appears in landscape. Mobile players get a native seed picker above the
  field and a Grow field button below it, avoiding routine trips to the lower tools.
  Scrolling and browser pinch zoom remain available; no overflow hiding was added.
- Keyboard-operable native controls, focus handling for new contracts/results, readable
  status announcements, and reduced-motion suppression of moving effects. Field text
  contrast was corrected from 3.49:1 to 4.66:1 against the darkest grass color.

UI Styling and UI/UX Pro Max informed touch alternatives, spacing, scoped responsive
layout, contrast, and interruptible motion. The existing React/CSS stack was retained;
no framework, dependency, graphics engine, or new bitmap asset was introduced.

## Preserved behavior

All eight contracts, their goals/deadlines/tiers, prices, crop rotation, irrigation,
version-1 completion storage key, replay, and next-contract flow are preserved.
`farmstead.js`, `FarmBuild.jsx`, the catalogue, original engines, Remix/Mastery logic,
and score API/lifecycle code are unchanged from the task-start source hashes.

Classic remains ranked with six initially available plots. Remix and Daily remain
local-only with nine plots, Rain shower, and their existing rotation bonuses. Daily
still derives its seed from the existing UTC-date rules. Farmstead never starts a
competitive session or submits a score; its leaderboard reads remain read-only.

All 25 catalogue entries remain intact. A before/after SHA-256 manifest covers all
frontend source files and game assets. Only the five Farm-specific source/test files
listed below changed. This is not a fresh browser playthrough of the other 24 games;
their preservation is supported by source identity and the complete regression suite.

## Actual automated results

- **19/19 focused regressions passed** across three files: every contract's legal
  solvability, rotation, resource constraints, irrigation, corrupt/missing/blocked
  storage, versioned persistence, completion/next/replay, rapid actions, visual timer
  cleanup, compact seed selection, and noncompetitive isolation.
- **808/808 games/catalogue tests passed**, 50 files.
- **1,052/1,052 full frontend tests passed**, 83 files, maximum two workers.
- **77/77 production-bundle browser checks passed**, Chromium/Edge, Firefox, and
  WebKit. No HMR server or real backend was used.
- **5/5 additional browser checks passed**: recorded gameplay, actual CDP emulated
  touch cancellation/scroll gestures, 4x CPU-throttled controls, corrupt collection
  recovery, and blocked-storage completion/next flow.
- **Both production-optimized builds passed**: the isolated local-API QA configuration
  and normal `vite build`, 185 modules. Existing React Router `use client` and
  external-output-directory warnings remain nonfatal.

Browser viewports were 320x740, 360x800, 390x844, 430x932, 667x375, 740x360,
768x1024, and 1440x1000. All three engines checked gallery and active controls at
each size; Chromium also checked rotation for each, all eight contracts through legal
UI actions, result layouts, replay, next, and persistence after page reload.
Every audited visible Farmstead control was at least **48px high and 72px wide**.
There was no measured page overflow or clipped Farmstead control.

Original-edition browser checks actually planted wheat, waited for growth, harvested
80 points, and ended each run. The synthetic API fixture received the exact Classic
score of 80; Remix and Daily made no session/score POSTs. Engine tests additionally
verify Classic's exact three-wheat order result (540 points, 59 coins), Remix's Rain
shower and rotation rewards, and same-date Daily determinism/different-date seeds.

Final browser runs recorded **zero unexpected console/page errors, zero HTTP errors,
and zero unexpected/remote requests**. Existing Google Fonts CSS is explicitly replaced
by empty offline fixture CSS; review screenshots use system fallback fonts. This is
a documented fixture boundary, not suppression of application console errors or 5xx.

### Investigation outcomes during QA

- Initial landscape testing found plot widths of 41.66px because a viewport breakpoint
  assumed more space than the game container had. Container queries fixed this.
- The initial original-edition test tried to finish while still playing; the existing
  UI intentionally offers Finish after Pause. The harness now follows that flow.
- An initial offline font request was blocked by isolation and produced a console
  error. The harness now fulfills that specific pre-existing font stylesheet with a
  declared offline fixture. Unexpected requests and console errors still fail tests.

## Performance evidence and limits

Motion uses bounded SVG/CSS transform/opacity effects, with no continuous Farmstead
render loop, SVG filters, remote textures, or animation-dependent rule transitions.
One replaceable visual event and one cleaned-up timer cap transient effect work.

The extra browser report includes 120 frame intervals under 4x CPU throttling and
successful touch commands. These are measurements on this Windows PC's headless
browser, **not physical low-end-device frame-rate certification**. Inspect the final
values in `extra-results.json`; do not interpret the headless compositor cadence as
a guaranteed 60fps result.

## Review media and evidence

All media are under `C:/Users/anadh/Development/indian-ott-tracker/tmp/farmstead-polish-20261015/`:

- Desktop: `after-playing-1440.png`, `after-playing-1440-detail.png`,
  `after-gallery-desktop.png`.
- Tablet: `after-playing-768.png`, `after-playing-768-detail.png`.
- Mobile: `after-playing-320.png`, `after-playing-390.png`, `after-playing-430.png`,
  `after-mobile-field.png`, and `after-completion-mobile.png`.
- Landscape: `after-playing-740.png`.
- Before: `before-desktop.png`, `before-mobile.png`. These show the prior Farmstead
  presentation with a different contract/planting state; they are not identical-state
  pixel comparisons.
- Recording: `farmstead-gameplay.webm` shows planting, watering/growth, harvest/rewards,
  completion, and next-contract flow, followed by the additional QA interactions.
- Raw results: `browser-results.json`, `extra-results.json`, `source-before.json`.
- Task-owned compiled outputs: `dist/` and `production-dist/`. Neither is a reconciled
  production release candidate; do not deploy the unrelated dirty working tree.

## Exact changed files for this pass

- `frontend/src/games/Farmstead.jsx` — presentation, contextual controls, feedback,
  finite event lifecycle, and focus handling.
- `frontend/src/games/FarmArt.jsx` — new original vector crop/scenery/icon components.
- `frontend/src/games/farmstead.css` — scoped visuals, responsive layout, animations,
  reduced-motion rules, and contrast repair.
- `frontend/src/games/Farmstead.test.jsx` — expanded rendered gameplay/lifecycle tests.
- `frontend/src/games/farmScoring.test.js` — new original-edition contract tests.
- `scripts/farmstead_browser_qa.cjs` — isolated static production-bundle browser QA,
  synthetic API fixtures, strict error checks, screenshots/video, and scope hashes.
- `docs/farmstead-polish-20261015.md` — this report.

## Outstanding checks and realistic quality assessment

**Physical Android, iPhone/iPad, real Safari, VoiceOver/TalkBack, mobile browser bars,
and sustained low-powered-device performance are pending. WebKit emulation is not
Safari/device sign-off.** Production nginx/CSP/CDN integration has not been tested
or deployed in this local task; there are no new inline style attributes in Farmstead.

For a physical-device review:

1. Open a separately approved isolated preview, not production for this undeployed build.
2. Play the first contract and a mixed-crop contract in portrait and landscape. Check
   seed selection, plot taps, normal page scrolling, cancelled gestures, browser zoom,
   safe areas, and expanded text sizes.
3. Watch planting/watering/harvest effects during rapid actions and rotation. Repeat
   with OS reduced motion enabled; verify all numeric feedback remains available.
4. Complete, replay, advance, reload, and inspect the device-local completion label.
   An unfinished contract is not autosaved; only completed-contract collection progress
   persists, matching the existing implementation.
5. Check controls with VoiceOver/TalkBack and monitor a sustained 10-minute session on
   a lower-powered Android device for input lag, heat, and animation stutter.

My provisional assessment is **about 8/10 for a casual browser farming minigame**,
not 10/10 and not comparable to a full commercial farming simulation. Visual hierarchy,
feedback, and touch usability improved materially, and automated correctness is strong.
Eight contracts still provide a limited content/economy arc; there is no cloud save,
in-progress persistence, richer seasonal simulation, or physical-device playtest sign-off.
Those limitations prevent an honest 10/10 claim.
