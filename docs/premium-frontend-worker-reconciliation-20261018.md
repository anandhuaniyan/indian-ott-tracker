# Premium frontend reconciliation and worker readiness — 18 October 2026

## Recommendation and boundary

**GO for a future separately authorized worker-only preflight**, conditional on a release hold, a valid window and fresh complete gates. **No deployment authorized or performed here.** The latest frontend is explained by the intentional premium Chess/history release, and is compatible with the unchanged worker candidate. A known frontend animation defect is documented below; this is not a claim of a regression-free frontend or permission to deploy its local fix.

Worker/queue/availability snapshot: **2026-10-18T19:45:58.909011+08:00**. Final container/configuration snapshot: **19:47:24 SGT**. These are point-in-time observations, not a reserved window or exclusive deployment lock.

## Exact replacement explanation

Previous frontend: `sha256:4d0f1a4309190c1526e13360c8e27b3ec484bd0fc420e55ffd18a586ab0dc094`. Latest: `sha256:e103f1427b2042a690baa92a0da0a558755f967d7a231e2f105412906eacdc78`. Current container: `d064f66f9ada0c05911409c0a4ff9aaebd0d810a3be99a19c47d2eb854e24d90`.

- Image created **18:10:25.591889934 SGT**.
- Retained frontend deployment command began **18:13:03.057 SGT**.
- Docker container started **18:13:03.647806394 SGT**.

The separately approved **“Add OTTTracker Games section”** release prepared a frozen current-source production build and overlaid its static output onto the exact former frontend image. Retained evidence is under `ops/chess-premium-release-20261018/`, including Dockerfile, frozen-source hashes, build/test results, image proof, frontend-only Compose deployment record, browser fixture receipts and health observation. This explains the replacement that invalidated worker readiness. No personal deployment operator is inferred.

Image labels expose Compose/base metadata but **no Git source revision**. Local repository HEAD remains `aa13a7c` with unrelated later source edits; it is not asserted to be the production build revision. The frozen source/build/artifact chain is retained, but full historical Git provenance remains unknown. Docker's bounded historical event query returned no retained events and cannot independently establish actor or complete timeline.

## Independent immutable-image comparison

Existing images were exported/reconstructed locally; no image was rebuilt or production container created. Verified:

- All former base layers remain, followed by the static COPY overlay.
- Runtime image configuration and all non-static filesystem contents are identical.
- Nginx is byte-identical; SHA-256 `2b0f3c484c1cf14acd249962c5f7901c9cfc3a83f4933886892da40e86a7b8c4`.
- All **180** files in the image match the retained image proof and all running static-file hashes.
- Previous static count 135; 134 old non-index files remain unchanged. Index.html is replaced and 45 new files are added. All HTML meta tags are unchanged.
- Each active asset graph has 50 assets. **47 of 50 active assets** are identical after normalizing hashed/versioned references, with the HTML main entry distinguished from the shared index chunk to prevent ambiguous matching. Exactly three logical assets differ below.

Three logical assets differ after reference normalization:

1. `Chess-Cc47PgmK.js` replaces the prior active Chess chunk. New client-side history browsing supports Previous/Next, bounded history position, live/final labels, ply/move detail and Return to Live. Incoming events update the available total without discarding the selected historical position. Review guards suppress move submission while browsing; no backend transport/rules/scoring protocol is added.
2. `SequenceFinderArt-DxCSe8cH.js` is a shared Vite chunk containing **ChessArt** as well as Sequence Finder art. Its Chess SVG shapes/materials change to sculpted ivory/charcoal pieces, gradients, highlights and engraving. The actual Sequence Finder renderer is identical after exact local binding renames. The chunk filename does not imply a Sequence Finder gameplay change.
3. `index-Bao4XiMt.css` changes Chess history/art/layout styling. Independent leaf-rule comparison finds only Chess-scoped selectors (history bar/focus/bounds, piece highlights/engraving and Chess board-panel placement). No global/homepage/other game styling change was found in that comparison.

The corresponding frozen runtime source changes are `Chess.jsx`, `ChessArt.jsx`, `ChessReview.jsx` and `chess.css`; tests and task-owned verification files accompany them. The previously removed Move to/Cancel selection row remains removed. The new asset graph retains identical homepage/Public, Search, DreamCast/DreamCastAdmin, ReadersCorner/ReaderView/ReaderAdmin, Instagram, Admin, Games and other game logic after reference normalization. Main entry logic is also identical after reference normalization. No new API endpoint, worker task, schema or dependency requirement is introduced by these presentation changes.

Complete hashes and filesystem deltas: `independent-comparison.json`; precise CSS leaf-rule changes and Sequence Finder comparison: `scope-detail.json`. Compiler reference normalization proves artifact equivalence where claimed; it is not a general semantic proof of every possible browser interaction.

## Found defect and limits of earlier release QA

The later local investigation `docs/chess-movement-20261018.md` exercised the **exact frozen released premium/history payload** with isolated real-engine fixtures and documented zero intermediate movement frames for remote black movement, castling and batched player/AI replies. Ordinary white tap/capture cases still animated. FEN-based element reordering interrupted CSS transitions; the continuous-frame guard also rejected multi-event batches. Earlier final-state-only assertions did not prove intermediate movement continuity.

A local presentation-only `ChessMotion` fix sequences authoritative artwork with explicit keyframes. Its report says **DEPLOYED: NO**, and current image remains the earlier premium/history payload. Do not package that local fix into this worker release, claim it is installed, or hide this limitation. This is a confirmed retained-fixture defect relevant to the running artifact; it was not reproduced by dispatching live production gameplay. No backend availability/data-integrity regression from this defect was established. It does not change the worker/API compatibility assessment.

The premium release recorded 69 targeted and **1,100 frontend tests**, build success, Chromium/WebKit live-asset fixture checks, 14 responsive checks per engine and 195.876 seconds of healthy observation. Those are reviewed historical results, not rerun tests here. Failed test-input/transport/navigation rehearsals remain retained. Original release browser fixtures intercepted gameplay and WebSockets; they did not recertify production durable rating transactions. Physical devices/assistive technology remain unverified.

## Current integrity and safe live checks

New observed baseline:

- indian_ott_api: `sha256:168e63d6de2c9a927c5ce66610ed2202acc9f5e64fa64bf58c9615588d534562`
- indian-ott-tracker-frontend-1: `sha256:e103f1427b2042a690baa92a0da0a558755f967d7a231e2f105412906eacdc78`
- indian-ott-tracker-worker-1: `sha256:13cf410886a3c8a2eb4a253aec699e0f3abd8c7ebfafd29704090bc0ee2d97d7`
- indian-ott-tracker-beat-1: `sha256:662f023d5bf5f04dc2625b8900d1411f7c1f973a06ef7c3f7beccd3109f76192`
- indian_ott_postgres: `sha256:33f923b05f64ca54ac4401c01126a6b92afe839a0aa0a52bc5aeb5cc958e5f20`
- indian_ott_redis: `sha256:e7723ff73d963f5cc6d9c4643ea3d989527a402a319239054e9472a7fb9219a2`
- indian_ott_cloudflared: `sha256:51c9cefcb4569df44e1ad403ab1d3d8065aa8e84339bcfc6aee75502e1140339`
- discord-bot: `sha256:332f522caa92c8d3d7f54c74c531674d31e396d04ad38db61775994def31ccea`

Exactly the explained frontend identity/image/start/config fingerprint differs from the previous reconciled baseline. The other seven tracked records are unchanged. Opening, readiness closing and final snapshots agree. All tracked health-checked services are healthy; Cloudflared/Discord are running without configured health checks. All restart counts are zero. Nginx lives inside the frontend image and its configuration remains identical.

`recommended-runtime-baseline.json` and `baseline-evidence.json` record this **local proposal**. Old baselines/closed attempt evidence and deployment guards were not overwritten or disabled. Future acceptance must preserve complete drift/security checks, including order-independent structured mounts and bind mappings.

Production `ott_tracker` remains on schema `c13a2026dream`. Enforced `REPEATABLE READ READ ONLY` diagnostics captured protected table fingerprints, no identity/manual discovery audit states, Tamil Texla SELECT result 47999 and 37288 OTT rows. No production SQL write/migration was issued. Legitimate scheduled background work continued; changing catalogue/OTT counts are not attributed to this investigation.

Live homepage at 1280px and 375px showed actual movie anchors, posters, full release dates and available IMDb ratings (Spider-Man 29556: 2026-07-30, IMDb 8.1). At the mobile sample no loaded image was broken and document width was 360 within the 375px viewport. Games catalogue rendered at 375px with working link destinations and no document overflow. Sampled warning/error console records were empty. The actual loaded entry is `/assets/index-BhFS6XDZ.js`. Screenshots were inspected; temporary browser viewport/tab were cleaned up.

No full movie/Dream Cast snapshot page, rate-limited Reader browser flow, nonempty live search, Instagram OAuth/admin action or live gameplay was exercised. These can write production state. Their preservation is supported by unchanged active module logic, unchanged API/worker images and database inventory—not exhaustive live workflow certification. Existing missing artwork may remain; no media recovery occurred.

## Worker compatibility, isolation and safety tooling

Current worker/available rollback: `sha256:13cf410886a3c8a2eb4a253aec699e0f3abd8c7ebfafd29704090bc0ee2d97d7`. Candidate: `sha256:80a60d48ec71610c4ee2bfa266b9759638a3a4efaff4309dc5968a4af979ca96`. Fresh exact-image inspection, base-layer/configuration and complete `/app` hash comparison confirm only the two approved manual-discovery module additions; no base source/dependency/migration changes. Both rendered worker overrides preserve every unrelated service and the worker's Celery command, environment/credentials, user/security settings, volumes and network. Secrets were compared in memory, not exported. Rollback would use the exact existing image with `--no-deps --no-build --pull never worker`; no rollback command was executed.

At the live snapshot: **active 0 / reserved 0 / ETA-scheduled 0 / normal queued 0 / manual queued 0 / unacknowledged hash 0 / index 0**. Live registrations matched 57 total tasks (48 application plus nine built-ins), unchanged Beat schedule hash `3d4fab1097816242c06da011cfe6f28f0f557a8b7db5013da7fe6791a7a94aaf`. Only `celery` is consumed. Manual task absent, both new flags false, identity correction unscheduled; no manual consumer. Legacy scheduled jobs remain enabled. Celery inspect uses transient broker control/reply traffic, not application task dispatch.

Recent two-hour logs showed successful notification/enrichment/data-health work and a completed normal catalogue reconciliation; no captured ERROR/CRITICAL/unregistered/traceback signals. Reconciliation duration was about 121.44s. No task was cancelled, restarted or retried by this investigation.

**152 fresh diagnostic/configuration/window/capture/monitor tests passed.** They preserve immediate critical-worker rollback, repeat-origin-failure rollback, bounded public-only retries with healthy origins, 403/1010 separation, conservative rollback on unresolved persistent public failure, complete sanitized evidence and one-time rollback behavior. Full 387 worker regressions and eight isolated PostgreSQL checks passed in the immediately preceding preparation against the unchanged candidate; they were **not rerun here** under this read-only reconciliation. Future deployment preflight must apply its required freshness policy.

Actual Cloudflare-aware PREFLIGHT integration passed all five independent public/origin checks in one round, zero retries. Public static/home API and direct API/Nginx paths were source-audited read-only earlier; no risky movie/search/Reader/auth path was substituted. Status/headers/Ray IDs/timing/process exits and origin comparisons are retained in `availability-readiness.jsonl`. No candidate live ten-minute qualification or rollback was attempted.

## Release coordination

At inspection, **“Add OTTTracker Games section”** was idle. Its latest completed work was a **local-only** movement-animation fix, not an active deployment. The available Codex inventory showed no other active project release chat. A read-only local process snapshot found no matching Docker CLI/Compose/buildx, Antigravity.exe or Code.exe processes. This narrow instantaneous inventory cannot exclude remote operators, differently named tools or a session starting afterward. No session was messaged, stopped or modified.

Recommended process: the human release owner declares an exclusive maintenance hold covering frontend/API/worker/beat changes; all Codex/Antigravity/human deployers acknowledge the hold before authorization. Keep unrelated development local and never build the worker from the mutable working tree. Use the existing immutable worker candidate only. Record a run-specific baseline and source manifest, check full drift before/after every gate and immediately before replacement, and abort on any new release. Release the hold only after required monitoring or a verified rollback. This recommendation does not itself install a lock, change production configuration or authorize cross-chat messaging.

## New quiet-window proposals

Generated **2026-10-18T19:46:33.955337+08:00**, Singapore time, using current Beat schedule and retained dispatch phase:

- 2026-10-18T20:12:00+08:00–2026-10-18T20:15:15+08:00; latest replacement start 2026-10-18T20:12:45+08:00; next predicted dispatch 2026-10-18T20:16:27.030187+08:00 (72.0s margin).
- 2026-10-18T20:27:00+08:00–2026-10-18T20:30:15+08:00; latest replacement start 2026-10-18T20:27:45+08:00; next predicted dispatch 2026-10-18T20:31:27.030187+08:00 (72.0s margin).

Upcoming expected jobs:

- metadata-enrichment: 2026-10-18T19:51:16.906403+08:00
- data-health: 2026-10-18T19:51:16.907634+08:00
- request-discord-recovery: 2026-10-18T19:51:27.030187+08:00
- request-email-recovery: 2026-10-18T19:51:27.032069+08:00
- movie-discovery-morning-evening: 2026-10-18T19:59:59.999545+08:00
- movie-request-maintenance: 2026-10-18T20:06:16.901526+08:00
- ott-research: 2026-10-18T20:06:16.903245+08:00
- image-recovery: 2026-10-18T20:36:16.899568+08:00
- ott-catalogue-audit: 2026-10-18T20:36:16.900744+08:00

Unknown interval phase remains for `ott-intelligence-weekly`, `ott-gold-set-evaluation` and `cleanup`. Ad-hoc tasks, retries, scheduler drift and unknown phases prevent a guaranteed reservation. The window allows 150 seconds for initial startup plus at least 60 seconds before next projected dispatch. Five-minute normal work continues during subsequent monitoring; the release still requires at least ten continuous healthy minutes and expected enrichment compatibility. Do not modify schedules to manufacture idleness.

These windows are **proposals only**, not scheduled or authorized. Before a separately authorized attempt, establish the release hold, accept this baseline, refresh all task/backlog counts to zero, verify images/configuration/rollback/flags/registrations, rerun required tests and paired health checks, and enforce the latest-start cutoff. If the window expires or any baseline changes, stop. Do not automatically use a fallback or retry after rollback.

## Final disposition

Frontend release explained; premium graphics/history installed; known animation limitation disclosed; worker compatibility and read-only safety checks passed. **GO for future worker-only preflight subject to the conditions above.** No production deployment, replacement/restart, build, database write/migration, discovery task/activation/cancellation, schedule/queue change, Cloudflare modification or private-media operation occurred. Stop and await separate authorization.
