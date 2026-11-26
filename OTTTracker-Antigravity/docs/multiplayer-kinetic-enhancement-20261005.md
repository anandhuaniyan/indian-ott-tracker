# Multiplayer kinetic enhancement — 2026-10-05

Local enhancement of the existing four premium multiplayer games. No rollback,
UI replacement, rules change, server transport change, or production deployment.
Prior table artwork, hand FLIP, city/chip motion, guides and stagecraft are retained.

## Implementation

- `cardIdentity.js`: shared face/occurrence identity; original server indices retained.
- `cardEvents.js`: presentation-only ordered public play/draw/deal/counter events.
  Reads public notes/counts and only the viewer's hand. Ambiguous duplicate display
  names do not invent an actor or another player's card face. A batched counter
  whose face is not public uses a back. Swaps are not misrepresented as draws.
- `CardJourney.jsx`: measured deck/hand/discard/player-seat endpoints, staggered
  deal, curved native transform/opacity travel, double-sided reveal, reflected
  penalties, and actual observed discard history beneath the current top card.
  Offscreen destinations use viewport-edge labels, without forcing scrolling.
- `TableMotion.jsx`: bounded flights, public pile memory, independent deadlines,
  auction/activity/detention feedback. Go To Jail follows the confirmed public
  roll through its intervening squares, then transfers to detention. It does not
  rely on the final dice value, which another AI turn may replace.
- `CardTable.jsx`, `RoomGame.jsx`, `kinetic-table.css`: playable face emphasis,
  finite turn/special/reverse/colour/feed effects and viewer-specific win/loss
  feedback. Root scroll anchoring is disabled: inserting a counter banner must
  not move the page and cancel travel.
- `FiveLines.jsx`: different removal and anywhere-placement legal target styles;
  existing sculpted chips, placement/removal and sequence trace remain intact.
- `PropertyEmpire.jsx`: auction bid arrivals, highest-bidder/eligible/passed seat
  clarity, detention/release feedback; existing dice/routes/deeds/cash/buildings
  remain. Auctions have no fabricated exclusive active bidder: all eligible
  players may bid under the existing authoritative rules.

No new animation dependency. No animation-end callback determines a turn, move,
input availability, or game result. Semantic state updates immediately from the
server; travel is decorative and aria-hidden. Flights are bounded at 48, count
draw proxies at six per recipient, and flight lifetimes at 3.6 seconds. Native
animations/listeners/timers are cancelled on cleanup; scrolling/resizing cancels
stale card geometry without replay. Reduced-motion and the existing motion toggle
disable sweeping decoration while preserving state and controls.

## Verification

Commands run in the existing environment:

- `.venv/Scripts/python.exe -m pytest -q`: **544 passed, 1 failed, 6 errors**.
  The failure is `test_pinterest_oauth_state_is_single_use_and_callback_url_is_clean`;
  six setup errors are in `tests/test_pinterest_exchange.py`. OAuth state uses a
  Redis factory that the shared test fixture replaces with a ConnectionError.
  These current unrelated test failures were reported, not repaired or hidden.
- `.venv/Scripts/python.exe -m pytest -q tests/test_games.py tests/test_multiplayer_upgrade.py`:
  **79 passed**.
- `npm test`: **524 passed, 42 files**.
- Focused `multiplayer.test.jsx`, `TableMotion.test.jsx`, `useHandMotion.test.jsx`,
  `cardEvents.test.js`, `CardJourney.test.jsx`: **86 passed, 5 files**.
- `npm run build`: **passed**. React Router's ignored `use client` directives
  produce the existing non-fatal bundler warning.

After that build, the offscreen penalty caption was clarified from `TO HAND` to
`TO SEAT` (presentation text only). A final repeat backend check was not executed:
the automatic approval service hit its account usage limit. The earlier 79-pass
run is the reported backend result; no approval restriction was bypassed. A fresh
full-suite/build run on the final candidate remains a release-review gate.

## Actual browser checks

Used loopback QA only: frontend 5191, API 8020, in-memory SQLite/room store,
fake users 1 and 2, real game engines and normal websocket actions. Rare states
are reproducible through `scripts/multiplayer_motion_scenarios.py`, registered
only by the disposable `scripts/games_local_preview.py`, not production app.main.
`frontend/vite.multiplayer-motion.config.js` never falls back to production API.

Color Clash:

- Fresh private lobby, add computer, start: fourteen round-robin deal flights.
- Actual local Red 4 and batched AI Red 6 travel; second browser joins with its
  own private hand and only counts for others. Its Red 9 is seen travelling from
  the remote seat on the first client.
- Ordinary draw; Reverse/Skip/Draw Two/Wild/Wild Draw Four; successful and failed
  challenges; six-card challenge draw; last-card declaration; victory and loss.
- Public discard stack accumulates observed faces; controls remain authoritative.

Reverse Chaos:

- Fresh private lobby deals fourteen cards; zero opponent deal fronts.
- Reverse Draw Two incoming window; remote NO-U sends a visible card and +2
  reflection proxy to the original source, local NO-U reflects again, Shield
  blocks. Reverse Skip and Wild Power Reverse show direction/special cues.
- The first capture exposed scroll anchoring cancelling travel after a banner
  insertion; retested after fixing anchoring with both proxies visible.

Five Lines:

- One-eyed legal removal target, visible removed-chip proxy, AI placement.
- Two-eyed legal anywhere targets, local and AI dropping chips.
- Ordinary matching placement completes a sequence with an actual new trace.

Property Empire:

- Buy Slums: ownership arrival and -$60; end turn shows AI roll/token route.
- Auction opens, AI bids, human bid and AI response produce $30 and bid arrival;
  high bidder/eligible labels; pass resolves normally.
- Complete brown set: build Slums, visible district/deed development, -$50.
- Roll 1+1 from position 28 sends the token to detention; release roll shows
  release feedback, cash deduction and the next route. Public roll routing has
  an additional unit test covering final dice overwritten by another roll.

All four games checked at **320, 375, 390, 430 px**, height 812. Document widths
were 305, 360, 375, 415 respectively (viewport minus scrollbar): no page-wide
horizontal overflow. Card hands fit their containers. Five Lines and Property
Empire retain deliberately contained swipe boards. Mobile chip placement and
NO-U card/reflection travel were exercised. Viewport override was reset afterward.
Motion off: actual human and AI card actions succeeded with zero travel/cue
proxies; preference restored. OS reduced-motion listener/cancellation is covered
by regression tests, and CSS suppresses decorative animations.

Performance verification is browser observation and bounded lifecycle tests,
not a measured FPS/heap benchmark on physical low-end phones. No universal
no-lag or no-leak guarantee is claimed.

Proof screenshots and responsive measurements:
`tmp/game-kinetic-20261005/proof/` (local/AI play, remote observer play, challenge
draw, NO-U, chip removal, sequence, auction, construction, detention, mobile deal,
mobile reflection, Chaos deal and responsive-checks.json).

## Safety / handoff

No production service restart, database migration, deployment, commit, or push.
No backend rules/API/auth logic changed. Unrelated existing dirty worktree changes
(including Pinterest and donation work) were preserved, not edited by this pass.

The animation implementation and requested visual checks are complete locally.
Production approval is withheld until the unrelated full-backend failures are
triaged and the full combined local candidate is reviewed. The older icon-only
release candidate must not be used to deploy this enhancement: it omits these
and the prior local table motion/polish/stagecraft changes.
