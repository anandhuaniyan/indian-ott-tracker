# Property Empire production release — 9 October 2026

The verified Indian-name and board-camera payload was deployed to the **original `indian-ott-tracker` Compose project**, replacing **API and frontend only**, at 13:24:23 Singapore time (05:24:23 UTC). Backend labels are authoritative, so both services were required. Final verification evidence is recorded under `ops/property-empire-release-20261009` and `tmp/property-deployed-20261009/evidence`.

## Docker recovery

Docker Desktop was failing to remove inaccessible zero-byte NTFS runtime socket reparse points (`dockerInference`, subsequently `engine.sock`). Individual socket renames failed with Windows error 1920. Only failed Desktop/backend/CLI processes were stopped. After confirming their contents were solely zero-byte IPC sockets, their parent runtime directories were recoverably renamed and empty replacements created:

- `C:/Users/anadh/AppData/Local/Docker/run.stale-20261009`
- `C:/Users/anadh/AppData/Local/Docker/run.stale-retry-20261009`
- `C:/Users/anadh/AppData/Local/docker-secrets-engine.stale-20261009`

These backups remain. No factory reset, prune, volume/container deletion for repair, WSL unregister, reinstall or database reset occurred. Docker settings were not edited; verified settings-store SHA256: `1dd790dfcfaf932460664876591ecc7f8dbaa3d6e2803010596538eee6d5b6fa`. Existing containers resumed under their existing restart policies.

Post-recovery inspection confirmed PostgreSQL volume `indian-ott-tracker_ott_postgres_data` and network `indian_ott_network` (ID `6196bfb9e1ecb4c48c3c7145446ed63aba34df74fecb82550a2214a415ac7947`). Protected PostgreSQL, Redis, worker, beat and tunnel containers retained their IDs, images, runtime configuration and mounts across deployment. No second stack or migration command was run.

## Exact images and payload

API deployed: `sha256:386f0f80a2324ddb5f595aa0a0989924b3ecf90ad2afa17a03044c449028b3d0` (`otttracker-property-empire-api:candidate-20261009`).

Frontend deployed: `sha256:29e2908e503577f4bed3a6507ed6df16ff87294a2f33957f0704d3595b0b63f8` (`otttracker-property-empire-frontend:candidate-20261009`).

Candidates are one-layer overlays of the freshly verified original production images, with unchanged image defaults. API changes only `app/core/games/property_empire.py`. Four frontend runtime sources change: `BoardCamera.jsx`, `board-camera.css`, `PrintedBoard.jsx`, `PropertyEmpire.jsx`. The 51-file scoped build was derived from the deployed mobile baseline rather than the dirty working tree. Existing public artwork and older hashed assets were retained; 282 effective frontend files were verified in the immutable image archive, and all 251 prior non-index files were checked after deployment. Nginx/SEO configuration SHA256 remains `f5a77bddf6a89dff2f31cc224d55385ae10a668b032982e20989dd6bf4e58dc4`.

`manifest.json`, `offline-payload.json`, `fixture-parity.json` and `candidate-images.tar` record scope and hashes. No unrelated local changes were included. Scores, rules, IDs, prices, artwork, animation implementation, SEO and worker images are preserved.

## Rollback and first-attempt incident

Rollback images were recorded **before** replacement:

- API: `sha256:338d1f62472f1568d0554b0a53b6a2a453b8923f0019ba683d90313bf67c53fb`
- Frontend: `sha256:7f8acec0e8733e43f06753db5de975394292dee2897c5df92b77849b7fb4c3ca`

From the repository root, restore only these services with the guarded helper:

```powershell
& 'C:/Users/anadh/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/bin/node.exe' './ops/property-empire-release-20261009/release.cjs' rollback
```

The first rollout automatically restored both originals because its strict host-config digest detected Docker serialization differences: empty DNS lists changed from `[]` to `null`, and the equivalent API bind list reversed order. A bounded diagnostic reproduced the original digest by changing **only** these representations; environment/configuration hashes, mount identities and network IDs matched. The guard now accepts only those exact equivalent representations while continuing to reject other drift. The first public request overlapped this automatic rollback and returned a tunnel DNS 502; it is retained in `live-after-during-automatic-rollback.json`, not suppressed. Original public access returned 200 before retry. The identical candidates then deployed successfully. Check logs after the successful health gate separately from this documented replacement interval.

## Verification

Public read-only HTTP checks: **93 passed**, zero errors; all 23 game routes, API catalogue, exact candidate assets, loopback nginx and SEO/crawler behavior. Before-release baseline: 41 HTTP checks and six browser checks passed. Public browser suite: **118 checks passed**, zero unexpected errors/5xx and zero production writes. Portrait 320/390/430, landscape 812×375 and desktop navigation were checked. Browser cleanup recorded zero contexts and active HTTP connections; peak HTTP concurrency was one.

Existing Cloudflare analytics-beacon CSP warnings were reproduced against the previous SPA under current unchanged CSP (53 occurrences in the final browser run); this pre-existing issue is documented, not fixed or treated as new. Guest unauthenticated 401s are expected. Authenticated gameplay mutations were **not** performed on production.

Installed API in-memory smoke passed: 40 tiles, 22 Indian properties, four full transport names/short labels, two utilities, legacy-history display translation without modifying stored history or ownership. Isolated fixture parity checks passed for all nine relevant backend modules and all 51 deployed build files.

Camera verification used the exact deployed static files with the verified backend in isolated SQLite/MemoryRoomStore fixtures. **8/8 layouts passed**: 320×844, 390×844, 430×900, 667×375, 740×360, 812×375, 915×412 and 1440×900. Checks include two simultaneous CDP touch contacts, midpoint pinch, constrained pan, tap-after-pan, pointer cancellation, zoom limits, Fit, full-name details, Follow/resume, rotation during token movement, reconnect, normal scrolling outside the board, reduced motion and desktop fullscreen exit. Camera report has zero errors. Screenshots `camera-*.png` and recording `property-camera-demo.webm` are in the deployed evidence directory. This is Chromium/Edge emulation, not physical-device sign-off.

Backend regressions re-run: **111 passed**, 24 existing deprecation warnings. Focused staged camera/board regressions re-run: **23 passed / two files**. Earlier verified candidate full frontend run: **585 passed / 46 files**; production build passed (122 modules, existing React Router bundling warnings). No runtime source changed after that build. An initial focused-test invocation used a duplicated relative runner path and failed before loading tests; corrected invocation passed.

The isolated Property Empire multiplayer suite also passed: invite/join/start, tile details/close/purchase at 320/360/375/390/412/430px, landscape/tablet/desktop resizing, Normal quick computer mode and six-player rooms with Easy/Normal/Hard bots, actions and reconnect. `multiplayer-results.json` records zero failures, page errors and network failures. Its document CSP matches production. All browser contexts were closed; the confirmed task-owned 5192 fixture process was stopped after verification. The pre-existing fixture and production services were not stopped.

Final installed-payload/service/log verification passed after browser testing: all 51 new dist files and 251 preserved prior files match, nginx remains unchanged, and API/frontend/tunnel logs show **zero unexpected errors/5xx after the successful deployment health gate**. Protected service IDs/configuration/volumes/network still match the pre-deployment snapshot. No production score, notification or gameplay mutation was submitted.

**Verdict:** deployed successfully and passed automated/public-read-only plus isolated deployed-build verification. No unresolved release-related automated blocker was observed. Physical Android/iPhone and Safari validation remains outstanding; the pre-existing analytics CSP warning remains unrelated and documented. Brief service-replacement/automatic-rollback interruption is recorded above, not represented as zero downtime.

Operational changes in this deployment turn: `ops/property-empire-release-20261009` scoped Dockerfiles, Compose image override, guarded rollout/rollback helper, immutable manifests/archive, fixture/API/final-check helpers and generated evidence; reusable output/manifest/entry parameters in `scripts/games_mobile_release_live.cjs`; an isolated output-directory parameter in `scripts/property_camera_qa.cjs`; and deployment documentation. These QA/operational files are not included in API/frontend runtime overlays. No additional gameplay changes were made during deployment.

## Physical-phone checklist — outstanding

Someone must still perform these checks on **Android Chrome and iPhone Safari**, recording model, OS/browser version and results. No Android/iPhone, Safari/WebKit or physical-device sign-off is claimed.

1. Open Property Empire in portrait and landscape; ensure the full board fits with browser bars expanded/collapsed, safe areas respected and controls/dialogs visible.
2. Pinch around the center and edges, lift one finger mid-pinch, pan to limits, cancel a gesture via system navigation, then deliberately tap a tile. Dragging must not select/buy anything; details must show full Indian names.
3. Use +/−, Fit, Follow and Resume follow. Rotate during dice/token movement; confirm gameplay and coordinates remain correct, and reduced motion works.
4. Check scrolling outside the board, long transport labels/details, readable dialogs, browser text enlargement and VoiceOver/TalkBack. Exercise fullscreen where supported, including exit.
5. Using isolated test accounts/fixtures, check six-player/computer modes, card/action controls and network interruption/reconnect. Do not submit production scores or send notifications during verification.
