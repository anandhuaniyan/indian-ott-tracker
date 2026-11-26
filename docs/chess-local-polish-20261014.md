# Chess local polish — 14 October 2026

## Outcome

Local implementation and final Chromium/WebKit validation PASS. No Docker command, production request, production precheck/release script, production mutation, migration or deployment in this task. The production/API/Instagram owner remains separate. The validated stylesheet-order repair and candidate payload remain byte-identical; no release artifact is rebuilt or re-tagged.

## Improvements

- Board, ghost and capture art now share measured fractional cell coordinates. WebKit exposed percentage-transform rounding drift after resize; the measured geometry fixes it without changing the authoritative FEN or touch targets.
- Original piece SVGs and stable per-piece identities retained through custom roots, captures, castling, en passant and promotion. Single new server moves travel visibly; reconnect jumps, changed histories, geometry/orientation changes and replay are immediate. No browser-side move prediction or delayed state update.
- Clamped drag preview tracks the pointer, while the source remains visible and muted. Illegal drops, cancellation and rotation during dragging submit no action; normal page scrolling outside owned pieces remains available. Large destination buttons and keyboard control remain.
- Clear server-driven move/check/result/reconnect banner; readable running/low clocks; player highlights do not change border geometry. Landscape clocks sit beside the square board. Captured-piece summaries use the existing original artwork with text alternatives and the material-value disclaimer.
- Chess profile loading stops its request chain after cancellation; expected aborts do not become stale UI errors. Genuine non-aborted failures still display an error. No rating/scoring/statistics contract changes.

## Exact result fields

CHESS_LOCAL_UPGRADE: PASS

PRODUCTION_MODIFIED: NO

PRODUCTION_DEPLOYED: NO

PRODUCTION_CONTAINERS_RESTARTED: 0

FILES_CHANGED: ["frontend/src/games/Chess.jsx","frontend/src/games/ChessReview.jsx","frontend/src/games/chess.css","frontend/src/games/Chess.test.jsx","frontend/src/games/chessPresentation.js","frontend/src/games/chessPresentation.test.js","scripts/chess_polish_preview.py","scripts/chess_polish_browser.cjs","scripts/chess_polish_resize.cjs","scripts/chess_polish_pointer_probe.cjs","scripts/chess_polish_finalize.cjs","docs/chess-local-polish-20261014.md"]

CHESS_RULES_CHANGED: NO

MULTIPLAYER_PROTOCOL_CHANGED: NO

DATABASE_CHANGED: NO (production/schema); task-owned disposable SQLite fixtures only

MIGRATION_ADDED: NO

CHESS_TESTS: PASS: 35 frontend + 38 backend

MULTIPLAYER_TESTS: PASS: 47 backend sharing/voice/multiplayer; existing frontend room/voice coverage included in full suite

FRONTEND_TESTS: PASS: 789 tests / 47 files; bounded maxWorkers=2

BACKEND_RELEVANT_SUITE: 152 passed; 24 existing deprecation warnings

BUILD: PASS: Vite 6.4.3, 178 modules; isolated QA config; output tmp/chess-local-polish-20261014/verified-dist

CHROMIUM_320: PASS

CHROMIUM_390: PASS

CHROMIUM_430: PASS

CHROMIUM_740X360: PASS

CHROMIUM_1440X900: PASS

WEBKIT_320: PASS

WEBKIT_390: PASS

WEBKIT_430: PASS

WEBKIT_740X360: PASS

WEBKIT_1440X900: PASS

HORIZONTAL_SCROLL: NO

CLIPPING_FOUND: NONE in final Chess checks

ALL_25_GAMES_PRESERVED: YES — exact prior local registry keys preserved, all-game unit suite passes

SEQUENCE_FINDER_PRESERVED: YES

KNOWN_BASELINE_WEBKIT_DEFECT: PRESERVED in unchanged held release payload; not applicable to Chess edition labels; no live re-audit

SAFE_FOR_FURTHER_LOCAL_QA: YES

SAFE_TO_DEPLOY: NO

PHYSICAL_DEVICE_SIGNOFF: UNVERIFIED

STYLE_REPAIR_PAYLOAD_UNCHANGED: YES

## Actual validation and boundaries

Final browser runs use WebKit26.5 revision2336 / Edge155.0.4283.45 at device scale factor1. Each engine checks five requested widths in active play, promotion and resignation dialogs, plus checkmate/stalemate:17 layout checks. Extra six viewport checks cover both flips, 390x650 browser-bar resizing, 740x360 visible clocks and nonoverlapping controls; keyboard Enter performs an actual legal move. Final Chromium22 / WebKit21 interaction checks include actual transform transitions, correct coordinates, off-board drag, resize cancellation, reconnect/reload, captures, castling, en passant, underpromotion, server timeout, two authenticated synthetic human contexts agreeing a draw, Hard-AI reply and reduced motion. Chromium additionally uses actual CDP touchStart/touchMove/touchCancel emulation. WebKit uses real taps and mouse/pointer dragging; no claim of genuine physical WebKit touch drag. No final page exceptions or HTTP error responses. Fonts are deliberately blocked by the loopback-only policy and the blocked request records are retained; font fallback is the tested condition. Primary buttons meet44px; dense board squares are at least24px with 44px destination-button alternatives. Browser contexts close in finally; the local server is stopped after checks. This does not exhaust every device, browser, timed-match duration or voice/audio condition.

The final 789-test game suite passes in18.66s. An earlier run had785 passes and1 CineGuess failure from its randomized film tagline containing “cinema” and matching the existing broad single-element query at CineGuess.test.jsx:170. No CineGuess/test edits or retry filtering were made; this unrelated flaky assertion remains a separate limitation. Backend152 tests pass in6.94s with isolated SQLite / unreachable Redis and fake stores;38 Chess and47 multiplayer/sharing/voice tests are included. No AI or backend code was changed.

## Retained failed attempts (not hidden)

Initial WebKit misalignment is retained in webkit-final/results.json; subsequent geometry fix passes. Immediate WebKit ghost sampling returned0 before React committed; pointer-event traces in webkit-pointer-probe*.json prove events and rendered preview, and the harness now waits for the preview. Earlier WebKit runs retained cancelled profile/history/leaderboard request errors; Chess abort guards now have dedicated regressions, and the final error gate remains strict. Initial reduced-motion helper used the wrong API (context instead of page) and is retained in chromium/results.json. Windows Proactor callback resets during deliberate local navigation were observed; the QA fixture now selects SelectorEventLoop explicitly (policy alone was insufficient in installed Uvicorn). No application transport change or error suppression. Final fixture error logs are empty; known FastAPI/React Router deprecation/bundler warnings remain.

## Physical-device checklist — outstanding

On Android Chrome and iPhone Safari, use an isolated QA deployment/accounts, not production score tests. Check portrait and landscape board/clock readability; drag/tap/keyboard where available; drag outside the board then cancel and tap again; rotate during a move and a drag; collapse/expand browser bars; choose all four promotions; test reconnect and clock continuity; resign and agree a draw; inspect finished replay; enable reduced motion. Verify microphone opt-in, mute/unmute, incoming audio and leave cleanup separately with two physical devices. Record OS/browser/device, viewport, steps and results. Android/iPhone/Safari/audio sign-off is UNVERIFIED until those checks are performed.

## Release boundary

This build is a LOCAL QA output from the current working tree, not a reconciled production candidate. No production identity investigation or baseline change. Future deployment needs its own authority, scope reconciliation and safety gates from the production owner. SAFE_TO_DEPLOY remains NO. UI/UX Pro Max informed motion continuity, text feedback, coordinate accuracy, touch alternatives and responsive clock placement without broadening the task beyond Chess.
