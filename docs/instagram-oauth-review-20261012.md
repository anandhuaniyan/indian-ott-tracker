# Historical report

The implementation and validation below are superseded by [the final local blockers review](instagram-oauth-blockers-review-20261013.md). In particular, the current implementation requires both exact account pins and uses a separate OAuth browser proof rather than requiring the Strict admin cookie on callback. The chess dependency and offline browser tests are now available. Retain this text as investigation history; use the newer report and rebuilt implementation diff for review.

# Instagram OAuth fix prepared for review

Local implementation only. No production configuration, deployment, restart, migration, or publishing was performed. Candidate Nginx syntax was checked in a disposable container with no network.

## Root cause and evidence

Production's latest examined callback, 2026-10-12 22:16:17 Singapore time, raised `No linked Instagram Business account found` after code exchange and the Pages request. Persistence was not reached; the examined token table had zero rows. The old resolver relied exclusively on the first `/me/accounts` response and the first linked account. The frontend redirect target `/admin/instagram` was missing.

The user's Explorer verification for the OTTTracker app reports all four requested scopes granted, `/me/accounts?fields=id,name,instagram_business_account&limit=100` returning `data: []`, and direct Page lookup returning the intended Page with its linked professional Instagram account. This confirms the enumeration assumption is insufficient. It does not identify the Meta-side reason for empty enumeration or establish that the callback token and Explorer token have identical effective access.

Possible explanations still requiring evidence: the user's effective Page role/task or Business Portfolio asset assignment, granular permissions targeting different assets, and differing token identity/app/access context between Explorer and the browser callback. A granted scope alone does not establish target-specific access. Neither missing linkage nor a need for additional business permissions is confirmed. Do not request additional scopes without diagnosing the relevant access model.

To distinguish these explanations, inspect the newly issued callback token in memory: token app/type/validity/expiry and granted scopes, granular target coverage for the configured Page/account, `/me` identity comparison performed privately, Page/Instagram direct reads, and Business Suite Page assignments. Retain only sanitized outcomes. This investigation did not obtain a new production callback token, and the old failed token was not persisted. Meta's developer documentation endpoints were unavailable to the browsing tool; no third-party explanation has been treated as established fact.

## Implementation

- Optional `META_FACEBOOK_PAGE_ID` selects the intended Page, including when enumeration returns no usable accounts. An explicit target takes precedence over unrelated enumerated Pages.
- Enumeration requests 100 records and follows trusted endpoint/cursor pagination rather than Graph-provided URLs that can contain tokens. Ambiguous results without configuration fail closed.
- The Page ID and linked Instagram ID are read from Meta. `META_EXPECTED_INSTAGRAM_ACCOUNT_ID` is only a comparison constraint; it is never used as an authoritative account ID. Both Page and Instagram responses must match.
- Token debugger must report a valid token issued to this app with a future expiry. Effective expiry also respects data-access expiration. `/me/permissions`, debugger scopes, available granular target grants, Instagram direct access, and the read-only content publishing limit endpoint are checked before storage.
- A successful preflight establishes the tested reads and permission checks only. It does not prove Page task assignments, app review/live restrictions for every user, available media quota, media URL accessibility, format eligibility, or successful media creation/publishing. Status explicitly returns `publishing_readiness: not_verified`.
- OAuth state uses 256-bit random input, a ten-minute Redis TTL, hashed Redis keys and an atomic GETDEL. It binds validated admin identity to the browser's authentication cookie instance. Invalid/expired/reused/wrong-session states fail before exchange; Redis failure fails closed. Callback requires a current administrator session.
- Tokens are saved only to the existing `instagram_oauth_tokens` store, after verification; expiration is taken from Meta instead of assuming sixty days. Replacement is transactional, with rollback on failure.
- Exchanges put credentials in POST bodies; regular Graph requests use bearer headers. Callback logs omit query values; Graph errors expose fixed text only. Nginx's exact callback location logs method/path/status and suppresses URI-bearing error diagnostics. Responses redirect with 303, no-store and no-referrer.
- The frontend adds the Instagram route and navigation link, admin authentication handling, loading feedback, and fixed allowlisted error messages. Unknown stage values are never displayed.

## Review diff

`output/instagram-oauth-review/implementation.diff` is a task-scoped review patch, not the entire already-dirty working tree. Existing OAuth baseline comes from the recorded source and frozen release copy; unrelated current settings, router and admin changes are retained. Review against the current candidate files before release. No .env was edited and no secret values are included.

## Validation

29 backend tests passed with `python -m pytest --noconftest tests/test_instagram_oauth.py -q` (approved local run). Coverage includes empty enumeration, configured fallback, direct lookup failure, pagination, ID mismatch, missing permissions, granular target mismatch, invalid/expired/data-expired/app-mismatched tokens, capability rejection, random/single-use/expired/wrong-session states, Redis failure, current-admin requirement, storage ordering, expired connection status, bearer transport, and log redaction.

3 frontend tests passed using `npm test -- --run src/pages/Instagram.test.jsx`, covering sanitized arbitrary/expired-state errors and the actual application deep link. The production frontend build passed into an isolated output directory. Candidate Nginx `nginx -t` passed in a disposable network-isolated container.

The standard backend conftest imports an unavailable `chess` dependency. The focused suite ran without that unrelated fixture; all network, Redis and database access in these tests was mocked. No live Meta integration or full application regression suite was run. A FastAPI/Starlette TestClient deprecation warning remains unrelated to this change.

## Deployment requirements — separate authorization required

1. Review the scoped diff and reconcile it with the existing dirty working tree and actual release baseline. Ship backend, frontend and Nginx changes together.
2. Configure `META_FACEBOOK_PAGE_ID=1367686773098391` and `META_EXPECTED_INSTAGRAM_ACCOUNT_ID=17841422260781741` in the approved runtime configuration. These are non-secret identifiers; defaults remain empty in code. Preserve the existing app credentials and exact registered redirect URI.
3. Ensure Redis supports GETDEL (Redis 6.2+) and is reachable. Browser cookies must accompany the Meta top-level GET callback; validate Secure/SameSite settings and the session's continued validity. State expires after ten minutes.
4. No database schema change is required. Existing startup commands may automatically invoke Alembic: explicitly review the release procedure so it does not run migrations without authorization.
5. Protect callback queries in every logging layer, including Cloudflare/tunnel/APM/request tracing and database diagnostics. Candidate protection covers application/Uvicorn and Nginx only. Audit existing retained callback logs separately, without copying raw values. Ensure approved token storage/backup access remains restricted and SQL parameter logging is disabled.
6. Before any reconnection, confirm all automatic Instagram publishing paths are disabled or inactive under an approved read-only verification procedure. This patch adds no publishing calls or buttons, but saving a token could enable existing consumers after deployment.
7. After an authorized release, perform one fresh admin OAuth connection. Verify the fallback, real token preflight and stored expiry without displaying tokens. Confirm `/admin/instagram` presents a sanitized result and callback logs contain no query values. Do not create media containers or publish posts. Any end-to-end publishing test needs separate authorization.

## Reference

Meta's official Instagram API collection: https://www.postman.com/meta/instagram/documentation/6yqw8pt/instagram-api?entity=request-23987686-db99ce99-bf76-475c-8b76-718576c11cae
