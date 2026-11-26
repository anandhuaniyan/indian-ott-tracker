# Chess upgrade and 25-game alignment audit — local only

## Scope

This pass improves Chess and audits the current 25-game catalogue. It does not
redesign every game or establish a universal 10/10 rating. Existing dirty work,
routes, game keys, art, animations, scoring contracts, clocks, SEO and production
configuration are preserved. No Docker commands, deployment, migrations,
production scores, notifications or production database writes were performed.

## Player-facing changes

- Computer levels now use positional evaluation (development, centralisation,
  pawn structure, bishop pairs, rook files and endgame king activity), ordered
  alpha-beta search, limited tactical continuation and iterative deepening.
  Both node and wall-clock budgets bound work; incomplete passes cannot replace
  the best completed pass. Legal fallback remains available on budget exhaustion.
- Finished matches have starting/previous/next/final controls and a move slider.
  Replay reconstructs authoritative move events, including castling, en passant,
  captures and underpromotion. It is display-only, not engine analysis.
- Tap-to-move remains available alongside pointer dragging. A cancelled/illegal
  drop cannot submit a move. Larger destination buttons supplement dense mobile
  board squares, and keyboard navigation remains intact.
- Classic jade, walnut and slate board finishes retain the original piece art
  and movement animations. Square corners/minimum sizes are scoped explicitly.
- Captured-piece summaries explain material accounting without pretending it is
  a position evaluation. A collapsible companion explains controls and principles.
- Finished Chess review remains interactive inside RoomGame; all other games
  retain the existing finished/disconnected fieldset guards. Chess actions still
  require a playing state and authoritative server validation.

UI/UX Pro Max and UI Styling informed tap alternatives, responsive containment,
44px primary controls and accessible, reduced-motion-preserving interactions.

## Changed implementation files

- `app/core/games/chess_game.py`
- `app/core/games/chess_search.py` (new)
- `frontend/src/games/Chess.jsx`
- `frontend/src/games/ChessReview.jsx` (new)
- `frontend/src/games/chess.css`
- `frontend/src/games/RoomGame.jsx`
- `frontend/src/games/Chess.test.jsx`
- `frontend/src/games/ChessReview.test.jsx` (new)
- `tests/test_chess_search.py` (new)
- Task-only helpers: `scripts/chess_advanced_preview.py`,
  `scripts/chess_advanced_browser.cjs`, `scripts/chess_advanced_touch.cjs`.
- This report. No other implementation files were edited in this pass.

## Actual test results

- Backend relevant suite: **152 passed**, 24 existing deprecation warnings.
  Includes games, multiplayer, sharing/voice, Sequence Finder, Chess rules,
  results and new search coverage. Explicit SQLite/local-unreachable Redis
  settings keep the run isolated. Earlier sandbox runs had temporary-directory
  permission errors and a stalled collection; they are not counted as passes.
- Frontend game suite: **761 passed across 45 files**, bounded to two workers.
  A prior highly concurrent run timed out in existing PixelStudio coverage;
  the bounded rerun passed without changing that test or its assertions.
- Final Vite production build: **PASS**, 175 modules. Existing React Router
  `use client` bundler warnings remain; build output stays under task-owned tmp.
- Browser production-build audit: 12 viewports per phase, **612 layout checks**.
  Portrait: 320/360/375/390/412/430; landscape: 667×375, 740×360,
  812×375, 915×412; tablet: 768×1024; desktop: 1440×900.
  Exact per-game/phase results are in `tmp/chess-advanced-20261013/browser/audit.json`;
  exact 25-game catalogue is in that directory's `registry.json`.
  Entry and active layouts were checked for all games; original four room games
  used six-seat computer fixtures; Chess used an unrated human/computer fixture;
  Sequence Finder used solo mode. These are not exhaustive checks of every
  edition, CineGuess mode, dialog, human multiplayer/voice or complete playthrough.
  The final fresh run had **0 layout failures, 0 HTTP error responses and 0 page
  exceptions**. Remaining console failures were precisely externally blocked
  font/poster requests under the loopback-only harness policy, retained in evidence.
- Chess browser assertions cover mouse drag, legal destination taps, finished
  replay and exact piece/square geometry after flipping/resizing at 320, 390,
  430, 740×360 and desktop.
- Dedicated touch pass: **6 checks passed**, zero page exceptions or HTTP errors.
  Chromium touch events exercise a genuine emulated one-finger drag, touchCancel,
  tap afterward, reconnect, rotation/resize and actual RoomGame finished replay.
  Results/screenshots/recordings: `tmp/chess-advanced-20261013/touch/`.

## QA limitations and investigated failures

External network requests were deliberately blocked by the local harness. The
Google Fonts and TMDB poster failure messages are retained, not silently discarded; layout was
tested with fallback fonts. Earlier repeated runs consumed local session-rate
buckets and returned three HTTP 429 responses. A fresh task-owned server clears
that memory; production rate limits were not altered.

The first fixture's background clock/results session factory targeted a second
empty SQLite engine, producing `no such table: chess_results` in server logs.
The task-only wrapper now binds `connection.SessionLocal` to the HTTP fixture's
same database. This was a fixture defect, not a schema/migration change. Touch
checks were repeated after that correction. An initial touch harness also sampled
coordinates while scrolling between squares; stable board sampling fixed it.
All task-created browser contexts were closed, and the task-owned loopback QA
server was stopped after verification. No production service was stopped.

## Remaining verification / release scope

Physical Android, iPhone, Safari, real microphone/audio and prolonged concurrent
room performance are **UNVERIFIED**. Before release, play timed computer and human
matches on those devices, rotate while moving, cancel a drag, promote, reconnect,
review offline and verify scrolling outside the board. Verify voice separately.

This is a casual in-process AI, not Stockfish or certified Elo. There is no
engine-evaluation graph, best-move hint system or automated move-quality grading.
The upgraded frontend expects the new API `root_fen` field for nonstandard replay
roots; normal-start existing rooms have a standard-start fallback.

Required future release scope is **API + frontend**, no new dependency or schema
migration. A clean scoped candidate must be reconciled against current production;
do not package the whole unrelated dirty working tree or this local QA bundle.
No production release is authorized by this report.
