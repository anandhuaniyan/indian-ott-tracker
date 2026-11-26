# Chess move-action row removal — local verification

18 October 2026. DEPLOYED: NO. Frontend/UI only; no production connections or mutations.

## Change

Removed the complete selected-piece `chess-destinations` element: square heading, every `Move to <square>` button, and `Cancel selection`. Removed its dedicated CSS rule and dead selector references from the shared control-layout selector list. No replacement list or spacer was added. Selecting a piece leaves the chess layout at the same document Y position.

Board square click, pointer drag, keyboard handlers, legal-target indicators/accessible labels, live selection status, promotion dialogs, Classic jade selector and all other Chess functionality were left intact. Escape and tapping the selected piece still clear selection. The UI/UX skill guided retaining keyboard/drag alternatives and accessible board labels rather than removing functionality with the button row.

## Files changed

- frontend/src/games/Chess.jsx — remove row only.
- frontend/src/games/chess.css — remove dead row styling.
- frontend/src/games/control-layout.css — remove dead Chess selector; other games' selectors unchanged.
- frontend/src/games/Chess.test.jsx — replace destination-button regression with direct board movement and absence checks; add drag and deselection coverage.
- scripts/chess_no_suggestions_qa.cjs — new production-bundle isolated browser regression.
- this report.

Task-owned temporary evidence under tmp/chess-no-suggestions-20261018/: isolated fixture.py, built dist, Chromium/WebKit results and screenshots. No existing fixture/application backend source was edited. The fixture reused existing in-memory rooms and synthetic SQLite accounts and was stopped after testing. No Docker operations or deployment occurred.

## Actual results

- Focused Vitest: 3 files, 37 tests passed (Chess, ChessReview, chessPresentation).
- Full frontend Vitest: 85 files, 1,068 tests passed; bounded to one worker.
- Production frontend build: PASS, Vite 6.4.3; output isolated to tmp/chess-no-suggestions-20261018/dist. Existing react-router `use client` directive warnings and outside-project output-directory notice were emitted, not suppressed.
- Chromium/Edge: 9 browser checks passed.
- WebKit: 9 browser checks passed.

Both engines used the actual production bundle with isolated local rooms. At 320×844, 390×844, 430×932, 740×360, 768×1024, 1024×768 and 1440×900 they selected g2, verified g3/g4 legal indicators, verified absence of move/cancel buttons and their container, checked unchanged board layout Y, square board geometry and no horizontal overflow, confirmed Classic jade remained selected, then completed g2→g4 directly by touch. Separate actual pointer drag e2→e4 and keyboard Space/Enter, arrows, Escape and e2→e4 passed in both engines. Screenshots were captured after selection at all seven sizes per engine.

No unexpected application console/page errors or HTTP 5xx occurred on the successful browser runs. External requests were intentionally blocked to keep the fixture isolated; Google Fonts blocked-resource console errors are retained with exact URLs in results and excluded only when matching those deliberately blocked URLs. Thus screenshots use fallback fonts; this does not certify remote-font loading.

## Retained test-environment issues

The first added drag unit test failed because jsdom lacks document.elementFromPoint; the test now supplies a local synthetic hit-test and restores it. Real browser hit-testing was independently tested. One subsequent Vitest invocation hit a sandbox temporary-cache ENOENT; reruns with a task-owned TEMP/TMP directory passed both focused and full suites. Windows sandbox restrictions also prevented Edge launch and loopback fixture access; approved out-of-sandbox local fixture/browser runs passed. An initial browser run counted deliberately blocked Google Fonts requests as errors; the harness now records and distinguishes only exact blocked URLs, without ignoring unexpected application errors.

No physical Android/iPhone, Safari installation, screen-reader session or external production multiplayer match was tested. WebKit automation is not physical Safari sign-off. Backend rules/timers/AI/ratings were not changed or separately re-certified by this UI-only task. Existing focused promotion, disconnect, result/replay and animation regression tests remain passing.

## Review evidence

- tmp/chess-no-suggestions-20261018/chromium-results.json
- tmp/chess-no-suggestions-20261018/webkit-results.json
- tmp/chess-no-suggestions-20261018/chromium-390x844.png
- tmp/chess-no-suggestions-20261018/chromium-768x1024.png
- tmp/chess-no-suggestions-20261018/chromium-1440x900.png

All seven screenshots for both engines follow the same engine-width×height filename pattern. No production change is authorized by these results.
