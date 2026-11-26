# Journey readiness release — GO / NO-GO

**Decision: NO-GO for immediate production deployment. GO for review of the isolated release package. Advertising activation remains prohibited.**

Prepared 20 October 2026, Asia/Singapore. Final observed baseline: **20:24:23 SGT**. Read the [initial audit](journey-readiness-audit-20261020.md), [local implementation report](journey-local-implementation-20261020.md) and [restrictive CSP plan](journey-csp-integration-plan-20261020.md) alongside this release-specific report.

The local package builds and passes regression/browser checks, preserves the verified production baseline outside the reviewed scope, and has pinned forward and emergency fallback images. We cannot yet certify real GA4 collection/property settings or approve publishing the material privacy changes. The API replacement also needs an agreed multiplayer interruption window and resolution of existing production holds. **Nothing was deployed or restarted.**

All new preparation files are under `ops/journey-release-preparation-20261020/`. No database queries, migrations, record changes, media-volume operations, Cloudflare changes or Nginx configuration changes were performed. Read-only Docker inspection, public-page GETs, source/asset copies and local builds were used. Local image tags and three new images were created; no candidate containers were started.

## 1. Production comparison and provenance

Running frontend at inspection: `sha256:919faca08633110fad99e1b7cd651d40e7b1213d1d99cc4f0be7e796c5937e1c`, container `bbaaa4c67df6dc50c3d1271035bd6ebd68bb88ab3f23961ed0826eddec04f9ad`.

Running API: `sha256:168e63d6de2c9a927c5ce66610ed2202acc9f5e64fa64bf58c9615588d534562`, container `f644f665bb51027bfb82ea34efd18095e63e807eeff065a19fdb45c7f841e3fc`.

The actual frontend is the 19 October Farmstead release, not the earlier frontend image cited in older audits. Its retained source and public build configuration were verified against their original hashes. Rebuilding that source reproduced **all 74 generated files byte-for-byte** against the running deployment. Independently, **all 269 exported production static files** matched the retained image manifest. This establishes artifact provenance without assuming local Git HEAD is production source.

The release candidate starts from that verified source and applies only the 21 frontend Journey file changes below. The current site's games, Chess behavior, Farmstead baseline, Reader's Corner, authentication, homepage and unrelated admin functionality are retained. Game and reader source files were independently hash-compared and are unchanged.

Candidate output contains 74 files: 45 new paths, 28 identical paths and one replacement, `index.html`. No existing hash-named asset is replaced with different content. Overlaying the candidate onto the exact production image retains old assets for existing browser tabs and lazy imports. The resulting image inherits the original runtime configuration, Nginx and base layers plus one reviewed static-file layer.

Evidence: `scope.json`, `asset-manifest.json`, `preparation.log`, `baseline-build.log`, `production-static/`, `production-nginx.conf`, `compose-image-proof.json`.

## 2. Exact forward-release scope

Frontend source differences from the verified deployed source:

- `src/app/App.jsx`
- `src/components/AdContainers.jsx` and `AdContainers.test.jsx`
- `src/components/AdSlot.jsx`
- `src/components/Consent.jsx` and `Consent.test.jsx`
- `src/components/Seo.jsx`
- `src/components/Tracking.jsx` and `Tracking.test.jsx`
- `src/content/privacy.json`
- `src/pages/Public.jsx` and `Public.test.jsx`
- `src/services/advertising.js`
- `src/services/analytics.js` and `analytics.test.jsx`
- `src/services/consent.js`
- `src/services/pageReadiness.js`
- `src/services/privacyCopy.js` and `privacyCopy.test.js`
- `src/services/privateRoutes.js`
- `src/styles.css`

These comprise 15 runtime/content files and six test files. Tests are part of qualification source, not browser application code. Exact before/after hashes are in `scope.json`.

API image scope: only `/app/app/seo/public_pages.json`, with only the `/privacy` and `/cookies` objects changed. Every other legal/static-page object is semantically identical to the deployed JSON. This is necessary because Nginx sends recognized crawlers to the API renderer, which reads its own copy of that file. A frontend-only deployment would publish conflicting browser and crawler notices.

The API overlay starts from the exact running API image and adds one JSON layer. No Python code, dependencies, schema, migrations, frontend fallback assets or workers are rebuilt. Image configuration and base layers are unchanged. The rollout override deliberately replaces the inherited migration-capable startup command with the equivalent direct Uvicorn invocation; the rollback override also bypasses migrations.

Only **api and frontend** would be replaced by a later approved release. PostgreSQL, Redis, worker, beat, cloudflared, stopped recovery/tool containers and other projects are excluded.

## 3. Unrelated changes excluded

The checkout had **735 changed/untracked entries** at the opening check. Building the entire checkout would not be a controlled release. Candidate source was reconstructed in a separate directory instead; all backend changes except the two JSON page objects, all migration/media/data changes, root Dockerfile changes, Compose changes, environment-template edits, deployment scripts and other work products are excluded.

Eight frontend files present locally but outside the verified deployed source were explicitly excluded: `Dockerfile`, `nginx.conf.bomfree`, `nginx_clean.conf`, `vite.donations-local.config.js`, `vite.games-local.config.js`, `vite.games-production-qa.config.js`, `vite.multiplayer-local.config.js`, `vite.multiplayer-motion.config.js`.

The frozen production package.json, lockfile, Vite config, index template, public assets and Nginx are used. Dependencies were reused from the installed local runtime; none were installed or upgraded. The existing root `.env` is not edited, copied into release images or printed. The preparation flag is explicitly false for the candidate build; its local `.env.example` documentation is not deployed.

## 4. GA4 configuration and compatibility

**Configuration passes:** a valid GA4 Measurement ID is present in the running bundle, frozen build configuration and candidate bundle; it also matches the configured root environment value. The report masks it as **G-…2PP8**. GA Measurement IDs are public browser configuration, not authentication credentials; no account tokens, passwords or private keys were exposed. Equality/hash evidence is in `configuration-check.json`.

**Local functional checks pass:** configured/consented initialization, proper Google command transport, one manual view per intended navigation, correct delayed movie title, sanitized virtual referrers, back/forward, same-URL/hash deduplication, private-route aliases, consent grant/revoke, no-op without configuration, and no advertising loading. The test property was mocked; no synthetic event was sent to the real production property.

**Production analytics is not certified.** `send_page_view:false` controls config emission but cannot establish GA4 Enhanced Measurement history/site-search/form settings or rule out separate GTM/tag injection. Real Google library behavior, collection responses, DebugView receipt, property ownership and account access remain unverified. The ID's presence does not establish those facts. See [Google's manual-pageview guidance](https://developers.google.com/analytics/devguides/collection/ga4/views?hl=en).

The release also intentionally changes measurement semantics:

- Fresh visitors generate no GA request until analytics consent; historical denied/cookieless traffic will not be comparable.
- Query strings, fragments, search text and free-form filter values are omitted. Filter usage retains known filter names.
- Referring external URLs are reduced to their origin; public virtual referrers remain sanitized paths.
- Google signals/ad-personalization settings are disabled; advertising consent is never inferred from analytics consent.
- Error/noindex pages and screens without a ready public `Seo` signal, including the room-invite intermediary, do not produce manual pageviews. Ordinary game pages with public readiness can still be measured after consent; ad exclusion is separate.

These are not evidence that the integration is broken, but they will change counts, dimensions and attribution detail. Before a GO decision, the analytics owner must accept the reporting changes, confirm the property has one manual pageview owner, and review automatic event collection for private URLs/search text. Record the release date as a measurement discontinuity; don't promise unchanged traffic counts or Journey eligibility.

## 5. Advertising exclusions and defaults

**Pass for the candidate:** `ADVERTISING_AVAILABLE=false`; prepared targeting layout is false; legacy `AdSlot` is inert; no Journey/Grow wrapper or AdSense loader exists in the candidate's active bundle. No environment switch can activate a provider in this version. Candidate browser checks recorded zero ad requests and no ad DOM/gaps, including with retained AdSense IDs and historic grants.

The central policy explicitly denies games and descendants, multiplayer/room routes, login/signup/token/auth/account/admin, interactive reader routes, deep search including repeated mode parameters, transactional/support/request/payment pages, unknown routes and malformed encodings. Only reviewed normal home/search/movie/article candidates can acquire a targeting class, and no ad placement is activated even there. Missing editorial/rights decisions deny targeting. Existing Google ownership meta verification and ads.txt behavior remain unchanged; neither is an executable advertising integration.

Sampled live browser and crawler HTML contained no Journey/Grow scripts and no Rocket Loader marker. The candidate and fallback were tested locally; the current production frontend still contains its historical optional AdSense loader. Old assets are intentionally retained for lazy-load compatibility, so an image-wide text search is not proof of the active graph. Existing tabs/cached HTML can continue executing old code until a fresh document load. Do not claim universal script revocation or ad suppression for old sessions.

## 6. Privacy and legal review

Candidate React and API-rendered privacy/cookie paragraphs agree; parity is regression-tested. The copy describes technical/event analytics rather than aggregate-only collection, prior analytics choice, withdrawal/reload, retained-cookie limits and disabled advertising. The advertising checkbox is unavailable and old grants cannot authorize a future vendor.

Before publishing this material notice change, the operator must review it for the site's actual data flows and intended analytics behavior. Controller identity/contact, retention, international transfers, vendor contracts, rights handling, minors, applicable US opt-outs/GPC and EEA/UK vendor/purpose consent still need the appropriate legal review. This report does not require or claim universal jurisdictional compliance, CMP certification or Journey approval. Ad-specific disclosures and the approved CMP are future activation gates, not features silently installed in this readiness release.

The emergency fallback restores the original notice/preference implementation with all optional tracking disabled. It is an operational recovery artifact, not a certification of the old notice text. Its copy/settings should be reviewed along with the forward release.

## 7. Cloudflare, Nginx and CSP

Read-only live origin and Cloudflare privacy requests returned **200**. Sampled Cloudflare HTML was **DYNAMIC**. The live browser response had one CSP header; crawler-rendered privacy had **two CSP headers** from the Nginx/API paths. Policies intersect; a future test must not examine only one of them. The crawler renderer emits static HTML without the SPA executable entrypoint.

The source/runtime Nginx is unchanged and `nginx -t` passed. Candidate browser QA enforced the current production Nginx CSP rather than using a policy-free fixture. The existing policy permits the GA loader and listed collection origins; no new domain, wildcard, unsafe directive or nonce policy was added. Real GA subresource/collection behavior remains part of the live verification gate because the external library was mocked.

Existing Google Fonts/inline-style restrictions remain baseline issues, not new Journey exceptions. The local fixtures blocked external fonts/resources; they do not establish physical-device font behavior or all Cloudflare features. WAF, Rocket Loader rules, cache transforms and regional behavior were not changed or fully audited. A missing Rocket Loader marker on two samples is not proof of its global setting.

Journey ad compatibility remains unresolved and out of scope for activation. Follow the [CSP plan](journey-csp-integration-plan-20261020.md) after publisher approval and exact vendor instructions. No permissive policy is proposed for this readiness rollout.

## 8. Test and build evidence

- **Isolated candidate regression:** 91 files, **1,161 tests passed**, 86.83 seconds, exit 0. Executed from the reconstructed release source, not the dirty frontend checkout. Evidence: `candidate-tests.log`.
- **Baseline reproduction:** 74/74 generated files match deployed bytes; 269/269 production asset hashes match retained image proof.
- **Candidate production build:** passed, main JS 266.88kB / 85.15kB gzip. Output is `candidate-dist/`. Bundle sizes are not field-performance measurements.
- **Candidate browser QA:** **66 checks**, six viewports (320×844, 375×812, 390×844, 768×1024, 844×390 landscape, 1440×900), 11 route scenarios, synthetic API only, production build settings and enforced Nginx CSP. Zero ad requests, page errors or document overflow; consent keyboard/focus/size checks passed. The production editorial flag remains false, so the article route exercises its existing redirect rather than pretending articles are enabled. Evidence: `browser-results.json`.
- **Emergency fallback build:** passed. Original frontend source differs only in inert `Tracking` and `AdSlot` modules. Optional analytics and advertising are absent from its active bundle. **66 further browser checks passed**, including zero optional script requests even after Allow All. Evidence: `fallback-scope.json`, `fallback-browser-results.json`. Original preference-save reloads were explicitly awaited in the test.
- **Three local image builds:** passed. Both forward images and the fallback retain exact base layers/configuration plus one file-overlay layer. Builds ran with no RUN/dependency-install stages. No image was started against a real backend.
- **Compose/runtime checks:** all pass for environment values, user, entrypoint, reviewed commands, health checks, mounts, networks, ports, restart policy, tmpfs, read-only root and labels. Rollback and release service models match except image selections. Source build sections remain in Compose but the runbook prohibits building/pulling at rollout.
- **Credential comparison correction:** an apparent ADMIN_PASSWORD_HASH mismatch was Compose's re-escaped dollar representation. Equality was independently verified against interpolation inputs in memory. No password drift, credential binding, environment edit or password change is included.
- **Read-only preflights:** deploy and rollback modes pass against the final baseline. They contain no lifecycle/database commands. Baseline expiry is 30 minutes; fresh qualification is required before a later release.

Existing DreamCastAdmin controlled-input and React Router bundler warnings remain. Initial preparation encountered a sandbox junction restriction, a Docker FROM bare-SHA resolution mistake, and a fallback-test reload race; these were corrected locally. An automatic approval-review usage-limit failure paused a local build retry; it was later retried through the same approval path. None caused a production change.

Not tested: real GA receipt, property settings, a real-backend candidate/API boot, live multiplayer reconnect after replacement, physical devices/assistive technology, field Core Web Vitals, Journey delivery/CMP or publisher acceptance. No backend test or image-start command was allowed to connect to production DB/Redis during qualification.

## 9. Container, database, media and rollback risks

**API migration trap:** the existing API image's CMD starts with `alembic upgrade head`. Both prepared overrides explicitly run Uvicorn directly. Never run the candidate API without the reviewed override and never use the root Dockerfile/full API rebuild for this JSON-only change. The original CMD remains in image metadata; it is the Compose command override that prevents migration.

**Multiplayer interruption:** deployed API startup opens Redis and starts a multiplayer listener; replacing API drops existing WebSockets and reconnects that listener. A JSON-only file diff does not make API replacement interruption-free. Arrange an agreed quiet window, confirm reconnect behavior with isolated staging and resolve documented production holds before approval. Worker, beat, Redis and game data remain untouched, but ongoing users can still be affected by connection loss.

**Volumes:** frontend has no mounts. API retains the existing `indian-ott-tracker_ott_media_data` → `/app/media` and `indian-ott-tracker_ott_private_uploads` → `/app/private_uploads` mounts. There is no media copy, restore, reinitialization, chown or volume replacement in the plan. The app's existing startup ensures the media directory exists; confirm expected mounts before any future start. PostgreSQL/Redis volumes and services are not rollout targets. No database rollback is needed or permitted for this release.

**Emergency recovery:** rolling directly back to the original frontend could restore consent-triggered AdSense. Instead the prepared rollback uses an original-site **all-optional-tracking-off fallback**. That protects the advertising constraint but deliberately pauses GA delivery. It restores original UI/legal text and requires owner acceptance of the temporary reporting gap. It cannot revoke provider code already executing in existing tabs.

**Concurrency and drift:** the final snapshot verifies all nine inspected project container records retained their identities, images, start times, restart counts and status from opening. Seven were running; two existing recovery/tool containers remained stopped. This observation is not a lock against another chat/operator's release. Preflight checks the inventory, runtime fingerprints, exact image IDs and configuration hashes, and stops on drift/expiry. Existing operational holds in other release reports are not released by this task.

## 10. Exact artifacts and commands

Forward frontend: `sha256:3457e3c4350f4ab6fe0333d2a036340b76545a7cac40055262c9ec97c52c1304`.

Forward API privacy overlay: `sha256:2439222e9a02901e1c5d754ce63feaf6ee084afb04cba54d7e5e4c354a0596ae`.

Emergency optional-off frontend fallback: `sha256:4c29014f73d319feefaaf129cc1dbb1c1e9b3f01a75af7c6f15317be1f7cc07b`.

API rollback: original `sha256:168e63d6de2c9a927c5ce66610ed2202acc9f5e64fa64bf58c9615588d534562`, with no-migration Uvicorn override.

The complete copyable PowerShell commands, pinned overrides, failure checks and scoped rollback are in [COMMANDS.md](../ops/journey-release-preparation-20261020/COMMANDS.md). The forward block checks `release-gate.json`, currently **NO_GO**, before either service command. It then runs API only, followed by frontend only, with `--no-deps --no-build --pull never --wait`. Recovery replaces only the reviewed targets and never calls migrations, `compose down`, volume operations or worker commands. These deployment/rollback commands were **not executed**.

## Required next decisions

1. Analytics owner confirms manual-vs-automatic GA settings, accepts measurement changes and supplies controlled real-transport/DebugView verification. Configuration equality and mock tests are insufficient to declare production analytics unaffected.
2. Operator reviews the forward and fallback notices; complete the jurisdiction-specific legal work before advertising activation. No legal-compliance claim is made.
3. Qualify the image boot/paired rollout and multiplayer reconnect against an isolated real backend, obtain the appropriate release-window/hold coordination, and review the explicit no-migration startup and emergency GA-off fallback.
4. Refresh this baseline and all drift/configuration checks, then obtain **explicit human approval for this exact two-service readiness release and its rollback**. Journey approval is required for later ad activation, not silently assumed for this disabled-ad preparation.

**Stop here.** No production deployment, restart, data/media operation, permissive CSP change or advertising activation is authorized or performed.
