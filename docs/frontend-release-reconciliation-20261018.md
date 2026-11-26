# Frontend release reconciliation — 18 October 2026

## Decision

**GO for fresh worker deployment preparation; no deployment authorized or attempted by this reconciliation.** The frontend drift was real and the previous preflight correctly stopped. It is now explained by an intentional, separately approved Chess-only release. Preserve the new frontend. A proposed baseline is saved separately; existing deployment scripts, closed-attempt evidence and drift gates remain unchanged.

Closing inventory: **14:31:55 SGT, 18 October 2026**. All eight tracked container records match the opening inventory, including identities, images, starts, restart counts and configuration fingerprints. This is an observation, not a lock preventing another release.

## Replacement timeline and provenance

- 13:55:02.219645 SGT: new frontend image created.
- 13:57:53.922 SGT: retained deployment record starts the frontend-only Compose command.
- 13:57:57.549655696 SGT: Docker reports the new frontend started.
- 13:57:57.994 SGT: deployment command completed.
- 14:02:06 SGT: worker attempt stopped on this genuine baseline change, before worker replacement.

The separate chat **“Add OTTTracker Games section”** contains explicit human approval for removing Chess move-suggestion buttons and a matching frontend-only release record. Its evidence is retained in `ops/chess-selection-release-20261018/`: Dockerfile, transformation manifest, deployment record, image proof and qualification results. The command used Compose project `indian-ott-tracker`, frontend service only, `--no-deps --no-build --pull never`, with a release override. This was an intentional scripted release; there is no evidence identifying a personal/OS deployment operator or establishing an automated scheduler as the cause.

The image is based on the immutable former production frontend with a static-file overlay. It has no Git revision label. Local HEAD is `aa13a7c`, with unrelated working-tree changes; it cannot be asserted to be the production image's complete source revision. Artifact provenance is verifiable; complete Git provenance remains unknown. The bounded Docker historical event query returned zero retained events, so events cannot independently reconstruct the replacement. That is a retention limitation, not contradictory evidence.

## Independent image comparison

Former frontend: `sha256:78b0b27e04e9da08c36f5cc3654a7f95e240d2ddaf9e744a42974c50372031f0`.

Current frontend: `sha256:4d0f1a4309190c1526e13360c8e27b3ec484bd0fc420e55ffd18a586ab0dc094`.

We independently exported and reconstructed both existing images locally, without creating containers or rebuilding anything. All former base layers remain. Runtime image configuration, all non-static filesystem files and Nginx configuration are identical. Nginx configuration SHA-256 is `2b0f3c484c1cf14acd249962c5f7901c9cfc3a83f4933886892da40e86a7b8c4`.

There were 75 static files before and 135 afterward: 74 original non-index files remain byte-identical, 60 versioned copies were added, and index.html references were rewritten. After normalizing the `chessselect18-` reference prefix, exactly two semantic differences remain:

1. Chess JavaScript removes the “Move to <square>” / “Cancel selection” row; remaining Chess code matches.
2. Shared CSS removes the unused `.chess-destinations` rule/selectors.

All 135 running frontend files match the reconstructed new image. Other Games, homepage, search, movie, Dream Cast, Reader's Corner and Instagram modules are unchanged after reference normalization. There are no new dependencies, Nginx/security changes or backend contracts in this release. The newer functions must be retained, not replaced by an older frontend candidate.

The release's retained qualification reports record 201 scope checks, 1,068 frontend tests, candidate browser qualification and eight live-asset interaction checks in each Chromium/WebKit fixture. The gameplay fixtures intercepted backend/WebSocket calls; they are not proof of every live backend workflow. These are reviewed historical results, not tests rerun by this investigation.

## Observed release baseline

Exact container IDs, timestamps and configuration fingerprints are in `ops/frontend-reconciliation-20261018/runtime-closing.json`. Images:

- Frontend: `sha256:4d0f1a4309190c1526e13360c8e27b3ec484bd0fc420e55ffd18a586ab0dc094`
- API: `sha256:168e63d6de2c9a927c5ce66610ed2202acc9f5e64fa64bf58c9615588d534562`
- Worker: `sha256:13cf410886a3c8a2eb4a253aec699e0f3abd8c7ebfafd29704090bc0ee2d97d7`
- Beat: `sha256:662f023d5bf5f04dc2625b8900d1411f7c1f973a06ef7c3f7beccd3109f76192`
- PostgreSQL: `sha256:33f923b05f64ca54ac4401c01126a6b92afe839a0aa0a52bc5aeb5cc958e5f20`
- Redis: `sha256:e7723ff73d963f5cc6d9c4643ea3d989527a402a319239054e9472a7fb9219a2`
- Cloudflared: `sha256:51c9cefcb4569df44e1ad403ab1d3d8065aa8e84339bcfc6aee75502e1140339`
- Separately tracked Discord bot: `sha256:332f522caa92c8d3d7f54c74c531674d31e396d04ad38db61775994def31ccea`

The seven production Compose services were present. All health-checked containers were healthy; Cloudflared and Discord were running without health checks. All eight restart counts were zero. API, worker, beat, database, Redis, tunnel and Discord identities/configuration fingerprints are unchanged from the prior approved baseline. Nginx runs inside the frontend image.

## Database and connectivity

Database `ott_tracker`, schema revision `c13a2026dream`, not a recovery replica. Queries executed under `REPEATABLE READ READ ONLY`, with a 30-second statement timeout, then rollback. Counts include 49,348 movies, 77,924 external IDs, 37,279 OTT rows, 988,259 movie-image rows, 10 users, 100 admin audit records, 190 Instagram posts, one OAuth-token row and five Dream Cast snapshots. Reader tables were empty. Token contents were not retrieved. Counts are a snapshot, not a historical checksum or proof that legitimate background activity stopped.

Public HTTPS `/` and `/api/v1/games` returned 200 at approximately 14:27:27–29 SGT (0.172s and 1.109s). Independent direct API `/api/v1/games` and internal Nginx `/` returned 200 at the closing check (0.016s and 0.001s). This verifies current public/tunnel/proxy and independent origin connectivity, not a prolonged availability guarantee. Sanitized public headers, including Ray information, are retained; response bodies are withheld.

Production source inspection identified write hazards in otherwise read-like UI flows. Dream Cast listing can commit snapshot records. Nonempty search and Reader catalogue requests invoke Redis limiters. Therefore no full movie/Dream Cast page, Reader catalogue browser flow, nonempty live search request, authenticated Instagram/OAuth flow or gameplay mutation was exercised.

Instead, a separate diagnostic process used the actual production query/serialization functions within the enforced read-only SQL transaction. Its child-process-only limiter no-ops avoided Redis writes without changing the running API. Tamil Texla search returned ID 47999; movie detail serialization returned Spider-Man ID 29556; Reader catalogue returned zero published entries. This verifies query/serialization, not the skipped HTTP limiter/authentication paths. Instagram and Dream Cast preservation is supported by unchanged modules/API image and table inventory, not complete end-to-end execution.

## Live browser findings and limits

- Homepage at 1280 and 375 pixels: real clickable movie anchors, full release dates and available IMDb ratings; loaded image sample had zero broken images. Some existing “No artwork” placeholders remain; this frontend release did not change artwork logic.
- Games catalogue at 375 and 1440 pixels: visible game links and responsive layout; no gameplay started.
- Empty search shell at 320 and 1440 pixels: input and headings rendered without document overflow; no query submitted.
- Sampled browser warning/error logs were empty. Screenshots were inspected in the browser tool. Temporary viewport overrides were reset and the temporary tab closed.

No new regression was found within these checks. Physical phones, full gameplay, authenticated workflows and the intentionally excluded write-producing paths remain unverified. Earlier Chess release evidence records preexisting CSP font/beacon blocks reproduced against the old graph; unchanged Nginx configuration does not establish that every external browser dependency is error-free.

## Worker compatibility, isolation and concurrent work

Approved candidate `sha256:80a60d48ec71610c4ee2bfa266b9759638a3a4efaff4309dc5968a4af979ca96` remains locally available by exact immutable image ID, with rollback base layers retained. Current worker/rollback `sha256:13cf410886a3c8a2eb4a253aec699e0f3abd8c7ebfafd29704090bc0ee2d97d7` is also available. No migration is required. The Chess-only frontend change has no API, Celery or database contract impact, so it does not invalidate the previously qualified worker changes. The 387 regression and eight PostgreSQL checks were not rerun for this strictly read-only reconciliation; they remain required in a fresh authorized deployment preflight as applicable.

Live Celery inspection matched node `celery@e787345e072b`, with 48 application tasks plus nine built-ins, only the existing `celery` queue and no manual queue consumer. Automatic identity discovery and manual-pilot/write flags were false; the manual task was unregistered. Schedule hash remained `3d4fab1097816242c06da011cfe6f28f0f557a8b7db5013da7fe6791a7a94aaf`. Docker process inspection used supported `-eo pid,args`. No application tasks were dispatched; Celery inspection uses transient control/reply traffic.

The other Games chat was actively editing local Chess graphics/history code during this investigation. Its local changes must not be packaged into the approved worker or confused with this immutable frontend release. No additional production drift appeared between snapshots. Host Docker-process inventory through CIM was unavailable, so absence of another deployment process is not proven. No other chat was messaged, interrupted or modified. Coordination and a fresh production check are still necessary before any replacement.

## Baseline recommendation and next steps

Use `recommended-runtime-baseline.json` as a **proposal**, bound to `baseline-proposal.json` and the independent image comparison. Its generator requires exactly the explained frontend drift, unchanged other seven records, identical opening/closing snapshots, exact expected image, all static hashes, unchanged Nginx, expected schema and disabled discovery/queue isolation. It does not edit or suppress a deployment guard. Preserve the original baseline and stopped-attempt evidence.

Before a future worker deployment, obtain explicit authorization, accept this reconciled baseline, coordinate with the active frontend work, select a fresh quiet window and rerun all strict drift, task/backlog, registration, flag, mount, image, rollback and Cloudflare-aware health gates. Any new difference requires reconciliation. Use only the existing approved worker candidate; preserve the new frontend and every unrelated service. No automatic retry or deployment is scheduled.

## Diagnostic limitations and evidence handling

Automatic approval review rejected an earlier broad HTTP batch because GET requests could write Redis/database state. It was not bypassed. Actual production route/middleware source was subsequently audited and only narrower proven read-only static/Games probes were approved and executed. Local diagnostic failures (UTF-8 decoding assertion, HTTP module-name shadowing, and one shell quoting error) were corrected; they are not production failures. The original `safe-http.json` contains local pre-request errors and must not be interpreted as HTTP downtime. Successful HTTP evidence is in `verified-readonly-http.json` and `internal-origin-http.json`.

All new artifacts are local under `ops/frontend-reconciliation-20261018/`. No production deployment, restart, build, database write/migration, discovery activation/task dispatch, queue/schedule change, configuration modification or image overwrite was performed. Normal production logging and scheduled background work continued. Stop here pending explicit authorization.
