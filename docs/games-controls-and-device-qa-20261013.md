# Games control alignment and device-size verification — local only

## Outcome and scope

All **25 existing games are preserved**. This pass addresses control sizing,
alignment, spacing and readable action labels across the catalogue. It does not
claim every game is 10/10 or every physical device is certified compatible.
No deployment, Docker operation, migration, production score, notification,
authentication change or backend/application-rule change was performed.

UI/UX Pro Max and UI Styling guided touch alternatives, spacing, responsive
containment, readable controls and preservation of the existing game geometry.
The React/CSS stack was preserved; no UI framework/dependency was introduced.

## Implemented improvements

- Shared normal action controls have a consistent **48px minimum height**, at
  least 44px width, readable 14px labels, natural wrapping and focus indicators.
  Coarse-pointer arcade controls have a 52px minimum height.
- Phone arcade toolbars and action controls use balanced two-column grids;
  desktop/tablet layouts retain adaptive grids and wrapping groups.
- Edition titles/descriptions are more readable. Intrinsic-height grid buttons
  prevent the WebKit description-clipping defect discovered during testing.
- Room-sharing, voice and board-camera controls no longer revert to smaller
  heights through late-loading feature styles. Voice action grids use two
  columns on phones; camera controls retain adequate spacing.
- Lobby actions, purchase/auction actions and Chess side-panel actions align
  consistently. Portal-dialog actions have consistent sizes and readable,
  full-width direct action buttons.
- Removed inline 46px campaign-entry overrides in Snake and Block Key.
- Board tiles, chess squares, suit/card/deck artwork, Sequence Finder cards,
  pixel thumbnails, canvas coordinate transforms, rules and animations remain
  governed by their existing geometry. Dense board cells are not forcibly
  enlarged to the ordinary action-button size.
- No page-level overflow hiding was added.

## Actual verification

- **Chromium/Edge: 770 passed**, all 25 games.
- **Firefox: 770 passed**, all 25 games; mouse and keyboard activation.
- **WebKit: 770 passed**, all 25 games; emulated touch activation.
- **252 additional checks passed:** Remix and Daily for all 18 arcade games,
  active Block Key/Snake/Neon Lane/Tower Drop campaign controls, and CineGuess
  Daily Cine Clue/Stream Marathon. Classic/Showdown is covered by the main pass.
- **40 dialog/room checks passed:** Property Empire tile details and zoom/Fit,
  leave-confirmation dialogs for all four original multiplayer games and
  Sequence Finder, plus Sequence Finder's four-seat layout.
- **18 focused rendered-CSS regression cases passed** across three engines and
  six screen sizes, including 16 control targets per case, long labels,
  disabled edition buttons and deliberately late-loading feature styles.
- **761 frontend game tests passed across 45 files**, max two workers.
- **152 backend contract/regression tests passed**, isolated SQLite and local
  Redis fallback settings; 24 existing deprecation warnings.
- **Production build passed**, 176 modules. Existing React Router `use client`
  bundler warnings remain. Output is task-owned, not deployed.

Main viewports: 320×844, 360×800, 375×812, 390×844, 412×915, 430×932,
667×375, 740×360, 812×375, 915×412, 768×1024, 1024×768, 1280×800,
1440×900. Six-seat computer fixtures cover the original four room games;
Chess uses a two-seat unrated fixture. Viewport changes exercise orientation
and layout reflow. The checks cover rendered primary-control bounds, font
size, label clipping, overlapping control groups and horizontal page overflow.

Final main runs had **zero HTTP error responses, page exceptions, unexpected
console errors or measured layout defects**. External font/poster requests are
deliberately aborted under the loopback-only policy and retained in raw evidence;
fallback-font layouts were tested. The tests start games and exercise controls,
not every possible match outcome or every hardware-dependent interaction.

## Evidence

Exact registry and per-game/phase/viewport/control measurements:

- `tmp/games-controls-20261013/chromium/results.json`
- `tmp/games-controls-20261013/firefox/results.json`
- `tmp/games-controls-20261013/webkit/results.json`
- Registry copies are alongside each results file.
- Additional flows: `tmp/games-controls-20261013/modes/results.json` and
  `tmp/games-controls-20261013/dialogs/results.json`.
- Mobile, landscape, tablet and PC screenshots accompany each engine's results.
- Earlier failing size audit remains in `tmp/games-controls-20261013/browser/`.
  Failures were investigated rather than used as passing evidence. Campaign
  harness entry selectors and dialog-animation timing were corrected as well.
- Before-this-pass screenshots remain under `tmp/chess-advanced-20261013/browser/`.

Unrelated dirty-tree whitespace errors found by `git diff --check` were not
changed. Existing production/SEO source and historical release evidence remain
untouched. Browser contexts/connections are closed by helper cleanup; only
task-owned loopback QA processes were started/restarted.
The QA server was stopped after the final passes; port 5239 has no remaining
task-owned listener. Test artifacts and task-owned browser runtimes are retained
for reproducibility. Production services were not stopped or restarted.

## Exact implementation files changed

- `frontend/src/games/control-layout.css` (new shared scoped rules)
- `frontend/src/games/GameLayout.jsx` (imports those rules)
- `frontend/src/games/games.css` (edition-label sizing)
- `frontend/src/games/BlockKey.jsx` (remove inline height)
- `frontend/src/games/Snake.jsx` (remove inline height)

New QA helpers: `scripts/games_controls_preview.py`,
`scripts/games_controls_browser.cjs`, `scripts/games_controls_modes.cjs`,
`scripts/games_controls_dialogs.cjs`, `scripts/test_games_control_layout.cjs`.
This report is also new. Matching Firefox/WebKit QA runtimes were downloaded
only into task-owned `tmp/games-controls-20261013/browsers/`.

## Outstanding real-device checklist

**Android/iPhone/iPad/macOS Safari, actual microphone/audio, device performance,
browser-bar/safe-area behaviour and real accessibility tooling are UNVERIFIED.**

On real Android Chrome and iPhone/iPad Safari:

1. Play representative arcade, painting and card games in portrait/landscape.
   Hold/release, swipe, paint, zoom/pan and cancel a gesture; scroll normally
   outside the active board. Check browser bars and the software keyboard.
2. Check 6-player hands/panels, a 4-player Sequence Finder room, tile details,
   leave dialogs and reconnect. Ensure no action or close control is obscured.
3. Play Chess with promotion, drag/tap alternatives, timers and finished replay.
4. Check enlarged text/browser zoom, keyboard focus and screen-reader labels.
5. Check voice opt-in/mute/leave with actual microphones on two devices.
6. Play longer sessions on an older/low-memory device; inspect responsiveness,
   battery/thermal impact and background/resume behaviour.

This pass's code changes are **frontend-only** and require no migration. The
workspace also contains separately pending work (including earlier Chess API
changes); any future release must reconcile an exact reviewed scope rather than
package the whole dirty working tree. **Not deployed.**
