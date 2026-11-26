# Donation/PayNow production reconciliation

Prepared 3 October 2026, Asia/Singapore. Final infrastructure snapshot: 2026-10-03T10:45:26.955502+00:00 UTC. **Preparation only; deployed by this task: NO.** No production file/DB writes, container builds/restarts/recreation, migrations, Git commits/pushes/pulls/merges/rebases/resets/cleanup, or Cloudflare/DNS changes were performed. Local analysis copies, tests and this report were created.

## 1. Exact production baseline

**The preflight state supplied in the request changed during this inspection.** The API and frontend were replaced by another process while this task was doing read-only inspection. Docker events and creation timestamps establish replacement; they do not identify the actor or authorization. No deployment operation was issued by this task. Treat the historical and current snapshots separately.

The current baseline is the immutable API/frontend image IDs below plus the captured container source/served artifacts, not either Git HEAD. API source was copied by pinned container ID into `tmp/donations-reconciliation-20261003/current-baseline/api/`; actual Nginx HTML/assets/config into `current-baseline/frontend/`. The pinned identities remained unchanged during capture and final checks. Initial name-based copies in `api-source/` and `frontend-live/` are superseded and must not be used as authoritative evidence.

SHA-256 manifest: `tmp/donations-reconciliation-20261003/evidence/current-baseline-sha256.json`. This covers selected application/build/test source trees and served frontend files; it is not a complete image archive or secret/configuration backup. The image IDs identify the complete immutable images. Production media/private-upload/database volumes were not copied or altered.

## 2. Production Git state

No `/app/.git` exists in the API image. API/frontend images have no source-revision labels. The final Nginx image contains compiled assets rather than a Git checkout. Consequently production branch/HEAD/tracked-modification/untracked-file classification are **unavailable**, not clean and not equal to host HEAD.

Host branch: `codex/otttracker-production-domain`; host HEAD: `aa13a7c57ac6a12cb4c4b8bb0d9ea2c782cbc6c1`. Live remote branch remains `8490053b204e0ba032681bb5486429cab17640c7`; remote default HEAD is `7995c9e2d894054646877526ce6179f0dcad9bb7`. Histories remain 49 local-only / 45 remote-only commits, merge base `84475835509291c959ea1d52583ebbba2d093e60`. Read-only `ls-remote` confirmed remote refs; no fetch or history reconciliation was performed in this task.

The host has 12 tracked modified files and extensive unrelated untracked work. Initial status is `tmp/donation-preparation-git-status.txt`; final status is `evidence/final-git-status.txt`. No initial status entries disappeared. Four unrelated multiplayer files appeared concurrently: `app/api/v1/games_multiplayer.py`, `app/core/multiplayer.py`, `app/models/multiplayer.py`, and `alembic/versions/69b3c3a29ba6_add_multiplayer_games.py`. This task did not create or alter them. They must not be swept into a Donation release. No source changes were made by this preparation task.

## 3. Production containers, images and Compose

| Service | Container ID | Image ID | Health |
|---|---|---|---|
| indian_ott_api | `85387f020416f2fcc65819ff66ebafece3425a1828b8dc535524d6cd16ea8f8a` | `sha256:011a3fa182e58f246fcf186f826478136afe513a593c89dcf59f0f535c05d5e0` | healthy |
| indian-ott-tracker-frontend-1 | `ac90c6f4c98d72e96af69b9cb9fed7cdb76a757538a83992d83eead811072cfb` | `sha256:df7305dc54e10cc4512e4542d38de982c8d716d4c3cfde45d3f6949cd38f2a97` | healthy |
| indian-ott-tracker-worker-1 | `a1d77df6af4e78ad9839ff445e39f5e9f2f78e75444103cf651478987ea776c7` | `sha256:10c027fe626eff18bda91935ed87f29949c2ae2788813b486d7c97e9b424e4dc` | healthy |
| indian-ott-tracker-beat-1 | `64f185d8b89bd473c4d7d01e7fa323269ef1573feb80bbd6f4fc6504fc7f4470` | `sha256:422ce5a2df9e00dbf0e5e5ad4608ebf402d90ec2e47ef08dbb4dd0ec7ae3a404` | healthy |
| indian_ott_postgres | `cc388218ea52319382dea8246471b45cd87860564b18260c28ab121d01e96e93` | `sha256:33f923b05f64ca54ac4401c01126a6b92afe839a0aa0a52bc5aeb5cc958e5f20` | healthy |
| indian_ott_redis | `2427501f88e250cdabade676563a96579207594744fe7da2827893c4c76a0406` | `sha256:e7723ff73d963f5cc6d9c4643ea3d989527a402a319239054e9472a7fb9219a2` | healthy |
| indian_ott_cloudflared | `419f8f5d556e4a45372c20a8bbbfbbcbac19db838e853ce4dbbbc7d58e2a8ace` | `sha256:51c9cefcb4569df44e1ad403ab1d3d8065aa8e84339bcfc6aee75502e1140339` | not-defined |

All seven containers were still running with the same IDs/images at the final check. All available healthchecks were healthy, restart counts zero; cloudflared has no healthcheck. Internal API `/health` returned `{"status":"healthy"}`.

Compose labels identify project working directory `C:\Users\YOUR_USER\Development\indian-ott-tracker` and file `docker-compose.yml`. Sanitized current Compose structure and file hash are in `evidence/compose-structure.json` and `evidence/compose-file-sha256.json`; only environment variable names were recorded. The original resolved YAML at container creation is not embedded in the images and cannot be asserted byte-identical to the current host file. Container mounts and effective image identity were inspected separately.

Current Compose builds API/worker/beat from the repository root and frontend from `frontend/`; API has localhost port 8000, frontend localhost 5173. API/worker use existing media/private-upload volumes, PostgreSQL uses its existing data volume, Redis its existing data volume. The tunnel mounts the existing configuration read-only. No source-code bind mount is present on API/frontend. API source has no `docker diff` changes; Nginx diff consists of startup configuration/cache/PID paths, not HTML/assets. This does not prove historical containers were never manually changed.

## 4. Why the earlier deployment was partial

The earlier preflight independently observed Donate navigation, an actual `/donate` heading, and HTTP 404 for QR/config/history/admin listing. Its API container `ebcd9c1aeeb4349190f8dcacb8c1b95651136484552e34fafe1ac83fcfb54b15` used image `sha256:632a658e34e1c41526a90fad92779d429c236f73f65e4046a7adfd217375e611`, created 1 October at approximately 23:00 UTC. Its frontend container `17ea4c997edb3afb7aefb079785b904bb72fa4f8d175e942498b07e38703fa7b` used image `sha256:52e80c49c60c601df54fa5aa3c0214de0d3d2def71d51ac250a3ea55dc219b70`, created 3 October 10:07:58 UTC / 18:07:58 Singapore.

**Proven failure mechanism: frontend/API version skew.** A newer frontend rendered Donation UI, while the older running API did not serve the three required routes. The frontend also did not serve the QR asset. `docs/cineguess-production-release.md` explicitly records a frontend release using the same `52e80...` image with 19 Games; this ties the affected frontend to that release. It does not prove which source-selection step included Donation code or omitted the QR.

During this inspection, Docker events showed frontend stop/die/destroy and replacement create/start around 10:30:53–10:31:24 UTC. The new API/frontend images were built at approximately 10:28:37 UTC; API container created 10:30:43 UTC, frontend 10:30:53 UTC. They now contain the complete verified candidate. No actor is inferred.

The old API/frontend images now return “No such image” when inspected locally. Their exact source and original build context can no longer be recovered through those image IDs here. Therefore a different source commit, manual copying, build-context exclusion, and asset absence at build time **cannot be individually proved or excluded for that historical build**. The report does not guess. Historical metadata and observations remain in `docs/donations-production-preflight.md`; they are not the current rollback baseline.

## 5. Donation code already live

All 21 candidate files in the matrix match the current image source after CRLF/LF normalization; the PNG matches byte for byte. Production has Donate navigation and route, public PayNow page, Donation API calls, Admin Donations route/UI, QR reference/asset, Support service, request schemas defined inline in `app/api/v1/support.py`, user history and admin list/create/edit/delete routes.

Runtime route registration/dependencies were inspected inside the pinned API container:

- `GET /api/v1/support/config`: public; mounted in runtime OpenAPI: True.
- `GET /api/v1/support/donations/me`: require_user, get_db; mounted in runtime OpenAPI: True.
- `GET /api/v1/support/me`: require_user, get_db; mounted in runtime OpenAPI: True.
- `GET /api/v1/support/history`: require_user, get_db; mounted in runtime OpenAPI: True.
- `GET /api/v1/support/paynow`: require_user, get_db; mounted in runtime OpenAPI: True.
- `POST /api/v1/support/discord/actions`: get_db; mounted in runtime OpenAPI: True.
- `GET /api/v1/admin/support/contributions`: get_db, require_admin_session; mounted in runtime OpenAPI: True.
- `DELETE /api/v1/admin/support/contributions/{public_id}`: require_same_origin, get_db, require_admin_session; mounted in runtime OpenAPI: True.
- `GET /api/v1/admin/support/overview`: get_db, require_admin_session; mounted in runtime OpenAPI: True.
- `POST /api/v1/admin/support/users/{user_id}/eligibility`: require_same_origin, get_db, require_admin_session; mounted in runtime OpenAPI: True.
- `GET /api/v1/admin/support/users/{user_id}`: get_db, require_admin_session; mounted in runtime OpenAPI: True.
- `POST /api/v1/admin/support/users/{user_id}/contributions`: require_same_origin, get_db, require_admin_session; mounted in runtime OpenAPI: True.
- `PATCH /api/v1/admin/support/contributions/{public_id}`: require_same_origin, get_db, require_admin_session; mounted in runtime OpenAPI: True.

History requires the current authenticated user, is scoped to that user, omits administrative/private fields and returns private/no-store caching. Admin endpoints require the admin session guard; mutating endpoints enforce same-origin. These conclusions combine inspected current source and isolated tests, not authenticated production CRUD.

## 6. Missing components and current live results

**Missing Donation runtime files/endpoints/assets: none found.** The previous 404 findings are historical and no longer describe the pinned current baseline.

- Homepage: HTTP 200.
- `/donate`: HTTP 200; actual “Support OTTTracker” page rendered while logged out.
- `/donations/paynow-qr.png`: HTTP 200, `image/png`, 53,498 bytes; SHA-256 `9fc9e8e1b7241b153bbc9af1f2fc8add6b1e70cf2b76ab55dbf0247d3805b0ba`, identical to the verified local asset. No QR modification, regeneration, re-encoding or payload logging occurred.
- `/api/v1/support/config`: HTTP 200; correct local QR reference, neutral instructions, no recipient label required.
- `/api/v1/support/donations/me`: HTTP 401 when logged out.
- `/api/v1/admin/support/contributions`: HTTP 401 when logged out.

Public `/health` returned SPA HTML and must **not** be treated as API health evidence; API health was verified internally at port 8000.

## 7. Four-state Donation comparison

SHA values below are shortened stored-byte fingerprints, not commit IDs. Full hashes are in `evidence/four-state-comparison.json`. Textual production-target equality is evaluated after newline normalization; differing raw text hashes can reflect CRLF/LF. PNG equality is exact and independently checked from live HTTP. Production frontend source was captured from the API image, then independently tied to the actual served frontend by the matching isolated rebuild in section 15.

| File | Local worktree SHA-256 | Local HEAD SHA-256 | Remote SHA-256 | Production | Action |
|---|---|---|---|---|---|
| `.env.example` | `ce7ce367020b` | `283155fc3de4` | `9fe176ea6519` | Matches target | None |
| `app/api/v1/support.py` | `9885530f3197` | `b9090779589d` | Absent | Matches target | None |
| `app/config/settings.py` | `3708bcff13e2` | `e56eba4b81d5` | `06bcb2a84dbf` | Matches target | None |
| `app/services/support.py` | `bd707d127f9f` | `f0eefc151b0d` | Absent | Matches target | None |
| `app/models/support.py` | `0b73dfdfe090` | `0b73dfdfe090` | Absent | Matches target | None |
| `alembic/versions/c2d3e4f5a6b7_add_auth_tokens_and_support.py` | `54f915a331c6` | `54f915a331c6` | Absent | Matches target | None |
| `frontend/src/app/App.jsx` | `385037fc3243` | `55e5b551314d` | `e03778dd8ebd` | Matches target | None |
| `frontend/src/app/App.test.jsx` | `dafb5acd6fc6` | `37d1d2ba42b7` | Absent | Matches target | None |
| `frontend/src/pages/Admin.jsx` | `ae176cedbb19` | `511e7ba25e25` | `319914fc1384` | Matches target | None |
| `frontend/src/pages/Donate.jsx` | `3f2689bcbf7e` | Absent | Absent | Matches target | None |
| `frontend/src/pages/Donate.test.jsx` | `1895458ed4ff` | Absent | Absent | Matches target | None |
| `frontend/src/services/privateRoutes.js` | `cccc8bb2d0a1` | `79eb8e325560` | Absent | Matches target | None |
| `frontend/src/styles.css` | `7a70509ab683` | `360e5647ecc1` | `4f4281503470` | Matches target | None |
| `frontend/public/donations/paynow-qr.png` | `9fc9e8e1b724` | Absent | Absent | Matches target | None |
| `tests/test_donations.py` | `f6232df1c586` | Absent | Absent | Matches target | None |
| `tests/test_auth_email_support.py` | `2d751717ca2b` | `a87a80a601e9` | Absent | Matches target | None |
| `scripts/donations_local_preview.py` | `ab4c6f07ca77` | Absent | Absent | Matches target | None |
| `scripts/donations_browser_smoke.cjs` | `f4c83eb0fc70` | Absent | Absent | Matches target | None |
| `frontend/vite.donations-local.config.js` | `356724d63bb8` | Absent | Absent | Matches target | None |
| `docs/donations-local-readiness.md` | `d3c9c273f448` | Absent | Absent | Matches target | None |
| `docs/paynow-qr-readiness.md` | `f3d8abda575e` | Absent | Absent | Matches target | None |

The existing Support model and migration are comparison dependencies, not newly required edits. `app/main.py` and `app/models/__init__.py` are shared Games registration files protected below; they need no Donation patch. The earlier preflight report and this reconciliation report are local evidence rather than runtime changes.

## 8. Games preservation

The captured production source contains 46 identified Games source/test/registration files listed below; all match the current worktree after newline normalization. Forty-four are absent from both local HEAD and the inspected remote branch. `app/main.py` and `app/models/__init__.py` exist in Git but production includes Games registration. Shared `frontend/src/app/App.jsx`, `frontend/src/pages/Admin.jsx`, `frontend/src/styles.css` and `frontend/src/services/privateRoutes.js` also contain routing/navigation/styles/security behavior that must be retained as complete production-based files.

```text
frontend/src/games/arcadeEngines.js
frontend/src/games/ArcadeGame.jsx
frontend/src/games/ArcadeGame.test.jsx
frontend/src/games/ArcadePassport.jsx
frontend/src/games/audio.js
frontend/src/games/BlockKey.jsx
frontend/src/games/BubbleShooter.jsx
frontend/src/games/catalogue.js
frontend/src/games/challengeEngines.js
frontend/src/games/cineguess.css
frontend/src/games/CineGuess.jsx
frontend/src/games/CineGuess.test.jsx
frontend/src/games/cineGuessData.js
frontend/src/games/ColorSort.jsx
frontend/src/games/engine.js
frontend/src/games/FarmBuild.jsx
frontend/src/games/featuredArt.js
frontend/src/games/featuredBalance.test.jsx
frontend/src/games/featuredEngines.js
frontend/src/games/featuredEngines.test.jsx
frontend/src/games/FruitMerge.jsx
frontend/src/games/gameApi.js
frontend/src/games/GameArt.jsx
frontend/src/games/GameLayout.jsx
frontend/src/games/GameLayout.test.jsx
frontend/src/games/gameLogic.test.jsx
frontend/src/games/games.css
frontend/src/games/mastery.js
frontend/src/games/mastery.test.jsx
frontend/src/games/physicsEngines.js
frontend/src/games/PixelArt.jsx
frontend/src/games/progress.js
frontend/src/games/progress.test.jsx
frontend/src/games/puzzleEngines.js
frontend/src/games/remix.js
frontend/src/games/remix.test.jsx
frontend/src/games/remixCatalogue.js
frontend/src/games/scenery.js
frontend/src/games/Snake.jsx
app/api/v1/games.py
app/models/game.py
app/main.py
app/models/__init__.py
frontend/src/pages/Games.jsx
frontend/src/pages/Games.test.jsx
alembic/versions/d2e3f4a5b6c7_add_games_leaderboards.py
```

Also preserve captured `tests/test_games.py`, Games preview/configuration helpers where present, and all unrelated production source/build/public files by using the whole captured production application/build source as the future base. Exact Games fingerprints are in `evidence/games-preservation.json`; do not recreate them from a Git archive that lacks the 44 files. The live Games page renders 19 games including CineGuess OTT. Neither scores nor game records were modified.

## 9. Database compatibility

**MIGRATION_REQUIRED = NO.** A production connection explicitly executed `SET TRANSACTION READ ONLY`, inspected metadata, queried only `alembic_version`, and rolled back. No user/donation rows were read or changed. Revision is `d2e3f4a5b6c7` (existing Games revision).

`support_contributions`, `support_audit_logs`, `support_profiles` and required user authentication columns exist. Contributions have non-null user ID, `NUMERIC(12,2)` amount, currency/date/method/status and private reference/note fields, unique public ID, required indexes, users FK with RESTRICT, positive amount check and all five allowed statuses. Audit logs have the expected user/contribution FKs and source constraint; profile columns/FK exist. Metadata matches the reused Support model. Full schema evidence is `evidence/current-schema-routes.json`.

Do not run the existing Support migration, create a new migration, downgrade Games or restore a database for this Donation reconciliation. The migration-roundtrip test was explicitly deselected in this task to honor “do not run migrations.”

## 10. Configuration

**New required production configuration: none.** Effective runtime defaults are `/donations/paynow-qr.png`, neutral instructions and an empty optional recipient label. Existing authentication/DB/session configuration is reused. No recipient-name variable is needed; no donation-specific secret or payment processor integration is required. The verified QR expires 31 December 2026; keep this documented operational date. No secret values or decoded payment payload were recorded.

## 11. Exact minimum Donation patch

Actual pinned production is the base and verified local Donation implementation is the target. The exact runtime difference is **zero files / empty patch**.

- REQUIRED BACKEND: none.
- REQUIRED FRONTEND: none.
- REQUIRED STATIC ASSETS: none; verified PNG already present and live.
- REQUIRED CONFIG: none.
- DOCUMENTATION ONLY: this reconciliation report and sanitized local evidence.
- ALREADY PRESENT: all 21 matrix files, including existing schema dependencies, tests and readiness documentation.
- NOT REQUIRED FOR RELEASE: Git divergence repair, Games/multiplayer work, development preview/smoke harnesses and test files as production changes, or any migration.

Machine-readable empty patch specification: `evidence/minimum-donation-patch.json`. Do not create a redundant commit/deploy to manufacture a patch when current production already matches the target.

## 12. Proposed safe release method — not executed

For the **current** baseline, take no deployment action. Finish any separately authorized authenticated production verification, and coordinate with the process that replaced production before considering another release.

If a fresh, stable future snapshot shows a real Donation difference:

1. Pin and re-inspect the actual container/image identities; stop if they change during preparation. Confirm no concurrent deployment. Record host dirty state without modifying it.
2. Capture the actual immutable API application/build source and frontend served artifacts/config. Verify source-to-artifact reproduction and protect the whole production source, especially the 46 Games files and shared files. Do not use either Git branch as the baseline. Resolve any missing build-source provenance before building.
3. Compute a new explicit Donation-only difference against the verified target. Merge only necessary Donation hunks into shared production files; never replace shared files with older Git versions. Include the unchanged verified QR only if absent/different. Require the exact PNG hash above. Stop on other differences.
4. Complete and verify rollback preparation in section 13 before touching production. Use an isolated staging tree outside the dirty checkout as Docker build context. Preserve dependencies, build args, Dockerfiles and Nginx config from the proven production baseline. Keep protected/non-Donation file hashes unchanged.
5. Run isolated Donation/Support frontend/backend tests, production build and read-only smoke tests. Confirm no schema/config change is required. Review the complete staged diff and file allowlist. Any missing source provenance, schema mismatch or unexplained artifact change is a stop condition.
6. Build only an affected API and/or frontend image under dedicated release tags; record immutable resulting IDs. Use the repository's existing Compose mechanism with an explicit image override and `up -d --no-deps --no-build --wait` for **only** those affected services, preventing implicit rebuild or dependency recreation. This is a proposed future command, not authorization or an executed action in this task.
7. Verify live endpoints/navigation/QR hash/mobile, private history and admin access with existing authorized test sessions, without unsolicited production records. Verify all protected service IDs/health and existing feature navigation. Stop and use the prepared application-image rollback if acceptance fails; no speculative production repair.

No pull/merge/rebase/reset/checkout, dirty-tree build, broad Compose rebuild, worker/beat recreation, database migration, or DNS/tunnel configuration change belongs to this procedure.

## 13. Exact rollback design — not executed

No rollback is needed for this task. A future release must preserve a **fresh** pre-release pair of API/frontend image IDs; the pair in section 3 is the current reference. Old preflight IDs are unavailable locally and are not a usable rollback guarantee.

Before a future release, securely retain the pinned images through verified `docker image save` archives (and stable rollback tags if used), with SHA-256 checksums, in a protected backup location. Confirm archives are readable and exact image IDs can be restored without relying on registry tags/network. This archive/tag action was not performed here.

Retain a protected copy of the effective Compose YAML/overrides, project name, ports, networks, commands, healthchecks, mounts and runtime configuration; `.env`/secret material must stay access-restricted and out of reports/logs. Capture host HEAD/branch/status and all uncommitted production baseline source, including Games and shared files. The analysis copies here are **not** a complete verified rollback package.

For the current empty patch, files to replace/back up for a surgical patch: **none**. If a future diff is nonempty, the backup allowlist must exactly equal its changed files, including previous existence/absence, permissions and SHA-256. Potential Donation runtime files are `app/api/v1/support.py`, `app/services/support.py`, `app/config/settings.py`, `frontend/src/pages/Donate.jsx`, shared `frontend/src/app/App.jsx`, `frontend/src/pages/Admin.jsx`, `frontend/src/services/privateRoutes.js`, `frontend/src/styles.css`, and `frontend/public/donations/paynow-qr.png`; back up only those actually changed plus any separately proven required runtime file. Preserve the complete Games baseline independently.

Prepare a rollback Compose override mapping each **affected** service to its saved pre-release immutable image ID with `pull_policy: never`. For a future API+frontend release, rollback uses the same project/base Compose plus this override and `up -d --no-deps --no-build --wait api frontend`; if only one service changed, target only that service. Verify resulting image IDs, health, routes, QR/previous behavior and unaffected container IDs. If surgical host files were altered, restore only the recorded changed-file set from the exact backup (including removing only specifically recorded newly added files); never reset/clean the repository or overwrite unrelated work. Restore build sources in isolation, not by replacing the dirty checkout wholesale.

Leave worker, beat, PostgreSQL, Redis, media/private-upload volumes and tunnel untouched. Record worker/beat image IDs even though unaffected. No database restore, downgrade, migration or destruction is part of rollback. If image archives/configuration cannot be proven recoverable, do not release.

## 14. Required service rebuild/restart

Current minimum patch: **none**. No services need rebuilding or restarting. If a future nonempty Donation patch changes only API code, update only API; if only frontend/static files, update only frontend; if both, only those two. Worker/beat use separate older images and are not required for Donation endpoints; do not update them merely to align image versions.

## 15. Verification against production baseline

- Backend: **27 passed, one migration test deselected**, against the pinned production-source copy using disposable in-memory SQLite and unreachable test Redis. Tests cover admin CRUD/audit, every admin method's logged-out/normal-user denial, private history/user isolation, cache policy, exact multi-currency totals, validation, cross-origin mutation rejection and public QR configuration. No production DB/session records were changed.
- Frontend: **15 passed** (14 App/Donate tests plus one existing Support regression test), against the copied production source and existing local test dependencies.
- Production frontend build: passed on the captured source using current public Compose build args, processed in memory without dumping resolved configuration. **All 37 generated files match served production byte for byte**; the sole served-only `50x.html` is the Nginx base-image error document and is absent from Vite output. This ties the captured frontend source/build configuration to the actual deployed artifacts. It does not prove a Git commit or reproduce the original Node/Docker dependency environment bit for bit.
- Live read-only GET evidence is in `evidence/live-read-only.json`; real `/donate` DOM and QR inspected through browser tools.
- Live logged-out Donate checked at **320, 375, 390, 430, 768, 1024 and 1440px**: Donate navigation visible/in viewport; no horizontal overflow; QR loaded at 365×365 native dimensions and remained square; no personal/masked phone text observed. Mobile screenshot showed sharp, undistorted QR and wrapped navigation.
- Existing navigation reached Discover, Search, OTT, OTT Calendar, Games and Request Movie. Discover loaded 24 movie links, OTT 46 and calendar 51; Games rendered its 19-game catalogue; Search and Request Movie forms rendered. This is a read-only render/navigation smoke test, not gameplay, submitted search/request processing, or production record mutation.
- Browser captured no warning/error console entries during these checks. Logged-in donation history, authenticated production admin UI/CRUD and real normal-user production denial **were not exercised**; their current-source isolated test evidence is separate from live verification.
- Final pinned container IDs/images stayed unchanged from capture; all available service healthchecks healthy. QR was neither decoded again nor modified.

## 16. Remaining risks and warnings

Concurrent external production replacement and four new host multiplayer files mean the environment was not frozen at task start. Future actions must take a fresh stable baseline. Original image commit/branch provenance and historical QR omission cause are unavailable. The removed old images cannot support rollback without an existing verified archive. Current source fingerprints and reproducible frontend artifacts provide a known filesystem/image baseline, not a reconciled Git history.

Authenticated production workflows remain unverified. Isolated tests use local dependencies and SQLite, not an exact original production build environment/PostgreSQL execution environment. No complete rollback archive or secret/configuration backup was executed. OpenAPI generation emitted an existing duplicate crawler-operation-ID warning; backend tests emitted Starlette/httpx and HTTP-422 deprecation warnings. These did not fail tests. An initial local test-log write had a Windows encoding error; corrected locally, build evidence completed, production unaffected. An initial sandbox Docker read was denied; authorized read-only inspection then succeeded through normal escalation. No auto-review rejection or production mutation occurred.

## 17. Release decision

**SAFE TO PERFORM SURGICAL DONATION RELEASE: NO — no release should be performed against this snapshot.** The current production already matches the verified candidate, so there is no Donation patch to deploy. Releasing would be redundant while concurrent activity and authenticated verification/provenance limits remain. The correct current operation is no-op; any future nonempty patch needs fresh pinned evidence and a verified rollback package.

**CURRENT INFRASTRUCTURE STATUS: HEALTHY.** Current public Donation/QR checks pass. Authenticated production end-to-end signoff remains pending. This preparation task did not deploy.
