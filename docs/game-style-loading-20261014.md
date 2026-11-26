# Intermittent table styling — local repair, 14 October 2026

## Finding

The broken screenshot retains the site header/basic game typography but loses the
multiplayer frame, button styling, entry grid and constrained illustration.
This is consistent with missing route CSS, not the approved design.

The frozen deployed frontend graph contains Vite's lazy CSS preload helper.
The installed Vite 6.4.3 helper marks a dependency `seen` before awaiting load.
In a real Edge browser, an overlapping second import skips that wait; after a
synthetic failed CSS request, a subsequent import also bypasses the failed link.
Both behaviors were reproduced using the actual installed helper, not a rewritten
approximation. This establishes a concrete failure mechanism. The precise network
event/navigation sequence behind the user's screenshot remains unattributed;
no claim is made that a production request trace was captured.

## Repair

- `frontend/src/games/table-styles.js`: imports critical shared table, game layout,
  mobile, control, animation and Chess styles without importing game JavaScript.
- `frontend/src/main.jsx`: eagerly imports this CSS-only module. Production HTML
  now links these rules in its initial render-blocking stylesheet, rather than
  depending on the shared lazy route CSS loader. Game logic remains lazy loaded.
- `scripts/game_style_loading_qa.cjs`: isolated static-build browser regression.

Artwork, design, rules, rooms, scores, API and production configuration unchanged.
Tradeoff: more CSS is loaded initially on non-game pages (entry CSS approximately
195 KB uncompressed versus 82 KB before; gzip approximately 41 KB total).
This fixes the shared lazy-loading boundary, not arbitrary network outages or
browser extensions disabling styles. Initial stylesheet failure remains a general
site/network failure, not a claim of offline support.

## Validation

- Production build: PASS, 177 modules; output kept separately in
  `tmp/game-style-loading-20261014/dist` (not a release payload).
- Existing game tests: PASS, 761 tests / 45 files, bounded two-worker run.
- Browser checks: actual slow CSS hold prevents table rendering before styles;
  three real catalogue-to-Chess navigation cycles at each of 320×844, 390×844,
  430×932, 740×360 and 1440×900. Grid styling and horizontal overflow checked.
- Browser fixture deliberately returns signed-out 401 responses; private gameplay
  and production accounts are not tested. Synthetic 503 is deliberate in the
  reproduction only. No backend or production modifications.
- Initial harness failures were wrong catalogue selector and undismissed consent
  dialog, both corrected using real selectors and the consent reject button.
- Results and five screenshots: `tmp/game-style-loading-20261014/`.
- Physical Android/iPhone/Safari and full 25-game layout sweep for this new CSS
  loading order: NOT VERIFIED in this pass. Earlier sweeps do not substitute for it.

Not deployed. A release must reconcile this narrow change with the frozen live
frontend rather than package the unrelated dirty working tree or pending Chess
AI/replay upgrades. No migration or backend release is required by this change.

## Chess-specific follow-up

Checked the SAME repaired build with a fresh loopback fixture on port 5241.
`scripts/chess_style_preview.py` uses task-owned SQLite, local sessions and an
in-memory room store; external mail/notifications/voice services remain disabled.
`scripts/chess_style_qa.cjs` reuses the existing Chess browser and touch checks,
restricted to Chess and fresh output paths.

- PASS: 48 layout cases, four phases (entry, playing, resignation dialog, review)
  across 12 viewports: 320/360/375/390/412/430 portrait; 667×375, 740×360,
  812×375, 915×412 landscape; 768×1024 tablet; 1440×900 desktop.
- PASS: no page overflow/clipped game controls, dialogs and their buttons within
  viewport; dialog action heights at least 44 CSS pixels.
- PASS: every rendered piece matches its square within 1 pixel after board flip
  at 320/390/430 portrait, 740×360 landscape and desktop.
- PASS: select pawn, destination action, knight drag, board finish change,
  resignation and completed-match review in an isolated computer match.
- PASS: six genuine browser touch-emulation scenarios: legal one-finger move,
  cancellation without a move, tap after cancellation, reload/reconnect preserves
  moves, orientation/resize, and completed-match review.
- No unexpected console errors in layout audit; no page exceptions or HTTP
  4xx/5xx in authenticated fixture runs. Blocked external font requests retained
  and explicitly classified as the loopback-only test policy.
- Evidence: `tmp/game-style-loading-20261014/chess/audit.json` and
  `chess-touch/results.json`, screenshots and a WebM recording in these folders.

No additional Chess source repair was needed. This verifies the LOCAL current
Chess implementation, including pending AI/replay work; it does NOT claim those
pending features are live. Human-vs-human, every timer option, physical devices
and physical audio are not newly verified by this follow-up. Production unchanged.
