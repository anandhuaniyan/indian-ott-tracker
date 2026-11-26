# Read-only production/homepage reconciliation — 2026-10-16

> FOLLOW-UP: the user subsequently authorized incident closure and read-only poster planning. Homepage deployment is now closed; all earlier candidates are obsolete. See [closure and poster recovery report](homepage-closure-poster-recovery-20261016.md). No implementation or production mutation was authorized by that follow-up.

## Decision

Reconciliation complete. **Do not deploy the corrected October 15 homepage candidate.** Current production already contains its homepage fixes and additional changes that the candidate would revert. No implementation or deployment is proposed merely to reapply those fixes. Stop here pending approval for any subsequent work.

This supersedes the earlier deployment-stop report's uncertainty about what the replacement images contain. The replacement release was not deployed by this reconciliation or the stopped homepage attempt.

No builds, deployments, container creation/replacement/restarts, image tags/removals, configuration changes, migrations, rollback, or database writes were performed. Local evidence and analysis scripts were generated under `ops/homepage-reconciliation-20261016/`.

## Exact running release

Project: `indian-ott-tracker`; network: `indian_ott_network`. Current Compose labels reference the base `docker-compose.yml`, rather than the earlier release overlay chain.

- API `indian_ott_api`: `sha256:168e63d6de2c9a927c5ce66610ed2202acc9f5e64fa64bf58c9615588d534562`
- Frontend `indian-ott-tracker-frontend-1`: `sha256:78b0b27e04e9da08c36f5cc3654a7f95e240d2ddaf9e744a42974c50372031f0`
- Worker `indian-ott-tracker-worker-1`: `sha256:34261293c09a0d3c3fc0377843928e1399b3d053fae668b769c314600d80c5f0`
- Beat `indian-ott-tracker-beat-1`: `sha256:662f023d5bf5f04dc2625b8900d1411f7c1f973a06ef7c3f7beccd3109f76192`

The backend images were created at 2026-10-15 23:35:54 UTC (October 16 07:35:54 Singapore); frontend at essentially the same time. Applications started around 07:36 Singapore. These images have no Git revision label and no repository history. An exact clean commit cannot be assigned honestly.

Workspace HEAD is `aa13a7c57ac6a12cb4c4b8bb0d9ea2c782cbc6c1`, but production contains substantial changes outside that commit. Comparing 516 selected source/config files against the workspace gives **515 byte-identical and one different** (`docker-compose.yml`). Against HEAD: 88 byte-identical, 142 differing only in line endings, 35 changed, and 251 paths absent from HEAD. A dirty workspace content snapshot, not HEAD alone, describes this release.

API, worker, and beat have identical hashes for all **593 compared source/config/frontend files**, and identical **97 installed top-level Python distribution versions**. Their image IDs differ, but their inspected application source is identical. No application source bind mounts exist; Docker filesystem diffs for these three containers are empty. Thus extracted source represents image code, not an unseen writable source override. Frontend assets and nginx configuration were independently compared with its immutable image; they match despite Docker reporting the configuration path as changed.

Evidence: `runtime-before.json`, `images.json`, the three `*-manifest.json` files, `comparison.json`, and `frontend-immutable-comparison.json` in the evidence directory. File manifests provide content identities where revision provenance is unavailable.

## Candidate comparison and preservation requirements

Latest corrected candidates examined, without rebuilding or running them:

- API `sha256:58c8bd4a127b597b8ad5b44dab5d9b2512d4fd72438af3d12696efe4f1e18ec8`
- Frontend `sha256:bc783fa89d7d7764ab25da1abe1b6cb5871e7b4cf0df2321b2e69c7e15b5ee07`
- Candidate label: `homepage-20261015-225200ed6774-links2`.

All earlier movie-card packaging candidates remain unsuitable. The latest corrected candidate fixes the custom-element bug, but is now stale relative to production.

### Backend

Of 273 compared candidate/backend files, 268 match byte-for-byte, two differ only in line endings (`app/api/v1/public.py`, `app/main.py`), and three contain source changes:

1. `app/services/instagram/publishing.py`: production tolerates a missing OTT record when determining a date, uses provider or `OTT` for platform, sanitizes title/platform/genre hashtags with a regular expression, and omits empty hashtags. Preserve these fixes.
2. `app/models/__init__.py`: the same five Dream Cast imports moved to the beginning. Preserve the current import organization unless separately reviewed.
3. `release_start.py`: candidate uses a c13 schema guard without running migrations; the production copy contains an older c12-only guard. **That file is not the active production API launcher.** Current API command instead runs `alembic upgrade head` before uvicorn. Do not invoke the stale launcher, and do not reuse the current migration-running command in a future release whose authorization prohibits migrations. A c13-aware, no-migration startup must be explicitly qualified before any later deployment.

No actual installed Python dependency version differences were found between candidate and current API/worker/beat. Requirements match. Vendored package metadata was excluded from installed-distribution comparisons. Frontend package and lock source match the workspace; the final frontend image does not establish every detail of its Node build environment.

### Frontend and nginx

Current compiled module graph contains 49 modules versus 42 in the candidate. Current assets number 75 versus 301 candidate files; these are different builds with different chunk names, not a reason to copy candidate assets over production. Of common filenames, 19 match and index.html differs. Graph comparison found these additional current routes:

- `/readers-corner`
- `/readers-corner/:slug`
- `/readers-corner/:slug/read/:chapterId`
- `/admin/readers-corner`
- `/admin/instagram`

Production also includes the expanded Farmstead Valley build: eight contracts, a 36×26 map, village market/orchard/riverside content, fit/enlarge controls, following the farmer, and visitor pause behavior. Candidate's older FarmBuild would lose these changes. Static route/code presence was checked; no game session or administrative operation was started.

Preserve Dream Cast, existing games/chess/sequence, Reader's Corner, Instagram integration, OTT reconciliation, and the complete current asset graph. Do not treat the homepage candidate as a full replacement release.

Current nginx adds credential-safe access logging that excludes query strings and sensitive request context, normalized callback logging, an Instagram OAuth callback proxy location, reader crawler rendering, and reader sitemap routing. These would be reverted by candidate configuration. Current error logging is disabled to `/dev/null`; review that observability choice separately without exposing callback credentials.

Current Permissions-Policy uses `microphone=()` where candidate used `(self)`. This may affect game voice functionality; runtime microphone behavior was not tested or permissions requested. Do not silently change this security policy as part of homepage work.

Evidence: `candidate-to-production.diff`, `nginx-comparison.diff`, `frontend-graphs.json`, and locally formatted compiled modules.

### Environment and Compose

Comparison with the retained homepage baseline used value hashes, without publishing secret values:

- API's 79 environment values and frontend's six values match the baseline.
- Worker and beat add `META_ENABLED`, `META_FACEBOOK_PAGE_ID`, and `META_EXPECTED_INSTAGRAM_ACCOUNT_ID`.
- Beat's `META_APP_SECRET` value also changed. Its intended rotation/provenance is unknown; do not restore an old secret.
- PostgreSQL, Redis, and cloudflared environment values match the retained baseline.

Preserve current account pinning, scheduling, service identities, mounts, network, and secrets. Current baked Compose includes `cloudflared` under the optional `tunnel` profile; the workspace's one source/config mismatch removes that profile line. That workspace proposal is not proof of deployed configuration and must not be swept into a homepage release.

## Homepage fixes already present: code and live evidence

Affected path: browser homepage → `/api/v1/home` → `app/api/v1/public.py`; View More uses the discover listing path `/api/v1/discover` and shared listing/ranking helpers. Frontend affected sources are `frontend/src/components/ui.jsx`, `frontend/src/pages/Public.jsx`, and `frontend/src/styles.css`.

Production `public.py` matches the corrected candidate apart from line endings. Baked homepage/card/style source matches the approved workspace changes:

- Popular order uses popularity descending with NULLS LAST; vote count descending NULLS LAST and descending movie ID provide consistent tie ordering.
- Full release dates and real IMDb values are serialized/mapped rather than replaced with synthetic values.
- Movie cards render actual anchors, with artwork fallback handling.
- Rails constrain width/min-width, retain horizontal overflow scrolling, and expose named keyboard-focusable regions.

Fresh public homepage API checks covered **17 selections** (All plus 16 enabled language codes). Every Popular ID list matched the current View More ranking helper executed inside an explicitly **PostgreSQL READ ONLY** transaction. NULL-popularity tail records were confirmed in the database. For all 12 default Popular cards, API poster path, effective release date, IMDb rating, and popularity matched actual PostgreSQL values, with **zero mismatches**.

Live refreshed browser examples:

- `/movies/29556`: Spider-Man: Brand New Day, `2026-07-30`, IMDb 8.1; image decoded at 500 px natural width.
- `/movies/40116`: Resident Evil, `2026-09-17`, IMDb 7.8; image decoded at 500 px.
- `/movies/29567`: Insidious: Out of the Further, `2026-08-21`, IMDb 6.2; image decoded at 500 px.

Cards were actual `a.card` elements; zero `w.card` custom elements were present. Links' destinations were inspected without opening detail pages.

Browser viewport checks at 320, 375, 768, 1024, and 1440 pixels found no document horizontal overflow. Card width remained 145 px. The first rail had `overflow-x: auto`, scroll width 1924 px, and respective client widths 273, 328, 692, 927, and 1313 px. ArrowRight on the named Popular movies region produced a positive horizontal scroll offset. No warning/error console entries were returned for the refreshed homepage. Temporary viewport override was reset.

These measurements establish the corrected layout and keyboard response, not exhaustive touch-device or all-feature certification. All language responses were checked through the public homepage API; all 17 controls were not individually clicked in this browser session.

### Read-only verification boundary

Automatic approval review rejected the initial proposed live listing probe because listing requests can create pagination snapshot records. It was not executed. The safe replacement used only live homepage GETs and invoked the existing listing query helper in a transaction that PostgreSQL forbids from writing, followed by rollback. No public discover/detail/Dream Cast listing navigation was performed. Therefore HTTP-level discover pagination and detail-page navigation are **not** newly certified by this reconciliation; ranking parity is verified at the shared query layer.

The earlier 35 backend/49 frontend/emitted-card test results belong to the previous candidate qualification, not a fresh test run against all current production changes. No such claim is made here. Future implementation must rerun and broaden tests against its exact release artifacts.

Evidence: `live-home.json`, `live-verification.json`, `verify_live.py`, live browser DOM/layout observations.

## Database and artwork: remaining independent incident

Database was healthy, with schema revision `c13a2026dream`, 48,577 movies, and 10 users at the read-only observation. This confirms current counts and readable metadata, not a historical checksum of every user/rating/admin/availability record.

Current storage inspection found:

- 118,887 non-null artwork local-path references; **118,336** referenced local files absent.
- 9,825 primary poster paths under `/media/`; **9,647** absent.

These are reference counts, not necessarily distinct physical files. Existing remote posters can still load, as the live Popular examples demonstrate. Missing files behind real local paths are a storage incident, distinct from missing metadata or the now-fixed card mapping. Do not conceal it with invented dates/ratings or generic artwork.

The canonical PostgreSQL volume retains its July 26 creation date, while canonical media/private volumes were created anew October 16 around 07:36 Singapore. A new anonymous Redis volume also exists. Consequently **do not claim all historical media/private/Redis state was preserved** merely because PostgreSQL survived. This task made no writes and did not attempt restoration.

## Why production changed

The following combines retained local incident evidence with fresh immutable image/container inspection. Times below are October 16 Singapore time:

1. Windows booted around 07:03:42; Docker processes started around 07:26 with Docker auto-start enabled.
2. Retained Docker daemon records show Compose v5.5.1 deleting/replacing prior application containers around 07:26. A temporary API replacement exited 255 fifteen times between approximately 07:26:23 and 07:32:18, then was removed.
3. Around 07:35:27 retained daemon records show Compose volume DELETE requests for canonical private/media/PostgreSQL names. HTTP outcome bodies/statuses were not retained. Fresh media/private volume creation timestamps confirm their replacement; the older PostgreSQL volume survived. References from recovery containers are a possible explanation, not proven causation.
4. New app images were built around 07:35:54 and app containers started around 07:36 with base-only Compose labels. Their near-exact correspondence to the dirty workspace supports a broad workspace rebuild, rather than deployment of the approved homepage candidates.
5. Retained incident reporting notes untimestamped shell history containing `docker compose down -v`, volume pruning, and `docker compose up -d --build`. This corroborates the mechanism but does not independently identify the actor or precise command times.
6. Tunnel creation/dependency failure and the optional tunnel profile left public access down. A separate authorized incident action started only the existing tunnel around 09:32:59; retained reporting records four QUIC connections and a subsequent health observation.

**Confirmed:** broad Compose replacement/rebuild, different images/config provenance, new media/private volumes, old PostgreSQL volume retained, and current homepage fixes included. **Unknown:** exact failed API traceback, why exit 255 occurred, operator identity, full command chronology, and whether every lost media/private file is recoverable. No evidence justifies claiming OOM or migration failure as the cause.

Sources: `docs/production-outage-root-cause-20261016.md`, `docs/api-exit255-investigation-20261016.md`, `docs/production-media-investigation-20261016.md`, `docs/media-recovery-pilot-20261016.md`; retained `ops/outage-20261016/windows-startup.json`, `daemon-mutations.json`, `volume-delete-events.json`, and `followup/api-daemon-evidence.jsonl`. The reported recovery pilot restored zero files; it failed before download. Historical incident actions are not actions of this reconciliation.

## Recommended safe next steps — approval required

1. **No homepage deployment now.** Retain the current release; reject both old packaging candidates and the latest corrected-but-stale full candidates as production replacements.
2. Establish a reviewable source baseline from current extracted code, compiled frontend graph, nginx, dependency lock files, sanitized runtime configuration, and manifests. Commit intentionally reviewed source in a clean branch; do not identify dirty HEAD as the release. Resolve the single Compose source mismatch explicitly. Preserve newer features and Instagram fixes.
3. Separate missing-media recovery from application code. First inventory and preserve current volumes and locate trustworthy backups; propose a bounded, manifest-based restoration with verification. No broad metadata imports, overwrites, path rewrites, or database migrations. Approval is required before restoration or any production mutation.
4. If a real code delta remains after review, implement it locally on that reconciled baseline. Separately qualify a c13-aware startup that does not run migrations. Review microphone policy and logging observability as explicit scope decisions, not incidental homepage changes.
5. Run at least the 35 backend and 49 frontend regression cases plus emitted-anchor checks, ranking ties/NULLs, 17 filters, metadata/artwork cases, responsive widths, and rail keyboard/touch checks. Add focused coverage for retained Instagram changes and Reader's Corner/Farmstead routes. Qualify the **exact immutable images** proposed for release, including nginx routes and headers.
6. Future preflight must compare against newly approved current IDs above, current configuration hashes, volume identities and c13 schema—not the pre-outage baseline. Any intervening drift requires another stop/reconciliation. Capture backups and prepared rollback commands before approval; do not execute them now.
7. Only after explicit deployment approval, release necessary API/frontend services with exact image references, no builds during production rollout, no migrations, no dependency recreation, no volume operations, and no worker/beat/PostgreSQL/Redis/tunnel restart. If no functional delta remains, skip release entirely.
8. A future rollback baseline should be the **current** API `168e63…` and frontend `78b0b2…`, with the reconciled configuration. Never restore the stale homepage candidates or silently revert worker/beat secrets/features. Rollback remains an approval-scoped future operation.
9. Future live qualification must cover real navigation/discover pagination with an explicitly accepted write boundary or an isolated qualification environment, 17 filters, metadata, available artwork, keyboard/touch rails, five widths, critical retained routes, and at least ten minutes of health/error/restart monitoring. This reconciliation is not that deployment certification.

## Final preservation check and limitations

At 07:11:26 UTC (15:11:26 Singapore), final inspection matched the beginning of this task for **all eight observed containers**: IDs, image IDs, start times, restart counts, full configuration hashes, host configuration hashes, mounts, and network attachments. API/frontend/worker/beat/PostgreSQL/Redis were healthy; cloudflared and Discord were running without Docker health checks. No competing container replacement or configuration drift was observed during this task.

Evidence: `runtime-after-check.json`. Active services may independently continue their ordinary scheduled work; this was not a database freeze or exhaustive historical preservation audit. Ten-minute post-deployment monitoring was not performed because no deployment occurred.

Overall classification: the original regression involved frontend presentation and backend ranking; those code corrections are now present in the externally rebuilt production release. Remaining missing local artwork is primarily a **storage/data-availability incident**, and the lack of release provenance/configuration discipline is a separate deployment risk. Stop after this report and await user approval.
