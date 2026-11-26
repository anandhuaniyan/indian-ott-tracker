# Chess premium pieces and live history — local review

18 October 2026, Asia/Singapore. **Implemented and locally verified. DEPLOYED: NO.** No Docker command, production deployment, production data operation, backend application edit, migration, package/dependency change or unrelated game change was performed in this task.

## Player-facing changes

All twelve locally bundled SVG variants now have refined tournament silhouettes, sculpted bases, multi-stop ivory/charcoal material gradients, fine rim highlights, a detailed horse head/mane, recognizable bishop mitre cut, queen coronet, rook battlements and king cross. Two static contact ellipses add depth without expensive blur/filter effects. White/dark variants remain recognizable on Classic jade, walnut and slate. The board design is retained. No emoji, text glyph, remote SVG/image, 3D engine or new image request is used. Unique per-instance gradient IDs prevent collisions across board, captures, promotion and lobby art. The UI/UX skill guided readable silhouettes, focus visibility, compact controls and gesture alternatives.

A compact accessible Previous/Next viewer now works during human/AI games and after completion. Beginning/ending buttons are genuinely disabled. The status shows History/Live/Final and exact ply count; move detail includes side, SAN, coordinates and available special-move information. Return to live/final appears only when browsing. This replaces the old finished-only four-button/range viewer; it does not restore the removed move-suggestion row. The guide no longer mentions removed Move to buttons.

History is reconstructed from the existing root FEN and authoritative recorded events using the existing display-only helper, not new chess rules. Captures, castling, en passant and promotion replay locally. Recorded SAN preserves historical check markers, including checkmate. No evaluation or recommended move is introduced. For a custom root that starts in check there is no stored root-check flag; piece placement is reconstructed but an initial-root check badge is not inferred with a new engine.

Review state is client-local. Every tap/keyboard/drag submission goes through the existing guard, now additionally excluding history. Entering review clears only local selection, drag and promotion/confirmation UI. No MOVE/AI/multiplayer action is sent. Live FEN, moves, turn, stored clocks, ratings and server state remain unchanged; the real clock continues ticking. Clock updates, reconnect and a final result do not reset the chosen history position; a new match/root does. New opponent moves update the total without replacing the viewed position, with a New move available indicator. Navigating to the latest uses the actual live FEN, not a speculative reconstruction. Short existing 220ms authoritative travel is retained, while review/reconnect jumps remain instant; reduced motion remains respected.

## Actual tests

- Targeted Chess tests: **69 passed**, five files. All twelve art variants, scoped absence of suggestions, keyboard/drag, history bounds, no actions, immutable state, continuously ticking clocks, AI/human modes, incoming update, reconnect, completed results, check SAN, custom-root side/number, both castling directions/colors, captures, en passant and promotions.
- Complete final frontend suite: **1100 passed / 0 failed**, 87 files. Machine report: tmp/chess-premium-history-20261018/frontend-tests-final.json.
- Production build: **PASS**, Vite 6.4.3, 189 modules. Clean final-dist contains 74 files; every final file hashes identically to the file served by the browser-tested bundle. Existing react-router use-client warnings and outside-project output notice were retained.
- Chromium/Edge and WebKit: **10 scenario groups and 14 layout checks per engine**, zero unexpected page/console errors or HTTP 5xx on the final passes. No application/backend errors were suppressed. External font traffic was deliberately blocked and exact blocked URLs retained separately.
- Portrait: 320×844, 390×844, 430×932. Landscape: 740×360. Tablet: 768×1024 and 1024×768. Desktop: 1440×900. Every size tested in both historical and live display at **DPR 2**.
- Checked square board fit, no page overflow, no split Previous label, primary review targets at least 44×44 CSS px, no clipped controls and accurate piece/square alignment. Real pointer drag/ghost, keyboard Space/Enter/arrows/Escape, direct touch play and reduced-motion transitions remain functional. Every existing finish was visually captured with selection/legal markers.
- Two synthetic human browser contexts play through actual isolated WebSockets: White browses the initial position while Black makes e7–e5. The first board stays stable, announces the new total, then reaches the correct latest position. No action is sent by browsing.
- Real server-engine events seed rare castling/en-passant/promotion/capture/check/checkmate/stalemate positions. Completed resignation and AI histories are also navigated. Stored FEN/stack/moves/turn/clocks/clock stamp/rating state compare unchanged before/after browsing. This is local fixture evidence, not a production multiplayer or physical-device sign-off.

## Performance

Clean source-build comparison against the retained pre-upgrade local source build: summed JavaScript gzip **+1103 bytes**, CSS gzip **+429 bytes**. Main entry JS remains 263,197 raw bytes; its gzip change is only reference/hash variation. The Chess route remains lazy-loaded. No package or engine was added; reconstruction is a single lightweight event pass and navigation performs no backend request. This is bundle-size evidence, not a physical low-power phone/FPS/memory benchmark.

An initial measurement counted stale hashed outputs from repeated non-empty temporary builds. It is not used as the final metric: performance-final.json uses a fresh final-dist, and verifies it exactly matches browser-served current files. The earlier performance.json is retained for transparency.

## Demonstrated issues fixed during QA

The first visual review found Previous splitting on a 320px phone because shared control styles had greater specificity. Chess-scoped control typography/wrapping now wins without changing shared styles or other games; final tests explicitly assert nowrap. The history notice was shortened and scoped for compact readable spacing.

The first browser run stopped on an invalid custom check fixture (a rook already checked the non-moving king). It was corrected to a valid root and real legal engine moves. Isolated result finalization also initially used a different blank in-memory SQLite session; the task-only preview now directs it to the existing synthetic fixture session. No production connection or application backend code was changed. A subsequent final-drag assertion raced between the committed fixture state and the arriving board frame; it now waits for the actual rendered destination before asserting motion. Partial first/second attempt artifacts remain retained, not represented as successful runs.

## Scope and limitations

Runtime changes are only Chess.jsx, ChessArt.jsx, ChessReview.jsx and chess.css; tests/QA/report files are listed below. No changes to RoomGame, protocol, rules, timers, backend scoring/ratings, AI difficulty, authentication, SEO, database, other game code or production configuration were made. Unrelated concurrent work was neither investigated nor reverted.

Physical Android/iPhone/Safari and assistive-technology screen-reader sessions remain **NOT VERIFIED**. High-DPI PASS means DPR-2 browser verification, not physical panels. Existing source authority and rules are used unchanged, not re-certified exhaustively. Artwork is an original polished 2D vector interpretation, not photorealistic 3D; subjective visual approval remains the user's review. No unsupported 10/10 rating is assigned.

## Evidence and screenshots

- tmp/chess-premium-history-20261018/chromium-pieces-classic.png (all twelve variants)
- tmp/chess-premium-history-20261018/chromium-pieces-walnut.png
- tmp/chess-premium-history-20261018/chromium-pieces-slate.png
- tmp/chess-premium-history-20261018/chromium-history-390x844.png
- tmp/chess-premium-history-20261018/chromium-live-768x1024.png
- tmp/chess-premium-history-20261018/chromium-history-1440x900.png
- tmp/chess-premium-history-20261018/webkit-history-320x844.png
- chromium-results.json / webkit-results.json, frontend-tests-final.json, performance-final.json and source hashes in the same temporary evidence directory.
- Browser QA recordings are under chromium-video/ and webkit-video/.

## Required final status

```json
{
  "CHESS_GRAPHICS_UPGRADE": "PASS",
  "PIECE_STYLE": "Locally illustrated tournament silhouettes, polished ivory and charcoal gradients, sculpted details and restrained contact shadows",
  "LOCAL_VECTOR_ASSETS": "YES",
  "WHITE_PIECES": "PASS",
  "BLACK_PIECES": "PASS",
  "HIGH_DPI": "PASS — browser DPR 2",
  "PREVIOUS_MOVE": "PASS",
  "NEXT_MOVE": "PASS",
  "START_POSITION_REVIEW": "PASS",
  "RETURN_TO_LIVE": "PASS",
  "HISTORY_MODE_INDICATOR": "PASS",
  "GAMEPLAY_DISABLED_IN_HISTORY": "PASS",
  "LIVE_GAME_STATE_UNCHANGED": "PASS",
  "AI_UNAFFECTED": "PASS — review generates no actions",
  "MULTIPLAYER_UNAFFECTED": "PASS — isolated real WebSocket games",
  "INCOMING_MOVE_WHILE_BROWSING": "PASS",
  "CASTLING_HISTORY": "PASS",
  "EN_PASSANT_HISTORY": "PASS",
  "PROMOTION_HISTORY": "PASS",
  "COMPLETED_GAME_REVIEW": "PASS",
  "REDUCED_MOTION": "PASS",
  "CHROMIUM": "PASS",
  "WEBKIT": "PASS",
  "DESKTOP": "PASS",
  "TABLET": "PASS",
  "MOBILE_PORTRAIT": "PASS",
  "MOBILE_LANDSCAPE": "PASS",
  "FRONTEND_TESTS": "1100 passed / 0 failed (87 files)",
  "BUILD": "PASS",
  "FILES_CHANGED": [
    "frontend/src/games/Chess.jsx",
    "frontend/src/games/ChessArt.jsx",
    "frontend/src/games/ChessReview.jsx",
    "frontend/src/games/chess.css",
    "frontend/src/games/Chess.test.jsx",
    "frontend/src/games/ChessReview.test.jsx",
    "frontend/src/games/ChessHistory.test.jsx",
    "frontend/src/games/ChessArt.test.jsx",
    "scripts/chess_premium_history_preview.py",
    "scripts/chess_premium_history_qa.cjs",
    "scripts/chess_premium_history_scope.cjs",
    "scripts/chess_premium_history_report.cjs",
    "docs/chess-premium-history-20261018.md"
  ],
  "UNRELATED_CHANGES": "NONE",
  "DEPLOYED": "NO"
}
```

Stop after local review. No deployment is included or authorized by this report.
