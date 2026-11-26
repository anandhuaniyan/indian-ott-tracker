# Four-game upgrade — local verification, 2026-10-05

Status: implemented and verified locally. Not deployed, pushed or migrated. Production website services and volumes were not restarted or changed.

Historical first milestone. The later graphics/gameplay pass is documented in `multiplayer-games-visual-upgrade-20261005.md`, including original city artwork, automatic room restoration and updated verification counts.

## Delivered

- Property Empire: 40-space city board with dice, player tokens, ownership/building/mortgage markers, portfolio and asset inspector. Purchases, live auctions, scaled rent, even building/selling, mortgages, cash-for-property trade offers, debt recovery, detention, bankruptcy and finite empire-worth endings.
- Five Lines: complete rank-and-suit board, legal-cell highlighting, numbered team chips, sequence protection, jack actions, dead-card exchange and keyboard arrow navigation. Computer levels include random play, pattern-building and threat-blocking.
- Color Clash: original styled cards, private hands, turn/direction display, valid-move highlighting, colour dialog, recycling deck, action cards, last-card calls/catches and four-card challenges with private legality checks.
- Reverse Chaos: shared polished card table plus draw/reverse effects, explicit penalty windows, Shield, Mirror, NO-U and targeted hand swaps.
- Shared rooms: authenticated server identity, host-only lobby controls, Easy/Normal/Hard computers, connection errors/reconnect, leave confirmation, computer substitution and host succession, activity history, results/rematches and optional synthesized sound (off initially).
- Responsive layouts contain enlarged boards within horizontal board scrollers. Native buttons/dialogs, focus styling, non-colour-only chip labels and reduced-motion styling follow the UI/UX skill guidance. Graphics are original SVG/CSS rather than downloaded artwork.

## Verification

- Latest targeted backend run: 73 passed (34 multiplayer tests plus 39 existing games tests).
- Latest full frontend run: 404 passed across 33 files, including 14 multiplayer UI tests and 5 actual connection-hook tests.
- Final frontend production build: passed, 99 modules. React Router's existing `use client` bundler warnings remain.
- Rules include 32 complete Hard-computer simulations across four games/eight seeds each, ownership/turn enforcement, hidden hands, sequence directions, card challenges/counters, trading, mortgages and auctions.
- Four actual browser matches completed against a Normal computer: Property Empire 45 turns, Five Lines 52, Color Clash 30, Reverse Chaos 39. Property and Reverse Chaos rematches were also exercised. These were visible UI actions, not hidden-state injection.
- Two distinct disposable browser identities joined Color Clash, saw different private hands and synchronized turns. A departing host became a computer; the remaining human inherited hosting. Opt-in sound produced no browser errors when a card was played.
- Real Redis smoke: two independent managers verified pubsub delivery, personalized hands, rejected off-turn moves, Redis-lock serialization of simultaneous duplicate moves and host succession. Used only a volume-free temporary container bound to 127.0.0.1:6399; it has been stopped and automatically removed. Website containers were untouched.
- Phone-size checks: Property Empire, Five Lines, Color Clash and Reverse Chaos had no document-wide horizontal overflow. City/grid checks found no enabled game button under 24px in either dimension. This is browser viewport QA, not physical-device certification.
- Redis outage/retry/cancellation tested. The app initializes room transport lazily and connects the background subscriber asynchronously, so unavailable room storage does not hold up website startup. Sockets release their authentication database connection before a potentially long match.

Screenshots: `tmp/multiplayer-proof/` contains desktop and phone proof for the games, including `color-clash-two-player.png`, `property-empire-mobile.png` and `five-lines-mobile.png`.

## Wider regression limitations

The isolated whole-backend run produced 538 passed, 1 failed and 6 errors. All seven outstanding results are in the unrelated dirty Pinterest work: its OAuth state tests attempt Redis while the existing autouse fixture intentionally blocks external Redis. No Pinterest implementation/tests were changed by this game upgrade.

One intermediate full frontend run hit an existing random CineGuess platform-label test failure (Apple TV label); the next full run passed all 404. That flaky test was not edited.

Whole-worktree whitespace checking reports pre-existing whitespace in Pinterest/settings changes. Do not treat the entire dirty worktree as a reviewed release bundle.

## Local preview

Two local-only processes are left available on ports 8019 (disposable API) and 5189 (frontend). No production database, Redis or durable match log is used in this preview. Sessions and rooms disappear when the preview process restarts.

Open http://127.0.0.1:5189/__games_test__ and choose a disposable identity, then open Games. The controls exist only in the separate preview application, never in the production app.

Restart commands, from the project root and frontend folder respectively:

```powershell
$env:GAMES_PREVIEW_PORT='8019'
$env:GAMES_PREVIEW_FRONTEND_PORT='5189'
.venv/Scripts/python.exe -m scripts.games_local_preview
```

```powershell
npm exec vite -- --config vite.multiplayer-local.config.js
```

## Before a production release

Review and isolate this feature from the substantial unrelated working-tree changes. Reconcile existing production schema and the multiplayer migration; no migration was executed in this task. Verify authenticated secure WebSockets through the deployed proxy/CSP, durable match records, backup/rollback, production room Redis isolation and appropriate connection/room abuse limits before deploying an approved build.

No claim of industry-wide 10/10: extended human playtesting, real devices, accessibility assistive technology, concurrency/load testing and balance tuning remain. Computers are heuristic, not expert-search opponents. Rooms are untimed; reload requires manually rejoining by code. This milestone is a substantial playable upgrade, not a certification of perfection.
