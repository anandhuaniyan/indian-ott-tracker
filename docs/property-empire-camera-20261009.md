# Property Empire board camera — local implementation

Completed locally. NOT deployed. Physical Android/iPhone sign-off remains outstanding. The referenced screenshots/video were not attached to this turn; implementation follows the written interaction requirements and preserves OTTTracker artwork, rather than copying another game's branding.

## Implemented

- Default complete-square Fit board, measured against its container and the current visual viewport width/height. Portrait controls sit above the board; compact phone landscape puts camera controls beside the board and the action desk in a separate column.
- Touch pinch, zoom buttons, pointer-centered Ctrl+wheel, keyboard zoom/pan/Home reset, and single-pointer pan buttons. Zoom limits: 100–400% relative to fit. Page/browser zoom outside the board is unchanged.
- One-finger dragging when zoomed, with a seven-pixel movement threshold. A pinch/drag/cancelled gesture suppresses its generated click; the next intentional tap works normally. Pan bounds keep the board covering the camera viewport; no offscreen-lost board.
- One `translate(...) scale(...)` transform around a fixed 780×780 board. Tiles, tokens, buildings, highlights, artwork and original movement animation share those coordinates. FittedBoard remains unchanged for other games.
- Full Indian-name detail dialogs on tile taps on mobile AND desktop, outside the transformed board. Purchase/auction/game actions remain separate. Player summaries and action controls stay outside the camera; dice and turn status are additionally repeated outside it.
- Optional Follow token starts off. It follows the actual travelling-token layer while a move animates, settles within a visibility margin, pauses during tile-detail reading, and suspends after manual camera input. Resume follow is explicit. Reduced motion disables smooth camera settling.
- Optional Fullscreen targets the existing complete game root, retaining dialogs and action controls. ResizeObserver, window resize and visualViewport resize remeasure fit; rotation rescales/clamps the existing camera without touching game state. Cancelled pointers and obsolete captures are cleared safely.

## Actual verification

- Frontend full run: **46 test files / 585 tests passed**, using `vitest run --maxWorkers=2` against the staged deployed-mobile baseline plus the preceding Indian-label changes and this scoped camera implementation.
- Backend: **111 passed**, 24 existing framework/deprecation warnings: `pytest tests/test_property_indian_names.py tests/test_games.py tests/test_multiplayer_upgrade.py -q`.
- Production Vite build: **passed**, 122 modules; existing React Router `use client` bundling warnings only. Built from the staging directory to retain its baseline build configuration, not unrelated working-tree changes.
- Strict camera browser suite: **8/8 passed** at 320×844, 390×844, 430×900, 667×375, 740×360, 812×375, 915×412 and native-pointer desktop 1440×900.
- Seven phone layouts used **two simultaneous CDP touch contacts**, continuous pinch with midpoint coordinate assertions, one-finger pan, tap-after-pan, touch cancellation and recovery. This is actual browser multi-touch input, not mocked handler calls or screenshots alone; it is NOT physical-device testing.
- Every layout checked all 40 tile targets, square fit, no horizontal page overflow, pan constraints, 400% limit, Fit/reset, opt-in follow/manual suspension/resume, readable full-name details outside the transform, rotation during an actual token movement, reconnect, outside-board page scrolling and reduced-motion operation. Zoomed detail taps were browser-hit-tested at a visible tile, not programmatically invoked game actions.
- Desktop pointer/button controls and fullscreen exit passed. Pointer-centered Ctrl+wheel and keyboard alternatives additionally have regression tests. Camera gesture checks assert that no gameplay actions are sent and that panning does not select a tile.
- Existing strict multiplayer touch suite: **Property Empire passed**, including genuine isolated invite/join/start/broadcast, purchases, dialogs, camera pan/reset, six portrait widths, landscape/tablet/desktop resize, Normal quick-computer game and six-player Easy/Normal/Hard layouts/actions/reconnect. No production accounts, scores, database or notifications were used.
- Final camera and multiplayer reports contain **zero console errors, page errors or unexpected HTTP 5xx**.

## Issues found during implementation

Real multi-touch exposed implicit child-tile pointer-capture loss interrupting the first pinch. The camera now ignores capture-loss events belonging to a child; a focused regression and continuous browser pinch checks pass. A prior desktop-only ownership-artwork test was updated to close the newly required detail dialog before checking board focus.

One earlier complete camera run captured Chromium `net::ERR_NO_BUFFER_SPACE` after its interaction checks. It was retained as `camera-results-buffer-failure.json`, not filtered out. No application code was changed to suppress it. The final run used one paced active HTTP request (100ms between starts), real HTTP statuses, no retries, browser-native room sockets, and explicit response/CDP/request/context disposal. The unchanged application passed the clean full repeat. Only the task-owned loopback fixture was stopped afterward; original production services and the pre-existing 8018 fixture were left alone.

## Changed files for this camera task

- `frontend/src/games/BoardCamera.jsx` — camera math, gestures, measurement, follow and fullscreen controls.
- `frontend/src/games/board-camera.css` — camera viewport, 44px controls and compact landscape layout.
- `frontend/src/games/BoardCamera.test.jsx` — camera limits, midpoint/pointer anchoring, tap suppression, cancellation, capture-loss, keyboard and follow regressions.
- `frontend/src/games/PropertyEmpire.jsx` — replace its FittedBoard wrapper with BoardCamera; external dice/status; full-name details on every tile tap.
- `frontend/src/games/multiplayer.test.jsx` — close the newly opened details before ownership/focus assertions.
- `scripts/property_camera_qa.cjs` — local production-build touch checks, recording and serialized QA transport.
- `scripts/games_mobile_touch.cjs` — exercise the new camera when present, retaining compatibility with the previous Enlarge board implementation.
- This report.

No backend, stable tile index, saved-room format, rule, price, rent, AI, score logic, artwork asset or SEO/nginx file changed for the camera. Nginx remains SHA256 `f5a77bddf6a89dff2f31cc224d55385ae10a668b032982e20989dd6bf4e58dc4`.

## Evidence and release scope

All evidence is in `tmp/property-camera-20261009/evidence`:

- `camera-results.json` — final strict 8-layout run.
- `multiplayer-results.json` — final isolated multiplayer/computer/six-seat run.
- `property-camera-demo.webm` — overview → two-contact zoom → one-finger pan → full-name tile details → Fit board, followed by the additional QA interactions.
- `01-overview-390.png`, `02-zoom-390.png`, `03-pan-390.png`, `04-details-390.png`, `05-fit-390.png`.
- `camera-{320x844,390x844,430x900,667x375,740x360,812x375,915x412,1440x900}.png` — final layout screenshots.

The camera alone is **frontend-only**: PropertyEmpire.jsx, BoardCamera.jsx and board-camera.css, rebuilt with the current production baseline. Staged production output: `tmp/property-camera-20261009/stage-frontend/dist`. No new image/assets or migration are needed. If releasing the preceding, still-local Indian-name change together, that combined release also needs `app/core/games/property_empire.py` in the API; see the Indian-label report. Do not ship the unrelated dirty working tree or replace newer production/SEO files. No Docker image or deployment was performed for this task.

## Production deployment update

The combined API/frontend candidate was deployed after the user-authorized non-destructive Docker runtime repair. See [the final production release report](property-empire-production-release-20261009.md) for exact image IDs, rollback, recovery changes, public checks, and fresh isolated camera/multiplayer verification using deployed files. Physical-device and Safari sign-off remains outstanding.

## Outstanding physical-device checks

On Android Chrome and iPhone Safari, check portrait and landscape, expanding/collapsing browser bars, two-finger pinch at edges, one-finger pan, lifting one finger during a pinch, cancellation by system navigation, intentional tap after dragging, full long-name details, Fit/reset and Follow/resume during dice movement. Verify page scrolling outside the board, safe areas, supported fullscreen entry/exit and a network interruption/reconnect. Also check browser text enlargement and platform accessibility tools. Safari/WebKit and physical touch hardware have NOT been signed off by this Chromium/Edge QA run.

The UI/UX skill guided scoped gestures, explicit alternatives to dragging, touch targets, dialog separation, reduced-motion handling and landscape content priority; the existing visual design was retained.
