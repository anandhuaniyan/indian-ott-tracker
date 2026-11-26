# Chess movement animation — local fix

18 October 2026. **Implemented and locally verified. DEPLOYED: NO.** No Docker command, production service change, migration, production data write, package change or unrelated game edit was performed for this task.

## Reproduction and exact root cause

The issue was not a universal failure of the premium SVGs. Current-source single white pawn taps and captures still produced intermediate frames. The frozen, previously released premium/history payload reproduced the actual failures with the same isolated engine fixtures:

- White e2–e4 tap: 7 intermediate frames; capture e4–d5: 7.
- Remote black e7–e5: 0 intermediate frames. MutationObserver records the **same keyed pawn element** removed and reinserted at e5.
- Castling e1–g1: 0 intermediate frames. The same king element is removed/reinserted at g1.
- Actual computer response: 0 intermediate frames. The existing server processes the human move and computer response before its broadcast. `continuousFrame` explicitly rejected move-count increments greater than one. A subsequent render could report `data-motion="travel"` after the positions had already jumped, which is why the earlier final-state-only assertion was insufficient.

The FEN-ordered `Object.entries(pieces)` list changes order as pieces move. Stable React keys preserve identity but do not prevent DOM relocation; those relocations interrupt the CSS-transition-based movement. This is distinct from remounting or a defect in the SVG shapes. No reduced-motion override was active in normal-play measurements. Evidence: `tmp/chess-movement-20261018/chromium-baseline.json` includes original-node identity, per-frame positions and DOM relocation records. The comparison serves the exact earlier payload locally, not the live website.

## Focused rendering repair

`ChessMotion` accepts only an unchanged event prefix followed by appended authoritative moves. It sequences the **artwork only**, at 220 ms per move, including player+AI events received in one reply. The board's legal squares, match state, clocks, multiplayer transport and actions remain authoritative and update immediately. There is no artificial submission delay or change to the server/AI.

Explicit Web Animations transform keyframes use the existing shared measured cell geometry and survive DOM reordering. King and rook receive simultaneous keyframes for either castling direction and either color. Moving art is above board markers; the layer is pointer-transparent. Captured artwork remains at its actual captured square for the first 65% of the move, then fades out. En-passant uses its distinct captured square. A promoting pawn travels first; the accepted promoted SVG appears on arrival. No bouncing, scale change, external assets, duplicate destination art or layout animation is introduced.

History navigation, reconnect, changed match/root, flipped orientation and geometry changes cancel stale presentation work and display the correct position. Unmount cancels animations/timers. Reduced-motion and the existing Motion effects switch snap to the latest accepted position; enabling reduced-motion during a queued sequence also cancels it. History never submits gameplay actions. Return to Live is retained. The twelve ivory/charcoal SVGs, Classic jade selector, rules, ratings and removed suggestion row are preserved. `ChessArt.jsx` SHA256 still matches the released source: `b618266fc14a52c651d425994d8f35eb53cd1c84b5408083950fd94dfaeea4fe`.

The UI/UX skill guided compositor-friendly positional continuity, non-blocking input, stable scale, restrained easing and reduced-motion cancellation.

## Actual validation

- Focused Chess tests: **84 passed, 0 failed**, six files; 15 new motion regressions cover explicit keyframes, batch sequencing, simultaneous castling, capture lifetime, en passant, promotion, discontinuity cancellation, reduced motion, mid-sequence preference changes and cleanup.
- Complete frontend suite: **1,115 passed, 0 failed**, 88 files, two workers. The initial concurrent run had 1,113 passes and one unrelated Pixel Studio five-second timeout. It was retained rather than hidden. Bounded reruns passed without changing that test or increasing its timeout.
- Production build: **PASS**, Vite 6.4.3, task-owned output `tmp/chess-movement-20261018/dist`. Existing react-router `use client` warnings and external-output-directory warning remain; no build error.
- Chromium and WebKit: **23 numerical intermediate-movement cases passed per engine**, zero uncaught page errors or HTTP 5xx in the final runs. Each receipt includes source, destination, frame timestamps/coordinates and final landing. Chromium recorded seven intermediate frames per case; WebKit recorded at least three. The new renderer uses Web Animations; CSS `transitionDuration: 0s` is therefore expected and is not the animation proof.
- Actual player tap, pointer drag/drop, keyboard Enter/arrows, two isolated human browsers for a remote opponent, and real Easy computer decision through the existing local transport were exercised. Capture, both king/rook castling directions for White/Black, en-passant, promotion and flipped orientation passed.
- Real-browser checks also preserve history read-only behavior, Previous/Return to Live, removed Move to/Cancel selection buttons, reduced motion, accurate landing after rotation during movement and no horizontal page overflow.
- Movement was measured at 320×844, 390×844, 430×932, 740×360, 768×1024 and 1440×900. Browser contexts are closed in `finally`; the task-owned fixture is closed after verification.

### QA limitations and retained failed attempts

All gameplay is synthetic, loopback-only, with SQLite/in-memory room fixtures and explicitly labelled display-only completion receipts. This does not recertify production rating persistence or AI strength. External origins are blocked. Browser checks record uncaught page errors and HTTP 5xx; this is not a comprehensive third-party console audit. Physical Android/iPhone/Safari and physical assistive technology were **not verified**.

The first fixture used an old port in its WebSocket allowlist and rejected local sockets; only the task-owned fixture was corrected. A preliminary WebKit promotion sample ended before its dialog interaction completed; the final sampler continues for 600 ms after the action, rather than measuring only a fixed interval after instrumentation. An initial responsive check used viewport coordinates and mistook a 20 px status-text reflow for an incorrect landing; final checks use shared board-relative coordinates and independently verify final piece/square alignment. An attempted baseline static interception disconnected its WebSocket; the final comparison instead serves the frozen payload through the normal isolated server. None of these corrections changed application code or weakened intermediate-frame assertions. The first WebKit partial receipt and initial full test result remain in the evidence directory.

## Files changed

- `frontend/src/games/Chess.jsx` — delegates artwork presentation; removes obsolete CSS-only movement/capture bookkeeping.
- `frontend/src/games/ChessMotion.jsx` — new display-only movement queue and explicit keyframes.
- `frontend/src/games/chess.css` — moving/capture layer order and restrained capture fade; removes obsolete capture styles.
- `frontend/src/games/ChessMotion.test.jsx` — focused regressions.
- `scripts/chess_movement_preview.py` — isolated test fixture, including real engine moves; not imported by production.
- `scripts/chess_movement_qa.cjs` — repeatable browser frame measurements, interactions, screenshots and recordings.
- `scripts/chess_movement_report.cjs` — validates receipts and records hashes/media evidence.
- `docs/chess-movement-20261018.md` — this report.

Generated evidence is under `tmp/chess-movement-20261018/`. Production deployment is a separate approval/task.

## Required status

```text
PREMIUM_GRAPHICS_PRESERVED: PASS
NORMAL_PLAYER_MOVE_ANIMATION: PASS
AI_MOVE_ANIMATION: PASS
REMOTE_MOVE_ANIMATION: PASS
CAPTURE_ANIMATION: PASS
CASTLING_KING_ANIMATION: PASS
CASTLING_ROOK_ANIMATION: PASS
EN_PASSANT: PASS
PROMOTION_ANIMATION: PASS
TAP: PASS
DRAG: PASS
KEYBOARD: PASS
INTERMEDIATE_FRAME_PROVEN: PASS
ANIMATION_DURATION: 220 ms per move
REDUCED_MOTION: PASS
PREVIOUS_NEXT_PRESERVED: PASS
RETURN_TO_LIVE_PRESERVED: PASS
MOVE_SUGGESTIONS_STILL_REMOVED: PASS
CHROMIUM: PASS
WEBKIT: PASS
DESKTOP: PASS
TABLET: PASS
MOBILE_PORTRAIT: PASS
MOBILE_LANDSCAPE: PASS
FRONTEND_TESTS: 1115 passed / 0 failed
BUILD: PASS
DEPLOYED: NO
```

## Screenshots and recording

- [320 px mobile](../tmp/chess-movement-20261018/chromium-320x844.png)
- [Desktop/WebKit](../tmp/chess-movement-20261018/webkit-1440x900.png)
- [Before](../tmp/chess-movement-20261018/chromium-before.png), [midpoint](../tmp/chess-movement-20261018/chromium-midpoint.png), [after](../tmp/chess-movement-20261018/chromium-after.png). The supplementary midpoint screenshot pauses an actual animation for capture; the numerical intermediate-frame tests run at normal speed without pausing or extending the 220 ms move.
- [Chromium gameplay recording](../tmp/chess-movement-20261018/chromium-gameplay.webm)
- [WebKit gameplay recording](../tmp/chess-movement-20261018/webkit-gameplay.webm)
