# Chess premium Phase 1 — local implementation review

LOCAL ONLY. No production access, deployment, Docker command, migration or
database change is required or authorized. Existing unrelated work is preserved.

## Phase A audit (before changes)

The following matrix is a development report, not a standalone dashboard.
EXISTS means source support, not physical-device certification.

| Feature | Initial state | Evidence / intended safe refinement |
|---|---|---|
| Piece movement | EXISTS | ChessMotion 220ms WAAPI; keep source/destination identity |
| Captures | EXISTS | Captured art retained during 220ms travel |
| Check feedback | EXISTS | King-square danger marker and status text |
| Checkmate presentation | NEEDS_POLISH | Result reasons/winner exist; add review entry |
| Castling | EXISTS | King and rook animate together |
| Promotion | EXISTS | Vector chooser, explicit authoritative promotion |
| En passant | EXISTS | Authoritative captured square in replay and animation |
| Board coordinates | NEEDS_POLISH | 64 small labels; refine to traditional edge coordinates |
| Board orientation | EXISTS | Defaults to local color |
| Flip board | NEEDS_POLISH | Exists; cancel gesture/selection when flipping |
| Move history | PARTIAL | Previous/Next exist; list is not interactive |
| Captured pieces | EXISTS | Expandable vector summary; add compact player strips |
| Material advantage | PARTIAL | Captured value only; add displayed-position balance including promotion |
| Timers | EXISTS | Server clock with local elapsed interpolation and low-time state |
| Player identity | NEEDS_POLISH | Both above board; split opponent/top and local/bottom |
| Ratings | EXISTS | Authoritative result/profile; do not fabricate live rating |
| AI difficulty | EXISTS | Easy/Normal/Hard server AI |
| Multiplayer | EXISTS | Server-validated protocol unchanged |
| Reconnect | NEEDS_POLISH | Reconnect control exists; preserve local history interaction offline |
| Draw handling | EXISTS | OFFER/ACCEPT/DECLINE/CLAIM_DRAW supported on server |
| Resignation | EXISTS | Confirmation and server RESIGN action |
| Rematch | EXISTS | Host REMATCH supported in ConnectionManager; keep existing Play again |
| Post-game review | PARTIAL | Finished history supported; add clear Review game entry |
| Move notation | PARTIAL | Authoritative SAN exists; group White/Black and make selectable |
| Sounds | PARTIAL | Generic optional cue; add distinct original Chess cues and persisted opt-in |
| Haptics capability | MISSING | No requirement to add; defer unsupported cross-platform haptics |
| Board themes | EXISTS | Classic Jade, walnut, slate; preserve |
| Piece themes | PARTIAL | One premium ivory/charcoal SVG set; preserve, no theme proliferation |
| Fullscreen | EXISTS | Focus table with exit/unavailable handling; refine board priorities |
| Mobile landscape | NEEDS_POLISH | Existing responsive rules; verify new panels and sidebar |
| Accessibility | EXISTS | Roving board focus, native dialogs and descriptions; extend notation semantics |
| Reduced motion | EXISTS | System preference and effects toggle cancel movement |
| Keyboard play | EXISTS | Native Enter/Space plus arrow navigation/Escape |
| Loading/reconnect states | EXISTS | Connecting/error/retry and status descriptions |
| Network-disconnect UX | NEEDS_POLISH | Guard mutations without disabling local viewer |
| Game result presentation | EXISTS | Authoritative reasons and rating records; avoid synthetic changes |

No move-suggestion row, replacement suggested-move list, engine evaluation,
new rating rules, new backend protocol, voice, tournament or remote asset is added.

## Implemented Phase 1

- Preserved the existing premium ivory/charcoal artwork and 220ms movement
  engine. Selection lifts the piece slightly, dragging retains its raised ghost,
  and a restrained 100ms SVG-only settle follows arrival. Capture fade, king/rook
  castling, promotion-in-transit and reduced-motion cancellation remain intact.
- Refined Classic Jade framing, edge coordinates, destination/capture markers,
  last-move and selected-square presentation. Walnut/slate remain selectable.
- Opponent/top and local/bottom player panels show real names, colors, clocks,
  reported connection state, captured vector pieces and position material.
  Ratings are shown only if actually supplied; no avatar, Elo or delta is invented.
- Material is calculated from the displayed position (1/3/3/5/9), including
  promotions; it is explicitly NOT an engine evaluation. Historical views update
  the material/capture display without changing the live clock or game state.
- The grouped White/Black SAN list uses authoritative recorded notation. Move
  buttons call the EXISTING viewMove path, with aria-current selection synchronized
  to Previous/Next/Return to Live. A black-to-move custom root is numbered correctly.
- Added Review game after completion. Existing result reasons, authoritative
  rating presentation, host rematch, draw/resign/claim handling remain unchanged.
- Added original, short Web Audio cues for move/capture/check/castling/promotion/
  start/checkmate/end, with a versioned device-local preference. A saved preference
  does not create or start an AudioContext until a new user gesture. Unavailable
  devices get a bounded timeout and readable fallback; no autoplay or downloads.
- Read-only Chess controls remain usable during disconnect; mutations still
  require connected PLAYING state and legal server moves. Other games retain
  their previous fieldset behavior.
- Phone and tablet portrait use a board-first column; desktop and short landscape
  retain side information. Rating rules are collapsible. Native focus/fullscreen
  and its unavailable handling remain; fullscreen has an explicit exit control.

Backend audit found OFFER_DRAW/ACCEPT_DRAW/DECLINE_DRAW/CLAIM_DRAW in
app/core/games/chess_game.py and host REMATCH in app/core/multiplayer.py. No
frontend-only multiplayer protocol or backend feature was invented or changed.

## Actual final validation

- Targeted Chess: **103 passed, 0 failed**, 9 files (5.16s).
- Complete frontend: **1,180 passed, 0 failed**, 94 files (48.16s).
  The user's 1,115-test baseline is historical; this is the actual current suite.
- Production Vite build: **PASS**, 1.18s, output only under
  tmp/chess-ultimate-20261020/dist. No image build or deployment occurred.
- Chromium premium browser suite: **PASS**. WebKit premium browser suite: **PASS**.
  Final receipts contain eight viewport checks plus sound, promotion, post-game
  review, actual fixture-forced disconnect/reconnect and fullscreen enter/exit.
- Both engines checked 360×800, 390×844, 412×915, 667×375, 740×360, 915×412,
  768×1024 and 1440×1000. Tapping, flip, notation/history selection, primary
  control targets, alignment and no horizontal page overflow passed, including
  opening the rating explanation. Mobile promotion chooser remained in viewport.
- Existing movement suite run unchanged through a task-only origin/output/font
  fixture adapter: **23 movement scenarios per engine**, all passed. Chromium
  had at least **7 measured intermediate frames per case**; WebKit at least **3**.
  Player tap/drag/keyboard, AI, remote opponent, capture, both castling pieces and
  sides, en passant, promotion, flipped orientation and responsive frames passed.
  Reduced motion, read-only history, Return to Live and rotation-during-motion
  assertions in that suite also passed. CSS transitionDuration=0s in receipts is
  expected: movement uses explicit 220ms WAAPI keyframes, not CSS transitions.
- Existing unit regression tests were preserved unedited, including ChessMotion,
  ChessHistory, ChessReview, ChessArt and chessPresentation. New focused tests
  cover notation selection, material/promotions, panels, flip-then-first-pointer
  click, Chess sound preference, no autoplay, unavailable audio and reconnect UI.
- Final Chromium/WebKit premium receipts: **0 unexpected console/page errors,
  0 HTTP5xx**. No errors were filtered out of those assertions.

Commands (local, not deployment commands): node frontend/node_modules/vitest/
vitest.mjs run --maxWorkers=2; node frontend/node_modules/vite/bin/vite.js build
--outDir ../tmp/chess-ultimate-20261020/dist (run from frontend); node
scripts/chess_ultimate_qa.cjs chromium/webkit; node
scripts/chess_ultimate_movement.cjs chromium/webkit. The targeted command names
all nine Chess test files explicitly. Logs/JSON receipts are in the output folder.

## Investigated failures, not suppressed

1. The first sandboxed test run had temporary-file ENOENT errors; using the
   task-owned TEMP/TMP directory resolved them. One new audio test also needed
   the jsdom environment required by the shared setup file. Final reruns pass.
2. Windows sandbox restrictions prevented the first browser/fixture launch.
   Subsequent QA used approved local processes outside that restriction, never
   production services. Browsers/contexts close in finally; concurrency bounded.
3. The old fixture returned an unexpected login HTTP503: current auth now needs
   a session store and the fixture intentionally has no Redis service. The new
   task-owned preview injects a TTL-aware in-memory store ONLY in its disposable
   process, preserving signed cookies and real user dependencies. No application
   authentication code, Redis or existing fixture was altered. No 5xx is ignored.
4. The fixture initially aborted the pre-existing site-wide Google font CSS,
   producing artificial resource errors. It now explicitly supplies an empty
   CSS response ONLY for that known font endpoint; screenshots use fallback
   fonts. Every other unexpected external request remains blocked; console/page
   errors and HTTP5xx still fail. This is not a production font change.
5. Browser checks exposed an introduced flip-then-tap suppression bug; fixed and
   covered by a first-real-pointer-click regression test. Native fullscreen entry/
   exit and promotion completion required state/event-driven assertions instead
   of premature fixed-delay checks. Intermediate-motion assertions remain intact.
6. WebKit's headless audio device did not finish activation. Bounded failure and
   an explicit sound-unavailable state were implemented and verified. Chromium
   opt-in/persistence passed; no audible physical-device result is claimed.

## Visual review and evidence

Desktop, tablet, portrait, landscape and promotion screenshots were opened and
visually inspected. Tablet initially had an undersized board due to the sidebar;
the final portrait layout gives the board a full column. Small landscape remains
compact, with ordinary vertical scrolling; no whole-page horizontal overflow.
The first promotion capture caught its opening fade; final screenshots wait for
the native dialog's animation completion, and show opaque/readable choices.

- [Desktop](../tmp/chess-ultimate-20261020/webkit-premium-1440x1000.png)
- [Tablet](../tmp/chess-ultimate-20261020/webkit-premium-768x1024.png)
- [Phone 360px](../tmp/chess-ultimate-20261020/chromium-premium-360x800.png)
- [Phone 390px](../tmp/chess-ultimate-20261020/webkit-premium-390x844.png)
- [Phone 412px](../tmp/chess-ultimate-20261020/webkit-premium-412x915.png)
- [Landscape](../tmp/chess-ultimate-20261020/webkit-premium-667x375.png)
- [Promotion chooser](../tmp/chess-ultimate-20261020/webkit-premium-promotion.png)
- [Movement midpoint](../tmp/chess-ultimate-20261020/webkit-midpoint.png)
- Other sizes, result screenshots and task-owned videos are in the same folder.

## Required result fields

```text
PREMIUM_BOARD: PASS
PREMIUM_PIECES_PRESERVED: PASS
220MS_MOVEMENT: PASS
CAPTURE_FEEDBACK: PASS
CHECK_FEEDBACK: PASS
CHECKMATE_PRESENTATION: PASS
PLAYER_PANELS: PASS
TIMERS: PASS
FLIP_BOARD: PASS
CAPTURED_PIECES: PASS
MATERIAL_ADVANTAGE: PASS
MOVE_LIST: PASS
MOVE_LIST_HISTORY_SYNC: PASS
PREVIOUS_NEXT: PASS
RETURN_TO_LIVE: PASS
SOUND_SYSTEM: PASS (implementation/Chromium opt-in; WebKit unavailable-device fallback)
PROMOTION_UI: PASS
GAME_END_UI: PASS
POST_GAME_REVIEW: PASS
FULLSCREEN: PASS (automated enter/exit on both engines)
AI: PASS (isolated fixture)
MULTIPLAYER: PASS (isolated two-context movement and reconnect)
KEYBOARD: PASS
REDUCED_MOTION: PASS
CHROMIUM: PASS
WEBKIT: PASS
DESKTOP: PASS
TABLET: PASS
MOBILE_PORTRAIT: PASS
MOBILE_LANDSCAPE: PASS
FRONTEND_TESTS: 1180 passed / 0 failed
BUILD: PASS
UNRELATED_CHANGES: NONE by this task; existing dirty work preserved
DEPLOYED: NO
```

PASS refers to the enumerated local automated/source checks, not physical-device,
live-production multiplayer, network durability, real rating-write or exhaustive
WCAG certification. Native Android/iPhone audio, touch ergonomics, Safari-specific
behavior and manual screen-reader sign-off remain **unverified**. Browser WebKit
is not an iPhone Safari sign-off. Haptics is intentionally deferred.

## Files changed by this task

Existing frontend files: frontend/src/games/Chess.jsx, ChessMotion.jsx, chess.css,
RoomGame.jsx. RoomGame changes are narrowly Chess-gated: sound, explanatory copy
and leaving the read-only viewer enabled during reconnect; other game behavior
is retained and the entire frontend test suite passes.

New frontend files: frontend/src/games/ChessPremium.jsx, ChessPremium.test.jsx,
ChessRoomPremium.test.jsx, chessAudio.js, chessAudio.test.js.

New task tooling: scripts/chess_ultimate_preview.py, chess_ultimate_qa.cjs,
chess_ultimate_movement.cjs; this report; local logs, source hashes, dist,
screenshots, recordings and receipts under tmp/chess-ultimate-20261020.

No existing Chess tests, premium art, ChessReview implementation, backend rules,
ratings, authentication source, other game source, SEO or production configuration
were edited by this task. No repository-wide cleanup or unrelated-session inquiry.

## Deferred Phase 2 / physical checks

- Physical Android Chrome/iPhone Safari: tap/drag/promotion, rotation during moves,
  zoomed text, browser-bar/safe-area behavior, audible cues and focus/fullscreen
  restrictions. Test saved preference with a fresh gesture after reload.
- Manual screen reader: square labels, move-list selection, promotion focus,
  reconnect and result announcements; no comprehensive AT certification claimed.
- Optional additional piece sets and capability-aware haptics need separate
  scope/qualification; the existing premium set is deliberately retained.
- Engine analysis/opening databases/tournaments/spectators/achievements and new
  infrastructure are deferred, not partially implemented. No speculative protocol.
- Existing host rematch, draw/resign and authoritative results remain; this pass
  does not claim a new production backend or live rating-durability test.

Assessment: a meaningful, verified core presentation/review upgrade, not an
unsupported “10/10” or universal-device sign-off. Stop after local review.
