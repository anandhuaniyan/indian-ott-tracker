# Request Movie production release - 2026-10-05

Released using the established immutable-image overlay and explicit canonical Compose procedure. No Git commit or push was made. Production has image release identities rather than a new Git SHA; Git HEAD remains aa13a7c57ac6a12cb4c4b8bb0d9ea2c782cbc6c1.

```text
PRECHECK:
CORRECT_PROJECT_DIRECTORY: YES - C:\Users\YOUR_USER\Development\indian-ott-tracker
CURRENT_BRANCH: codex/otttracker-production-domain
PRE_DEPLOY_SHA: aa13a7c57ac6a12cb4c4b8bb0d9ea2c782cbc6c1 (Git HEAD, unchanged)
TARGET_RELEASE_SHA: API sha256:7ede5a18d56af55fb9b0614d9709199f523343e1a4eb7bffbf883e5a6ec1a275; frontend sha256:021bd007fdd3089f2c25efd0c1b66d6aeb0cc863abc3a758e4f87015f0459ff1
UNRELATED_WORKTREE_CHANGES_PRESERVED: YES
RELEASE_DIFF_CLEAN: YES

DATABASE:
ORIGINAL_PRODUCTION_DB_CONFIRMED: YES
DATABASE_MIGRATION_REQUIRED: NO
PRODUCTION_DATA_PRESERVED: YES

TESTS:
FRONTEND_TESTS: PASS - 431 tests, 36 files, exact isolated release source
REQUEST_BACKEND_TESTS: PASS - 65 tests inside the exact API image; 7 additional Discord tests PASS
PRODUCTION_BUILD: PASS
KNOWN_PINTEREST_FAILURES_UNCHANGED: YES - no affected source changed; full suite not rerun this deployment

DEPLOYMENT:
DEPLOYMENT_COMPLETED: YES
DEPLOYED_SHA: API sha256:7ede5a18d56af55fb9b0614d9709199f523343e1a4eb7bffbf883e5a6ec1a275; frontend sha256:021bd007fdd3089f2c25efd0c1b66d6aeb0cc863abc3a758e4f87015f0459ff1
FRONTEND_UPDATED: YES
API_UPDATED: YES

PRODUCTION_SERVICES:
POSTGRES: HEALTHY
REDIS: HEALTHY (PONG)
API: HEALTHY
WORKER: HEALTHY
BEAT: HEALTHY
FRONTEND: HEALTHY
CLOUDFLARED: RUNNING (no Docker healthcheck)

LIVE QA:
NORMAL_SEARCH_REQUEST_VISIBLE: YES
DEEP_SEARCH_REQUEST_VISIBLE: YES
LIVE_SEARCH_REQUEST_VISIBLE: YES
LOCAL_MOVIE_REQUEST_VISIBLE: YES
ALREADY_IN_LIBRARY_PRESERVED: YES
OPEN_LOCAL_MOVIE_PRESERVED: YES
NON_LIBRARY_MOVIE_REQUEST_VISIBLE: YES
MOBILE_375_PASS: YES
DESKTOP_1440_PASS: YES

WORKFLOW:
LOCAL_LIBRARY_MOVIE_CAN_BE_REQUESTED: YES - exact deployed-image tests; production form opening verified
DUPLICATE_PROTECTION_PRESERVED: YES - exact deployed-image tests
ADMIN_REQUEST_VISIBILITY_PRESERVED: YES - tests and live read-only listing/detail
REQUEST_RECEIVED_NOTIFICATION_PRESERVED: YES - unchanged source and exact-image tests; no live delivery test
DISCORD_NOTIFICATION_PRESERVED: YES - unchanged source and 7 exact-image tests; no live delivery test
ADMIN_NOTIFY_MANUAL: YES - unchanged source and exact-image tests; Notify was not pressed
AUTO_MOVIE_ADDED_EMAIL_DISABLED: YES - exact-image tests verify no automatic completion email

FINAL:
PRODUCTION_HEALTHY: YES
REQUEST_BUTTON_ALWAYS_VISIBLE_IN_PRODUCTION: YES
UNRELATED_FUNCTIONALITY_CHANGED: NO
ROLLBACK_REQUIRED: NO
```

## Exact scope

Runtime source included:
- frontend/src/pages/Public.jsx
- frontend/src/pages/DeepSearch.jsx
- app/api/v1/public.py

Regression/support files validated, not runtime replacements:
- frontend/src/pages/Public.test.jsx
- frontend/src/pages/DeepSearch.test.jsx
- tests/test_v1_features.py
- scripts/request_movie_browser_smoke.cjs

API image overlays only /app/app/api/v1/public.py. Frontend image overlays the generated production dist on the exact live image, retaining old hashed assets and nginx/security configuration. The preserved baseline reproduced live entry index-_hgcs_0I.js; release entry is index-DFdpZ6k3.js. All frontend source other than the four listed source/test files is unchanged. All API validation source except public.py and its test is unchanged. No request endpoint, auth, admin, notification, worker, ingestion or migration source was replaced.

Release helpers added: ops/request-movie-release-20261005/build-frontend.ps1, release.ps1, release.override.yml, rollback.override.yml and README.md. This document records the release. Staging, logs, snapshots, source checksums and screenshots are under tmp/request-movie-release-20261005/.

## Production and rollback

Immediate rollback API: sha256:bf724f52eedfaa158bd81029b8c69a260e1bfc4056c5fe7ebe65e4705bd0d8e8.
Immediate rollback frontend: sha256:31ac9a73564b5fb9c3c0c7936fdde0127400eda0d1b32a5112db43481f644f60.
Only API and frontend were rebuilt and recreated. API started 2026-10-05 23:31:21 Singapore time; frontend started 23:32:13. All seven containers have zero restarts. PostgreSQL, Redis, worker, beat and tunnel retained their original container identities, start times and mounts. All six healthchecked services are healthy; tunnel is running without a Docker healthcheck.

Original PostgreSQL volume: indian-ott-tracker_ott_postgres_data. API connects to postgres/ott_tracker. Database system identifier 7666817080197972007 and schema revision f1a4c8d20501 are unchanged. Before/after counts and maximum IDs are identical: movies 44860 / 44942; users 4 / 15; movie_requests 32 / 32. No database migration, initialization, restore, volume deletion, media deletion, credential reset or background-service recreation occurred. Existing rollback images are retained; rollback is an application-image operation, not a database restore.

From the repository root, use ops/request-movie-release-20261005/release.ps1 -Phase Validate. If rollback is needed, use -Phase RollbackFrontend, then -Phase RollbackApi. Each phase uses --no-deps --no-build --pull never --wait and checks data/background/tunnel identities. The helper preserves live API settings in memory and stops on unexpected image drift. No rollback was required or executed.

## Live proof and limitations

Actual production https://otttracker.in was checked through the browser, without response mocking. Local title The Crack: Inception (external ID 613092, local ID 34632) showed library status, Request Movie, View live details and Open Local Movie in Normal Search, Deep Search and manual Live Source Search. Its live detail retains Request Movie and Open Local Movie. Clicking Request Movie opened the existing form with the correct name, ID, year and language. The non-library Inception (27205) retained Request Movie and View live details. At 375x812 and 1440x900, local actions fit without document-wide horizontal overflow or overlapping buttons. Desktop and mobile proof screenshots are in proof/. Browser error log was empty. Existing admin listing and one existing request detail loaded through the already-authenticated session, read-only.

No production test request was submitted, no real requester was notified, and Admin Notify was not pressed. Submission, duplicate handling, admin visibility, confirmation email, lack of automatic completion email, and manual Notify/retry were verified in the exact deployed API image with isolated SQLite and no network. Discord tests also ran network-free in that image. These results demonstrate workflow preservation; they are not a live SMTP/Discord delivery test.

An eight-minute recent-log scan after deployment found zero ERROR/Traceback/HTTP-5xx matches for API, frontend, worker and beat. Redis answered PONG. Database evidence matched before/after. This is a brief release observation, not ongoing monitoring.

## Warnings

Existing React Router use-client build warnings remain. The known unrelated Pinterest OAuth/Redis-mock suite failures were not fixed or rerun: no Pinterest source changed and exact-image focused tests passed. An initial health probe used the wrong /api/v1/health path (404); API health was subsequently verified at its actual /health endpoint inside the API container. Public /health is a frontend SPA response and was not treated as API health evidence. Initial Docker/esbuild access required approved sandbox escalation. No automatic approval rejection occurred.

Historical admin job/provider failures and quota statuses remain outside this release. The previously documented unknown external deployment mechanism is still outside this helper's control; the helper stops on image drift.
