# Instagram OAuth controlled release preparation

Review date: 2026-10-13, Asia/Singapore. Preparation only; no deployment or Instagram authorization.

## Final results

- CURRENT_PRODUCTION_BASELINE: PASS
- NEW_RELEASE_MANIFEST: PASS — prepared and bound to current evidence; execution is not authorized.
- API_CANDIDATE_BUILD: PASS
- FRONTEND_CANDIDATE_BUILD: PASS
- OAUTH_SECURITY_TESTS: PASS
- CREDENTIAL_LOGGING_REVIEW: FAIL — local protection passes, but external edge/APM settings are unverified.
- AUTOMATIC_PUBLISHING_SAFETY: PASS — within the inspected OTTTracker and n8n scope, with a hard hold in the candidate.
- DATABASE_COMPATIBILITY: PASS
- REDIS_COMPATIBILITY: PASS
- RELEASE_GATE_COMPATIBILITY: PASS — prepared candidates match the current baseline; readiness separately fails closed.
- ROLLBACK_PLAN: PASS — documented image-only rollback, not authorized execution.
- SAFE_TO_REQUEST_CONTROLLED_RELEASE: NO

PRODUCTION_DEPLOYED: NO. PRODUCTION_RESTARTED: NO. PRODUCTION_MIGRATED: NO. PRODUCTION_ENV_CHANGED: NO. INSTAGRAM_POSTS_PUBLISHED: NO. No production database write or OAuth authorization was performed.

## Current authority and preservation

The fresh baseline was captured at **2026-10-13 12:07:49 Singapore time** (04:07:49 UTC). `ops/instagram-oauth-controlled-release-20261013/baseline-final.json` is the final baseline; `baseline.json` preserves the earlier capture. The two snapshots agree on all 22 running container identities, images, start times, restart counts, environments, host/runtime configuration fingerprints, mounts, ports, networks, volumes, DB schema/revision and protected data checks. Subsequent read-only gate attempts also passed these preservation checks. Environment values were hashed in memory, not printed or persisted raw.

Running API: `sha256:6cd54116ada1e17d6b05169ba084eadabd2da582a65621c74b857b4958d37d6d`. Running frontend: `sha256:01c7d70fe7e54975d4d3fe79ebaf98550effde902cf53aca3fbd83738614df01`. Revision: `c12a2026merge`. Historical image `491ff466…` remains historical evidence and is not a candidate or rollback target.

Checks retained canonical Compose project provenance, seven production project members, unique reserved network aliases, accounted network endpoints, original network identity, no conflicting OTT network, original PostgreSQL/Redis volumes and ownership, healthy/running services, zero production-service restarts, nonempty movie/user data, exact Reader/Chess tables, Redis PING/version and API health. PostgreSQL inspection used read-only transactions and schema-only dumps. No production environment was edited.

Production still runs `python release_start.py`. The exact startup source hash is retained. It starts a read-only DB transaction, requires exactly c12a2026merge, disposes the engine and execs Uvicorn; it never runs Alembic. Four offline startup tests verify the accepted revision and rejection of missing, wrong or multiple revisions. Root Dockerfile still automatically invokes Alembic and must not be used; it was not changed.

## New candidates and scope

API candidate: **`sha256:58451266aa0d5bd5e488786f0c967c54278da59e3f512e8c823b88900dc241b0`**, tag `otttracker-instagram-api:prepared-20261013`.

Frontend candidate: **`sha256:b80827b77c58eb8203119e6499c7875fa610ac12f646236ccaf3818925cceae2`**, tag `otttracker-instagram-frontend:prepared-v2-20261013`.

Both were newly built from verified local production bases with network-disabled build steps and no dependency installation. Exact-image verification confirms unchanged runtime image configuration, dependencies, API user 10001:10001 and migration-free command. The initial unsupported Dockerfile image-ID reference attempted registry metadata resolution and failed without pulling an image. Successful builds used verified uniquely named local base tags. An earlier frontend graph candidate failed its browser test and is excluded from the manifest; its image/evidence were retained rather than repurposed.

The API starts from a fresh copy of production source and changes only nine files: OAuth API, settings, logging installation in main, logging sanitizer, Meta client, state, account resolver, publishing workflow and publishing policy. Existing Reader/Chess/game/worker behavior and migration metadata are preserved. The task-specific diff matched production after accounting for the already-absent unsafe Page-response debug statement. Shared settings/main changes were applied surgically; the dirty working tree was not copied wholesale.

The production frontend uses a preserved compiled graph, so rebuilding the entire current workspace would introduce unrelated changes. Historical source provenance and runtime hashes were verified against the deployed frontend. The candidate compiles only the reviewed Instagram JSX, inserts its lazy route and navigation link, and rewrites graph references into a new namespace so every component shares the same React/router instance. All 130 original non-HTML files remain byte-identical for cached/open pages. Existing HTML metadata and styles are preserved. The actual prepared graph passes all 12 Edge browser tests. The graph transformation, hashes and compiled-source provenance are review artifacts; no historical frontend image is represented as containing the fix.

Both exact configured pins are still required: Page 1367686773098391 and Instagram 17841422260781741. Direct Page/Instagram relationship, app-bound token validity, expiry, permissions and read-only capability checks precede token storage. Production configuration was not changed; empty/mismatched settings continue to fail closed. The approved token table and existing columns are reused; no migration is needed. Redis 7.4.10 and candidate redis client 8.0.1 support the required atomic state consumption. No live Meta exchange was performed.

## Logging and publishing review

The API retains credential-safe record creation/filters, fixed-stage errors, credential-free exchange URLs, status-only callback access diagnostics and exception protection. Regression checks include canonical/trailing/encoded/normalized/malformed callbacks, headers, cookies and traceback diagnostics.

Candidate Nginx was assembled from the actual deployed configuration, preserving existing CSP, voice/WebSocket behavior, forwarding trust and security headers. Only the logging maps, server-level safe format and callback proxy location were added. Access logs omit queries, cookies, authorization and referers throughout the server; callback variants map to a fixed path. Explicit server logging prevents the inherited combined log from creating a second unsafe copy. Error logs are suppressed because upstream diagnostics can contain raw request URIs/cookies. This reduces proxy diagnostics globally and needs operational review; API status diagnostics remain. The exact candidate image/config passes isolated Nginx syntax and redaction checks.

The mounted tunnel config has no explicit log-level/logfile directives, and the current tunnel command does not contain a debug override. That is not proof of safe edge retention. No accessible connector/admin configuration was available for Cloudflare edge logging or independent APM. Application source inspection found no explicit Sentry/OpenTelemetry/Datadog/New Relic request-tracing initialization, but cannot establish externally injected instrumentation or edge settings. These remain **UNVERIFIED**, never PASS. Existing retained callback logs were not copied into the report.

Production currently has **three READY_FOR_REVIEW Instagram rows and zero token rows**. The **24 records** found locally are in `social_automation/social_creatives/social_posts_data.json`; these are creative assets, not evidence of a scheduled Meta queue. AST/source inspection of actual API, worker and beat images found only the dormant publishing helper's low-level calls, with no caller/task/schedule that drains the table. Read-only n8n SQLite inspection returned seven workflows, two active, zero Instagram/Meta matches and zero media-publish indicators. Workflow contents and credentials were not printed.

The new API adds a non-configurable OAuth-only publishing hold before the publishing workflow accesses a token or DB, and before either low-level media creation/publish call. It cannot be lifted by connecting an account or changing an environment flag; a separately reviewed code release is required. Tests block 24 simulated backlog attempts without HTTP or DB/post mutation. The exact Docker image repeats those checks successfully in a network-disabled read-only container. Protected worker/beat images were not updated. This evidence supports the inspected scope; arbitrary external automations outside accessible settings are not claimed to have been audited.

## Gate reconciliation and tests

The new gate reads the fresh evidence and reviewed manifest rather than changing hardcoded historical expectations. Historical PowerShell/c12 gates, environment evidence helper, Nginx comparator, root Dockerfile, snapshots and backups remain unchanged; hash checks confirm their preservation. The environment helper is copied byte-for-byte. New snapshots/attempts/manifests use exclusive creation; drafts remain as dated preparation history. The current manifest is **`release-manifest-complete.json`**; earlier drafts are not the release authority.

The preparation gate accepts only explicit read-only modes. It verifies all running/protected identities, environment order and semantic fingerprints, runtime/host configuration, network endpoints, mounts/ports, volume ownership, schema/revision, Reader/Chess tables, health, nondecreasing core counts, exact Instagram counts/statuses, startup hash, immutable candidate tags/IDs, source/runtime hashes, rollback targets, account pins, publishing hold and backup archive/evidence integrity. Scope is API/frontend only. It contains no deploy/restart/migrate/rollback operation. Existing exact Nginx checks are reconciled through a separately hashed reviewed candidate config, not disabled.

The release/rollback Compose fragments were inspected using `config` only, without interpolation or env-file resolution. Both explicitly reset inherited builds and prohibit pulling, preventing fallback to the root migration-running Dockerfile. All other service configuration, protected services, networks, volume definitions and environment inputs remain unchanged. Execution and a reviewed post-stage gate remain separately authorized work; this preparation gate intentionally rejects any container replacement.

Results:

- **105 passed** against the production-derived API and exact prepared frontend/Nginx fixtures: OAuth, real local Uvicorn logging, 12 real Edge redirects/error cases, account pins, permission/expiry failures, state security, redaction and 26 publishing-hold cases.
- **26 frontend tests passed** for route/error handling, prototype names, success verification and authorization guards.
- **Four migration-free startup tests passed**.
- **48 offline release-gate tests passed**, including identity/image/env/network/mount/schema/backup/source/approval drift and stale/future evidence rejection. No production Docker call is made by these unit tests.
- Existing helpers: **19 environment-evidence tests and 19 Nginx comparator tests passed**.
- Exact candidate source/dependency/config/assets verification and Compose compatibility checks passed.
- `--verify-prepared-readonly release-manifest-complete.json`: passes against unchanged production.
- `--release-readiness release-manifest-complete.json`: intentionally rejects with **Verified backup too old**.

No tests were skipped for missing chess; the isolated Python environment contains chess 1.11.2. Existing TestClient deprecation remains. Unavailable/not performed: live Meta authorization/preflight/publishing, inaccessible external logging settings and any production release execution. They are not counted as offline successes.

## Backup, rollback and unresolved blockers

The previous full c12 backup has verified dump/list/restore evidence and an intact archive hash, but is older than the 24-hour requirement. A fresh read-only export plus isolated tmpfs restore procedure was prepared. **Automatic approval review rejected execution** because this task did not explicitly authorize transferring the full sensitive production DB to that local destination. The script was not launched, no fresh dump was created and no restore container was started. There was no retry or indirect export.

Before requesting controlled release:

1. Explicitly authorize a fresh full production DB export to an ACL-restricted local directory and its disposable isolated restore test. Preserve backup freshness/integrity/restore guards.
2. Verify Cloudflare edge/tunnel/APM credential-retention controls and approve the Nginx diagnostic tradeoff. External settings cannot be inferred from local regression tests.
3. Approve both exact production account pins under a separately reviewed environment delta. This manifest permits no production environment change.
4. Obtain operational signoff for the publishing hold and a separately reviewed controlled executor/post-stage gate. OAuth authorization and publishing remain outside this release preparation.
5. Refresh into another immutable dated baseline if production changes or this baseline ages beyond one hour. Never edit expected IDs/hashes to conceal drift.

Rollback is API/frontend image-only to the current baseline images, preserving the existing migration-free command, environment, users, mounts, network and protected services. No DB restore or migration is part of rollback. Rolling back restores older unsafe OAuth logging, so new OAuth must first be blocked through a separately authorized procedure. The detailed plan and review-only fragments are in the release directory.

## Review artifacts

- `ops/instagram-oauth-controlled-release-20261013/release-manifest-complete.json`
- `ops/instagram-oauth-controlled-release-20261013/baseline-final.json`
- `ops/instagram-oauth-controlled-release-20261013/candidate-verification.json`
- `ops/instagram-oauth-controlled-release-20261013/implementation-vs-production.diff`
- `ops/instagram-oauth-controlled-release-20261013/release-scripts.diff`
- `ops/instagram-oauth-controlled-release-20261013/frontend-graph-manifest.json`
- `ops/instagram-oauth-controlled-release-20261013/rollback-plan.md`
- `ops/instagram-oauth-controlled-release-20261013/review-evidence.json`

The complete 13-file scoped implementation diff and new release scripts were reviewed. Source changes contain no raw credentials, new migrations, lifecycle commands or release-safety bypass. The proposed backup procedure is explicitly held by the approval rejection. Unrelated preexisting workspace changes are excluded from the built images. This review supersedes the earlier local-blocker release-readiness assessment; production remains untouched.
