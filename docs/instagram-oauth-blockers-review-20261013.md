# Instagram OAuth blockers: local implementation and final review

Date: 2026-10-13. Scope: local changes and offline tests; production inspection was read-only. This supersedes the implementation and test descriptions in the 2026-10-12 review. No production deployment, environment edit, restart, migration, token write, media creation or publishing occurred.

## Results

- OAUTH_CALLBACK_AUTHENTICATION: PASS. Real Edge redirects demonstrate that the Strict admin cookie is withheld on the Meta-to-application navigation, while the separate Secure/HttpOnly/Lax proof cookie accompanies it. The callback succeeds using the initiating session reference and browser proof. Missing/mismatched proof, expired/revoked attempts, tampered state, denial and replay fail without token exchange or persistence.
- CREDENTIAL_LOGGING_PROTECTION: PASS for the locally implemented API, Uvicorn, HTTP client and Nginx paths. Canonical, trailing-slash, encoded, repeated-slash, dot-normalized and malformed requests were exercised with synthetic credentials. Independent Cloudflare edge/APM log retention is not verified; see outstanding deployment requirements.
- EXACT_ACCOUNT_PINNING: PASS. Both configured values must exactly equal Page 1367686773098391 and Instagram 17841422260781741. Missing, malformed, whitespace-altered and other numeric values fail closed before Meta exchange. Meta's Page relationship and direct Instagram response are verified before any token save.
- FRONTEND_ERROR_HANDLING: PASS. Own-property lookup rejects inherited property names. The actual route renders safe errors; a success query needs authenticated connected status before displaying success. Unauthorized visitors reach login.
- RELEASE_GATE_COMPATIBILITY: FAIL. Baselines belong to different historical releases; no guard was altered to force compatibility. Reconciliation requires separately authorized release preparation.
- SECURITY_REVIEW: PASS for the local candidate within the tested scope.
- OAUTH_STATE_VALIDATION: PASS.
- PAGE_FALLBACK: PASS.
- TOKEN_PERMISSION_CHECKS: PASS for the implemented read-only preflight; actual publishing remains unverified.
- SECRET_LOGGING_PROTECTION: PASS for local application/proxy coverage; external telemetry unavailable.
- FRONTEND_ROUTE: PASS.
- REDIS_COMPATIBILITY: PASS. Production Redis reports 7.4.10, supporting atomic GETDEL; its application client supports that command. OAuth deliberately requires shared Redis-backed authentication and fails closed on Redis failure.
- DATABASE_COMPATIBILITY: PASS. Existing token storage is reused; no model/schema/migration change is needed. Production revision remains c12a2026merge and token row count remains zero.
- OFFLINE_TESTS: PASS.
- SAFE_TO_REQUEST_PRODUCTION_DEPLOYMENT: NO.

## Causes and changes

The previous callback required the initiating Strict authentication cookie, which browsers omit after cross-site Meta navigation. The fix leaves that authentication policy intact. Initiation still requires an authenticated administrator. It creates two independent 256-bit random values: standard OAuth state and a browser proof delivered only in a host-only `__Host-` cookie, with Secure, HttpOnly, SameSite=Lax, path `/`, and ten-minute lifetime. The proof never enters a URL. Redis stores a hashed state key, proof hash, and a signed/timed initiating-session reference, not authentication cookies. Callback consumes the record atomically before proof comparison, validates the signature and expiry, then rechecks session existence, absolute lifetime, administrator credentials or user role/session version. Proof is deleted on success and failure. Redis outages cannot fall back to weaker process-local authorization. Starting a second connection in the same browser replaces its proof and safely invalidates the older attempt.

Credential logging previously covered only an exact callback location. The candidate routes both callback slash forms directly, avoiding a credential-bearing normalization redirect. A logging-record factory sanitizes records before new handlers and child loggers receive them; existing handler filters also cover replayed records. Sensitive HTTP diagnostics and tracebacks are withheld, callback access events retain only status, and other Uvicorn access requests omit queries. Meta exchange credentials use POST bodies; normal Graph authentication uses bearer headers. Exceptions and Graph responses never enter frontend messages. Rollback failures cannot escape the sanitized callback handler with SQL parameters.

Nginx access logging now omits queries, headers, cookies and referers throughout the candidate server, and maps callback path variants to a fixed path. Both HTTP and server scopes use the safe format; this prevents an inherited combined log from writing a second copy. Nginx error diagnostics are suppressed because they can embed the original request URI or cookies. This deliberately reduces proxy troubleshooting detail; safe API status diagnostics remain. The disposable Nginx test caught the inherited-format issue, and the corrected configuration passes syntax and credential regression checks.

Empty `/me/accounts` enumeration and successful direct Page lookup establish different results from those two endpoints. They do not establish why Meta omitted the Page. Page assignments, selected assets or token-specific enumeration restrictions remain hypotheses, not confirmed causes. The original resolver depended on enumeration and could not handle this observed combination. The fix always directly verifies the explicitly pinned Page and its linked Instagram identity, even when enumeration has no usable linked account or contains unrelated Pages. Pagination follows endpoint cursors rather than token-bearing next URLs.

Preflight checks valid app-bound debugger metadata, token/data-access expiry, granted permissions and debugger scopes, available granular target restrictions, direct Page and Instagram access, and a read-only content-publishing-limit response. Long-lived exchange must succeed; there is no fallback to the short-lived token. Stored expiry is the effective Meta expiry, not an assumed sixty days. The existing approved token table is the only token persistence destination; replacement is transactional. These checks do not prove all Page tasks, app review restrictions, quota availability, media eligibility or future publishing success. API status therefore retains `publishing_readiness: not_verified`.

Frontend lookup now uses `Object.hasOwn`. Tests cover `__proto__`, `proto`, `**proto**`, `constructor`, `toString`, empty/unknown/invalid stages, success, failure, denied permissions and expired authorization/token messages. Unexpected values are not echoed and cannot become React children through object prototypes.

## Test evidence

1. `.venv/Scripts/python.exe -m pytest -q tests/test_instagram_oauth.py tests/test_instagram_oauth_http_logging.py tests/test_instagram_nginx_logging.py tests/test_instagram_oauth_browser.py tests/test_security_core.py tests/test_security_remediation.py tests/test_auth_email_support.py tests/test_admin_control_center.py`: **104 passed**. Includes 65 OAuth/security tests, one real loopback Uvicorn malformed-request/logging test, one isolated Nginx test, 12 Edge browser tests and 25 existing security/admin/auth regressions. No skipped tests. Existing TestClient/lifespan deprecation warnings remain.
2. `npm test -- --run src/pages/Instagram.test.jsx src/app/App.test.jsx` in frontend: **26 passed**, no skipped tests.
3. `npm run build -- --outDir ../output/instagram-blockers-frontend-build`: passed. Browser tests load this actual React build.
4. `node ops/reconciled-release-20261012/test-release-gate-env.cjs`: **four offline tests passed**, including rejection of protected identity/environment changes. Production Docker is mocked in these gate tests.

The project-isolated Python environment already contains the pinned chess dependency; normal conftest was used, without bypassing fixtures. Meta, database and Redis operations are mocked in the offline OAuth suites. Edge exercises actual HTTPS-origin cookie rules and cross-site navigation, but Meta responses and application networking are intercepted locally. No live Meta authorization or publish was attempted. Nginx runs in a disposable `--network none` container with a loopback stub and a read-only candidate-config mount; production containers are not test targets. No browser traces containing callback values were exported.

Unavailable verification: live Meta exchange/preflight with a fresh token; real external edge/APM credential retention settings; an authorized current-release deployment gate/candidate integration run. These are not represented as offline test successes. A full unrelated repository test suite was not run.

## Release baseline and production preservation

Read-only inspection shows the running API image is `sha256:6cd54116ada1e17d6b05169ba084eadabd2da582a65621c74b857b4958d37d6d`, not the supplied `sha256:491ff466a574396926ff43541ff6c8a7faae75ae88b09be986506f0fb25b22c5`. The supplied image still exists under a local image tag; it is not the running container's image ID. The API command remains `python release_start.py`. Reading that file confirms a read-only revision check followed by Uvicorn, without Alembic execution. A read-only database transaction returned c12a2026merge and zero stored Instagram tokens.

The legacy PowerShell gate expects an older image/revision. The reconciled October 12 gate records the supplied image as its historical pre-release baseline, separately recognizes the currently running API image, and compares frontend Nginx against an older multiplayer candidate. That comparator will correctly reject this OAuth logging candidate until it is incorporated into a separately reviewed release manifest. These artifacts cannot serve as a new generic release baseline merely by changing expected hashes.

Root Dockerfile still contains automatic `alembic upgrade head`; it was not changed and must not be used for this release. The reconciled release Dockerfile uses the migration-free `release_start.py` command. Neither startup nor revision guards were weakened. Local before/after SHA256 comparisons confirm the root Dockerfile and legacy release gate were unchanged during this task.

Final read-only inspection matched initial container IDs, image IDs, start timestamps, zero restart counts, network identity and mounted volumes for API, frontend, PostgreSQL, Redis, worker, beat and tunnel. The revision and token count also matched. No production-changing command was issued. No production environment values were printed or edited. Existing production containers, images, networks and volumes were preserved; only disposable offline test containers were created and removed. Normal unrelated production activity is outside this task's control.

## Unresolved blockers and separate authorization needed

1. Authorize preparation/review of a current-release baseline and release manifest from verified live evidence, preserving schema, environment, protected-container and migration-free-startup guards. Review the candidate Nginx delta explicitly rather than weakening canonical configuration comparison. No deployment authorization is implied by this local report.
2. Both exact account settings currently default empty and must be configured through a separately authorized production configuration change. Preserve app credentials and the registered redirect URI. HTTPS and shared Redis-backed admin sessions are required.
3. Review Cloudflare edge/tunnel/APM/request tracing and retained credential-bearing logs under separate operational authorization. The mounted tunnel config has no explicit logging directives; that is not evidence that external edge logging is safe. Application code cannot control independent edge retention. Review the Nginx error-log suppression tradeoff before shipping.
4. Review existing automatic Instagram consumers before storing a production token. The candidate introduces no publishing request or UI; a later connection could enable existing consumers. Publishing remains separately unauthorized.
5. Following an authorized release, verify one fresh admin connection and real Meta read-only preflight without exposing credentials or creating/publishing media.

## Diff review

`output/instagram-oauth-review/implementation.diff` was rebuilt and checked against the original task baseline and current sources: 16 task-scoped files. Earlier pre-fix content is preserved in `output/instagram-blockers-review/prior-implementation.diff`; reviewed paths are listed in `output/instagram-blockers-review/review-files.txt`. The entire implementation, frontend route/navigation hunks, transport changes and new tests were reviewed. It excludes unrelated work in the already-dirty repository. No authentication-cookie relaxation, new migrations, deployment-script bypass or unrelated release change is included. This report and the historical-report pointer are documentation outside that source patch.
