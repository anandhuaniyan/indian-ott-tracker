# OTTTracker Journey readiness — local implementation

20 October 2026 (Asia/Singapore). Status: local preparation implemented; advertising remains unavailable. **No Journey approval, legal-compliance certification, production deployment or live GA verification is claimed.**

Read the preceding [audit](journey-readiness-audit-20261020.md) and [placement proposal](journey-placement-design-20261020.md) first. This document supersedes their implementation-status observations for this local candidate, not their unverified eligibility findings.

## Implemented behavior

### GA4 SPA navigation

- Basic consent blocking: no GA tag initialization, script request or site analytics events before a valid analytics grant. Direct private entry does not initialize GA even if a grant exists.
- `Seo` publishes a navigation-specific readiness signal after setting metadata. Tracking waits for the matching signal, so lazy routes do not inherit the previous page title. The public data hook now exposes the path associated with its response; movie, person, platform and article pages hold analytics readiness until the new response arrives while preserving the existing visible loading/retained-content behavior.
- Per-document tracking state deduplicates config and manual pageviews across StrictMode effect replay, repeated readiness/consent notifications, same-URL pushes and hash-only navigation. Returning by back/forward from a different page is counted as another view. Query/filter navigation is counted as a new route view, with query values omitted from the payload. This choice intentionally reduces query-level reporting detail.
- Initial external referrer is reduced to its HTTP(S) origin, preserving referral-domain attribution without paths, queries or fragments; subsequent public views use the preceding sanitized public virtual URL. Internal entry referrers are omitted. Private transitions and withdrawal clear the referrer chain. No token-bearing private referrer is carried forward.
- Manual page paths/locations exclude queries and fragments; search events omit the term and free-form filter values are no longer sent. Known filter names are retained. Movie/person metadata identifiers and names remain event fields. GA can still process technical identifiers; the policy does not call it anonymous-only or aggregate-only.
- Every helper requires active consent and an enabled route context. Private paths, including case/encoded variants and malformed encodings, are suppressed. The measurement-ID disable flag is set during route readiness gaps, private screens, cleanup and withdrawal. Error/noindex page signals do not generate manual views. Existing auth/SEO semantics are preserved, with private route detection now handling case/encoding aliases.
- Granting analytics does not reload; it sends the current ready page once. Withdrawal updates denied consent, blocks site events and the production-mode consent UI reloads into a fresh untagged document. Previously stored cookies are not deleted or represented as deleted. React tests do not reload; browser QA covers the production-mode UI behavior where exercised.

**Important live gate:** `send_page_view:false` disables config pageviews. It cannot certify that the GA property has Enhanced Measurement history events, form events or site search disabled, or that no separate GTM/GA injection exists. Before production use, configure the property for one manual pageview owner, disable automatic history pageviews and review automatic event collection for sensitive URLs/terms. Then inspect real network payloads and DebugView. [Google's manual-pageview guidance](https://developers.google.com/analytics/devguides/collection/ga4/views?hl=en) explicitly warns about duplicates when automatic and manual tracking coexist. The local code prevents its own duplicate sends; it does not control third-party property settings.

### Privacy and preferences

- React privacy/cookie pages and crawler-rendered source now share matching copy, checked by a regression test. Frontend copy is packaged within the frontend build context, avoiding a runtime dependency on backend files.
- Disclosures explain optional analytics, event/technical data, withdrawal/reload, existing-cookie limitations and disabled advertising. They remove the inaccurate promise of aggregate-only analytics and do not claim GDPR, US-state or worldwide compliance.
- Advertising is visibly unavailable. The checkbox is disabled and unchecked; old advertising grants are normalized to false. “Allow All” permits only currently available optional analytics and persists advertising=false. No historic preference can authorize a future vendor.
- The existing footer preferences action, reject/save controls and storage-failure error remain. Escape rejects optional processing, focus is restored after saving, policy links are available and controls have explicit focus-visible outlines. This is a nonmodal preference dialog, not a claim of a full certified CMP.

### Central advertising policy and reusable containers

- `services/advertising.js` contains the sole preparation route allowlist and explicit denial rules. Candidate routes are home, normal search, numeric movie details and article slugs. Everything else is denied, including games and descendants, multiplayer/room paths, auth/account/admin, interactive readers, deep search, payment/request/support flows, legal pages, malformed and unknown routes. Repeated mode=deep query values cannot bypass the search exclusion.
- `MonetizableContent` preserves a caller's semantic wrapper/class and children. An optional `VITE_JOURNEY_PREPARED_LAYOUT=true` build flag attaches only a stable targeting class when the route and four explicit review/safety/rights/originality decisions pass. A metadata completeness score or missing decision cannot enable it. The default is absent/false. The component has no styles, reserved size or network code.
- `AdPlacementBoundary` is intentionally null in every configuration until actual supported placement profiles and lifecycle instructions exist. No guessed ad dimensions, empty accessible regions or ad labels are inserted into the live page templates. The reusable components are prepared and unit-tested; live content eligibility wiring remains deferred rather than inventing backend review evidence.
- Legacy `AdSlot` calls now return null and `Tracking` no longer contains an AdSense loader. Old AdSense IDs, old advertising grants, and even an invented enabled flag cannot create scripts or requests. Existing ownership meta verification and backend ads.txt generation were not changed; a meta tag is not an executable advertising script.
- No Grow/Journey code, script wrapper, provider API, CMP vendor script, ad refresh or fake seller IDs were added. No environment switch can activate advertising in this candidate. Removing the source lock and adding a provider would require a separately reviewed implementation and publisher approval.
- The new flag is documented in `.env.example` for local Vite preparation only. Docker/Compose build-argument propagation is deliberately deferred; infrastructure files were not modified by this task. All Vite flags are public build-time values, not runtime production kill switches.

## Changed files for this task

Application code:

- `frontend/src/components/Tracking.jsx` — consent-blocked initialization, manual navigation lifecycle, private-route suppression, no advertising loader.
- `frontend/src/components/Seo.jsx` — readiness notification without changing canonical/metadata output.
- `frontend/src/services/pageReadiness.js` — shared navigation readiness record/event.
- `frontend/src/services/analytics.js` — event consent gate, sanitized manual URLs, safe search/filter reporting.
- `frontend/src/services/privateRoutes.js` — case/encoding-aware private detection.
- `frontend/src/pages/Public.jsx` — response-path readiness for data-dependent titles; existing data and rendering retained.
- `frontend/src/services/consent.js`, `components/Consent.jsx` — advertising disabled, consent behavior and keyboard access aligned.
- `frontend/src/services/advertising.js`, `components/AdContainers.jsx`, `components/AdSlot.jsx` — route policy, inert reusable containers and disabled legacy slots.
- `frontend/src/content/privacy.json`, `services/privacyCopy.js`, `app/App.jsx`, `app/seo/public_pages.json` — matching browser/crawler privacy and cookie copy.
- `frontend/src/styles.css` — scoped preference-control focus outline only; no ad spacing or existing game layout changes.
- `.env.example` — disabled preparation flag documentation.

Tests and QA:

- `frontend/src/components/Tracking.test.jsx`, `Consent.test.jsx`, `AdContainers.test.jsx`.
- `frontend/src/services/analytics.test.jsx`, `privacyCopy.test.js`.
- `frontend/src/pages/Public.test.jsx` — delayed same-component movie transition integration regression.
- `scripts/journey_readiness_qa.cjs` — loopback built-app server, synthetic fixtures, blocked external traffic and mocked GA transport; always closes its browser/server.
- This report, [CSP integration plan](journey-csp-integration-plan-20261020.md), and evidence under `reports/journey-implementation-20261020/`.

These are the task's edits, not a list of all differences from Git HEAD: the workspace already contains many unrelated modifications. No production infrastructure, API endpoint, database model, migration, OTT record, game logic, authentication flow or deployment script was changed by this task.

## Validation and evidence

All npm commands run from `frontend` with existing installed dependencies. No dependency install, Docker command, production request, backend launch or database access was needed.

- Full regression: `npm test -- --pool=threads --maxWorkers=1 --reporter=dot`: **91 files, 1,161 tests passed**, exit 0, 87.05 seconds. Final evidence: `regression-final.log`. This includes case/encoded private aliases, external referrer reduction, same-URL/hash deduplication, delayed movie data, consent transitions and advertising exclusions. No source edits occurred during this final run.
- Focused readiness regression before the last alias/deduplication additions: **4 files, 56 tests passed** (`readiness-regression.log`), including the stale movie-title transition. Earlier focused coverage passed 25 tracking/consent/SEO/helper tests. The final full regression includes expanded advertising-policy cases and privacy parity.
- Build: `npm run build -- --outDir ../reports/journey-implementation-20261020/build`: **passed**, 193 modules transformed. Main JS 266.86kB / 85.16kB gzip; Public 89.97kB / 24.88kB gzip. Built outside `frontend/dist`. A separate successful QA build uses fake `G-LOCALTEST`, synthetic AdSense IDs to prove they remain inert, and the editorial feature flag. No real third-party tag executes in QA. These are bundle sizes, not performance measurements.
- Browser QA: `node scripts/journey_readiness_qa.cjs`; headless Edge, loopback only, six viewport sizes: **320×844, 375×812, 390×844, 768×1024, 844×390 landscape, 1440×900**. Each viewport exercised 11 pages: privacy, home, movie detail, search, article, games, chess, room join, login, admin login and cookies — **66 page checks**. API data is synthetic; auth requests are mocked as unauthenticated.
- Browser assertions: no page errors, horizontal document overflow or ad DOM elements; zero ad requests; no query/token/search-text values in queued manual analytics commands; direct/private navigation disables GA collection. Before consent no external script loads. After analytics grant exactly one mocked GA script is requested; advertising remains inactive.
- Accessibility checks: preference dialog receives focus; Tab reaches the enabled analytics checkbox; Escape rejects; advertising checkbox is unavailable; policy links/buttons have accessible text; controls have at least 44px height; dialog bounds stay within each viewport and landscape content scrolls where necessary. Automated checks found no unlabeled empty buttons on the exercised pages. Reduced motion was requested throughout. Screenshots of mobile cookies and desktop home were generated; the mobile cookie page was visually inspected for readable wrapping, no ad gaps and accessible footer links.
- Initial headless Edge startup failed under the filesystem sandbox. The same local-only QA ran successfully with the tool's approved sandbox override. No production or external service was used. An initial full run exposed an incorrect relative import in the new privacy parity test; it was corrected before the final run.

`git diff --check` passed for the edited tracked source files. `source-manifest.json` records hashes of this task's source/test inputs. A scan of built JavaScript found no Journey/Grow/AdSense loader strings (`scriptwrapper`, `grow.me`, `adsbygoogle.js`). Browser request assertions provide the stronger runtime check for the exercised scenarios.

Warnings: the existing DreamCastAdmin controlled-input warning and React Router “use client” bundler warnings appeared without failing validation. The isolated output directory is intentionally not emptied; repeated local builds can leave old hashed assets there, so it is not a deployable release package. Build a clean immutable artifact for any future approved release.

## Remaining blockers and next steps

1. Obtain GA4 property access/exports and verify premium sessions, audience quality and eligibility; no traffic claim is made. Confirm property auto-event settings and absence of duplicate tags, then test real collection, titles/referrers and private URL handling in a controlled test property before production review.
2. Confirm publisher acceptance, ownership, rights and original editorial value. Current catalogue completeness is not editorial approval. No content was published and no production data was altered.
3. Finalize the operator's legal disclosures: actual identity/contact, retention, vendors/transfers, territorial applicability, rights and request-handling procedures. Determine applicable US opt-outs/GPC and EEA/UK vendor/purpose consent with the approved CMP. Current disabled advertising and preference UI do not establish legal compliance.
4. Obtain the exact account-specific Journey wrapper, ads.txt, CMP instructions, custom listeners, placement selectors and supported teardown/exclusion behavior. No global script has been installed, so real vendor lifecycle across game/private transitions remains untested. Keep ads disabled if reliable supported exclusion cannot be proven.
5. Follow the restrictive [CSP plan](journey-csp-integration-plan-20261020.md). No source Nginx/edge headers changed; the browser fixture server does not emulate the production CSP. Existing fonts/inline-style restrictions remain separate issues. Do not infer compatibility from mock transport tests.
6. Use real staging fixtures/approved test mode later to measure ad/no-fill/CMP layout, creatives and Core Web Vitals. Current emulated-viewport tests are not physical-device, assistive-technology, WCAG certification, field INP/CrUX or real ad-performance results. Contrast, screen-reader coverage and full-site accessibility still need a broader review.
7. Review only this task's diff against the already dirty workspace, freeze a minimal candidate, and use the earlier deployment/rollback plan for a future separately approved release. Restoring old source files wholesale could overwrite unrelated work. No service restart, migration or deployment is authorized by this report.

**Stopped for approval.** Recommended next step is review of this local candidate and collection of the missing GA4/publisher/privacy evidence, followed by a separately scoped staging qualification. Production deployment and advertising activation remain outside this task.
