# Physical phone release checks — OUTSTANDING

No Android or iPhone checks have been performed for this candidate. Chromium touch emulation is not physical-device sign-off. Do not mark these complete until a human records the results below.

## Now deployed — safe public guest checks

This exact candidate was deployed frontend-only on 9 October 2026. See [deployment and rollback evidence](games-mobile-production-release-20261009.md). Physical-device sign-off is still **OUTSTANDING**.

On both a real Android/Chrome phone and an iPhone/Safari, open `https://otttracker.in/games` in a fresh private/guest window. Reject optional analytics, stay signed out and do not grant notification permission. Open all 23 game links; check normal scrolling, portrait/landscape rotation, browser bars expanded/collapsed, readable controls and no sideways page movement. Use **Remix or Daily** for representative arcade touch play, pause/resume/restart: these modes save only local browser progress, not production scores. Verify Movie Rush movement and Meteor controls; verify Pixel painting and optional pan/zoom. Record device/OS/browser/version and screenshots/video.

Public multiplayer routes can verify the signed-out lobby/login presentation, **not** a real card hand or property board. Do not create production rooms or log in merely for this checklist. Use the isolated setup below for all authenticated board/card actions, Classic/CineGuess progression, six-player layouts and reconnect tests. A private, device-accessible iPhone fixture remains an outstanding setup requirement; the live site does not replace that isolated coverage.

For Property Empire in that fixture, confirm all four board edges fit by default, tap a tile to read its details, close the dialog, try Enlarge and return to the fitted view. For all three card games, scroll/select/play cards without blocking actions, check dialogs and rotate while playing. Complete the detailed checks and sign-off fields below; report any failure instead of signing off from appearance alone.

## Candidate and isolation

- Candidate: `otttracker-games-mobile:candidate-20261009`; immutable image ID `sha256:7f8acec0e8733e43f06753db5de975394292dee2897c5df92b77849b7fb4c3ca`. Rebased on the latest live SEO frontend without changing the game bundle.
- Production entry: `/assets/index-D-Y1O_Vk.js`. Verify this entry before testing; a development/HMR build is not equivalent.
- Use the disposable fake-account fixture or separately approved private staging. Do not log in to production, submit production scores, send notifications, expose unauthenticated fixture endpoints publicly, or reset any database.
- All fixture source/endpoints and QA reports must remain outside the production image.

## Start the local isolated production-bundle fixture

From `C:\Users\anadh\Development\indian-ott-tracker`, in PowerShell (existing dependencies only):

```powershell
$env:GAMES_PREVIEW_PORT='5192'
$env:GAMES_PREVIEW_FRONTEND_PORT='5192'
$env:GAMES_PREVIEW_SQLITE_FILE='C:/Users/anadh/Development/indian-ott-tracker/tmp/games-release-20261008/fixture.sqlite3'
$env:GAMES_PREVIEW_DIST='C:/Users/anadh/Development/indian-ott-tracker/tmp/games-release-20261008/stage-frontend/dist'
& '.venv/Scripts/python.exe' -m scripts.games_local_preview
```

This binds only `127.0.0.1:5192`, serves the already-built dist without HMR/proxy, and uses a disposable file-WAL database plus in-memory rooms. Stop this exact QA session with Ctrl+C when finished. Do not stop Docker/production services. Select fake identities through `http://127.0.0.1:5192/__games_test__`; normal production authentication is not being tested here.

The agent's QA fixture was closed after final verification. Start this isolated session only when ready to perform the outstanding device checks.

## Android Chrome — outstanding

Connect a real Android phone over USB, enable USB debugging, authorize the computer, and use desktop Chrome's `chrome://inspect/#devices`. Configure port forwarding from device port `5192` to desktop `localhost:5192`; open `http://127.0.0.1:5192/games` on the phone. Follow the [official Chrome local-server port-forwarding instructions](https://developer.chrome.com/docs/devtools/remote-debugging/local-server). This does not publish the fixture to the internet.

## iPhone Safari — outstanding

Use a real iPhone with an approved, phone-accessible private staging environment containing this same candidate and isolated fixture identities. That environment has **not** been created or authorized in this task. The current loopback fixture is not reachable over ordinary iPhone Wi-Fi. Do not work around this by publicly tunneling its unauthenticated control endpoints.

On a Mac, enable Web Inspector in the iPhone's Safari Advanced settings, connect/trust the device, and inspect its page from Safari's Develop menu. Follow [WebKit's Web Inspector setup](https://webkit.org/web-inspector/enabling-web-inspector/) and [Apple's iOS inspection instructions](https://developer.apple.com/documentation/safari-developer-tools/inspecting-ios). Windows alone does not provide this Safari remote-inspection workflow.

## Required checks on BOTH platforms

Record device model, OS/browser version, timestamp, candidate ID/entry, pass/fail and screenshots/video. Record unexpected console errors and HTTP 5xx; do not ignore them. Use real portrait and landscape rotation, not only resize emulation.

- Open every one of the 23 registry routes listed in `games-mobile-audit-20261008.html`. For each arcade game check Classic, Remix and Daily; for CineGuess check Showdown, Daily and Marathon. Start/restart and perform representative gameplay input. Check pause/resume where available.
- Property Empire: whole square fits without sideways page movement, all four edges visible, tile details readable, close/action buttons reachable. Tokens/buildings/center artwork scale together. Optional Enlarge pans inside its container only; return to fitted view.
- Five Lines: select card, scroll hand, tap legal square, read confirmation, confirm/cancel. No premature move; fitted/enlarged boards remain usable. Color Clash and Reverse Chaos: native hand scrolling, legal play/draw, wild color dialog/action; hand must not cover controls.
- All four multiplayer games: two isolated human identities plus four computer seats on Easy/Normal/Hard; lobby code/create/join/start, readable six-player panels, ordinary move and remote broadcast. Separately test six real human clients before claiming six-client connection coverage.
- Reconnect: background/foreground, brief Wi-Fi interruption or airplane mode, explicit Reconnect and reload. Verify seats, private hands and turn survive; actions disabled while offline and recover without forfeit. Do not click Leave to simulate disconnection.
- Snake swipe, Movie Rush movement hold/drag/cancel, Meteor aim/held fire, Bridge Runner hold/release/cancel, Pixel Art paint/control/zoom-pan, Farm normal page scrolling without accidental planting. Check accurate coordinates after rotation and zoom.
- CineGuess: OS keyboard, autocomplete, movie/OTT choice, Next Film/results; focused fields and action buttons stay reachable above the keyboard.
- Dialogs: portrait and short landscape, close/cancel/confirm reachable, internal scrolling when needed, no off-screen actions; browser bars expanded/collapsed, notched safe areas.
- Normal page scrolling remains available outside owned gestures. No unintended horizontal page overflow. Primary buttons approximately 44×44 CSS px or larger; small board squares have details/confirmation/optional zoom.
- Fullscreen/zoom fallback, text zoom, reduced-motion setting, multi-touch interruption and native pinch behavior. Observe animation continuity, card/token motion and frame performance on modest hardware.
- Play sustained rounds/matches and relevant rule windows (auction/building, Jack removal, last-card/challenge/counter) before claiming complete progression or long-match certification.

## Sign-off record (currently empty)

Android: **OUTSTANDING**. iPhone: **OUTSTANDING**. Six real human clients: **OUTSTANDING**. Long-match/performance certification: **OUTSTANDING**.

Attach findings and evidence to the audit. A failure requires investigation and a recheck of the affected candidate; do not sign off solely because screenshots look correct.
