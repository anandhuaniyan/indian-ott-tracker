# Journey privacy, crawler and GA4 qualification — 23 October 2026

Production is unchanged. No deployment, restart, database write, authentication modification, migration, advertising activation or release-hold removal was performed. Work is confined to a new isolated frontend candidate and evidence directory: `ops/journey-privacy-ga4-20261023`. No authentication recovery tests or Web Series work were run.

## Decisions

- **A — NO-GO for a fully qualified local candidate.** The legal-rendering correction passes; app-level consent/tracking and Chess regressions pass. Executing the existing configured Google tag exposed duplicate pageviews and an automatically generated URL containing a synthetic query string. The end-to-end analytics requirement therefore fails. Local preparation can continue; the previous candidate was preserved.
- **B — NO-GO for independent frontend deployment.** Source isolation and compatibility checks pass, but actual tag behavior, account-side verification, human privacy review, a pinned new frontend image and journal-bound deployment/rollback qualification remain open. No production execution is authorized.
- **C — NO-GO for Journey application readiness.** Connected-property ownership, qualifying traffic, content originality/rights and owner/publisher review are unverified. This is not a publisher rejection.
- **D — NO-GO for live advertising activation.** No approved publisher account/instructions, verified CMP/private-route lifecycle, ads.txt/identity completion or acceptable CSP integration is established. Advertising remains hard-disabled.

## Crawler/privacy root cause and correction

Read-only public requests returned HTTP 200 for both notices with ordinary and Googlebot-compatible user agents. Ordinary responses were the 2,116-character SPA shell; Googlebot-compatible responses were server-rendered privacy/cookie HTML, 2,905/2,637 characters. Cloudflare reported DYNAMIC, with no Age, Cache-Control or Vary header in these samples. These observations do not establish every edge rule or Google's actual crawler access; no bot protection was bypassed.

**Important distinction:** browser-rendered production paragraphs currently equal the production API renderer's paragraphs for both pages. Different raw HTML does not itself prove different disclosures. The confirmed mismatch is between the newer isolated frontend copy and the older production API copy. Deploying the old frontend-only candidate would update browser text while leaving crawler text old. Production's existing text also contains unsupported aggregate-only/legal-provider assurances; it should not be treated as approved copy.

The precise coupling is Nginx's crawler/public-route map and `@crawler_render` proxy to API `/_render`, which obtains separate `app/seo/public_pages.json` content. Ordinary visitors receive React routes. Updating the frontend JSON does not update the API object. This is a rendering/source-of-truth issue, not evidence of a stale Cloudflare cache in the sampled requests.

The new frontend-only correction:

1. Build-time `legal-pages.mjs` generates `/legal/privacy.html` and `/legal/cookies.html` from the same `src/content/privacy.json` that React imports. Text is HTML-escaped; a changed root template fails the build. There is one heading, a path-specific title/description/canonical/OG URL, semantic main content and legal/contact navigation. No inline executable code or new third-party loader is added.
2. Exact Nginx `/privacy` and `/cookies` routes serve those documents to **all** user agents. No crawler-only copy or deceptive content is introduced. Slash variants redirect 308 while retaining query parameters; direct `/legal/` access is internal-only. Existing www/HTTPS redirects and private crawler protection remain intact.
3. Existing React `createRoot` replaces the initial legal markup with the usual application, consent controls and the same paragraphs. JavaScript-disabled/crawler clients receive readable notice paragraphs in HTTP HTML without login. The fallback explains that optional analytics/preferences need JavaScript. It does not claim to remove cookies previously stored by another document.
4. Replaced the misleading test comparison with a historical backend fixture: privacy tests now exercise the real static renderer against the frontend source of truth. Actual generated HTTP responses and post-JavaScript browser paragraphs are tested separately.

The production backend JSON is intentionally unchanged and would become unused for these two canonical Nginx routes in this frontend release. Other crawler routes, robots/sitemap/API/media proxying and authentication remain unchanged. No backend synchronization or migration is required for this correction.

## Exact code changes and release scope

Four incremental files differ from the preserved 21-file candidate:

- `legal-pages.mjs`
- `nginx.conf`
- `src/services/privacyCopy.test.js`
- `vite.config.js`

`incremental.patch` contains those changes. Complete frontend release differences against the currently deployed Chess source are **24 files**:

- `legal-pages.mjs`
- `nginx.conf`
- `src/app/App.jsx`
- `src/components/AdContainers.jsx`
- `src/components/AdContainers.test.jsx`
- `src/components/AdSlot.jsx`
- `src/components/Consent.jsx`
- `src/components/Consent.test.jsx`
- `src/components/Seo.jsx`
- `src/components/Tracking.jsx`
- `src/components/Tracking.test.jsx`
- `src/content/privacy.json`
- `src/pages/Public.jsx`
- `src/pages/Public.test.jsx`
- `src/services/advertising.js`
- `src/services/analytics.js`
- `src/services/analytics.test.jsx`
- `src/services/consent.js`
- `src/services/pageReadiness.js`
- `src/services/privacyCopy.js`
- `src/services/privacyCopy.test.js`
- `src/services/privateRoutes.js`
- `src/styles.css`
- `vite.config.js`

`scope.json` records their baseline and candidate hashes; `frontend-only.patch` contains the complete release diff. Everything is inside the isolated `source` directory; root frontend/backend source was not edited. Package manifest/lockfile are unchanged; no dependency installation was needed. Local QA scripts, logs, snapshots, screenshots and report files are evidence, not production payloads. The copied `app/seo` historical fixture is not a backend release artifact and is no longer the privacy parity assertion.

All **769 previously inventoried artifact files** from the earlier Journey preparation verify unchanged. This includes its built candidate. Two new local builds occurred while completing the scoped generator/configuration change; no original artifact or Docker image was rebuilt/overwritten. All 174 explicitly selected Games/Auth/Instagram files in this verification match the current Chess source; the complete 24-file diff independently contains no game, authentication or Instagram source changes. Eight authentication backend source hashes also remain unchanged.

## GA4 configuration and implementation

The production frontend is still Chess image `sha256:d53c9d513a20ae566611a2c8d1e73adab83536f2a3acdce3eb05ac9087bcde53`; API is `sha256:168e63d6de2c9a927c5ce66610ed2202acc9f5e64fa64bf58c9615588d534562`. Existing baseline reproducibility evidence binds the current Chess source to all 74 deployed build files. Opening/closing image pins agree.

Candidate builds use the same public GA measurement configuration as that production baseline. The valid ID is masked **G-...2PP8**, SHA-256 `9f158feef73ad1e608549ad09e23831480b48f6af7634db35d0eb6b90cdc0b1e`; compiled candidate JS contains it. No signing secrets, account credentials or session tokens were collected. Public tag configuration is not proof of property ownership or account settings.

App-level tests verify:

- No GA script before analytics consent; legacy advertising choices normalize to false.
- A manual SPA pageview owner with `send_page_view:false`, readiness/title synchronization, StrictMode and same-URL/hash deduplication, back/forward handling and private/noindex exclusions.
- Manual locations/referrers omit query strings/fragments; free-text search is omitted from custom search events. Blocked pre-consent events are not replayed on grant.
- Withdrawal disables tracking, updates denied consent, and current-tab UI withdrawal reloads without GA. Cross-tab storage updates/clearing disable the existing document's tracker. Advertising consent fields remain denied.

### Real Google-tag network result: FAIL

Unlike the earlier mock-only browser run, `ga-network.cjs` fetched the **existing configured Google tag** only after consent in a loopback QA page. Every Google collection request was intercepted and answered locally; **none was forwarded to a collector**. Other external requests were blocked. No GA loader was installed in production or added to the candidate.

Four manual `page_view` commands produced six observed `page_view` network requests across privacy, movie, search and return-to-privacy navigation. Extra requests included stale titles; one automatically generated location was the synthetic `/search?q=qa-sensitive&token=qa-secret`. These are dummy local test values, not real personal data or credentials. Manual payloads remained sanitized. No GA loader/collection request occurred before consent; cross-tab withdrawal prevented subsequent collection requests in the tested navigation.

The confirmed defect boundary is additional tag-generated history pageviews beyond the manual command stream. Competing enhanced/history measurement in the served tag is the likely source; the exact GA4 admin setting is **unverified without account access**. A manual `send_page_view:false` configuration alone did not prevent the observed behavior. Do not claim that app-level tests establish global query redaction or duplicate prevention. No undocumented flag, history interception, weakened consent or silent analytics shutdown was introduced to conceal this dependency.

`ga-network-results.json` deliberately records `pass:false`; a successful process transport is not a successful security check. The first run's assertion failure is retained in `ga-network-failure.json`. The runnable regression script now exits nonzero if these requirements fail. It must be rerun after account settings are corrected, not repeatedly against unchanged settings.

### Receipt status: UNQUALIFIED

No authenticated GA4 connector/account evidence was available. Intercepted network requests prove generated transport, **not Google's receipt, processing, deduplication or traffic eligibility**. No analytics figures are inferred.

Exact owner/account action:

1. Confirm the property and web stream match the masked/hash-identified deployment ID. Provide an authorized read-only account review or owner screenshots/export; never send passwords or private tokens.
2. In GA4 Admin → Data streams → the web stream → Enhanced measurement settings → Page views advanced settings, review and disable **Page changes based on browser history events** for the current manual-pageview strategy. Review other installed tags/GTM/edge injection. Have an appropriately authorized account editor make changes; this task did not alter account settings.
3. Review automatic site-search, form, outbound-link and other collection that can include full URLs or user input. Disable unnecessary automatic collection or establish a verified redaction configuration. Re-run the intercepted real-tag test; require exactly one sanitized pageview per eligible completed route and zero private/pre-consent/post-withdrawal events. Account settings must be verified, not assumed.
4. With owner-authorized real collection, use Realtime and DebugView (enable debug mode only for the test browser using the Google Analytics Debugger/approved diagnostic method). Record timestamps and sanitized event names, titles, locations and referrers for initial grant, movie/search routes, hash/same-URL, back/forward, private entry and withdrawal in two tabs. Confirm denied consent produces no events. Check one event per expected route in the correct stream. No permanent debug mode is added to this release.
5. Export the latest complete 30-day session breakdown by country/source/medium/landing page/device with engagement and internal/bot context privately. Journey, not this test, evaluates qualifying sessions.

Google documents [SPA virtual pageview/referrer verification](https://developers.google.com/analytics/devguides/collection/ga4/single-page-applications) and [consent default/update behavior](https://developers.google.com/tag-platform/security/guides/consent). Account-side receipt remains a separate mandatory gate.

## Privacy, consent, rights and publisher review

**Technical findings:** candidate text accurately limits query omission to manual events, acknowledges technical identifiers rather than claiming anonymous-only processing, explains withdrawal does not erase earlier data/cookies, and states ads are disabled. GA auto-generated query collection remains a technical blocker requiring account action above. Cross-tab withdrawal passes both unit and actual shared-context browser testing. Cross-tab UI reopening reads the latest saved choice. Storage-write failure visibly reports that choices could not be saved; existing consent may remain effective when a withdrawal cannot be persisted. Consent has no enforced policy version/expiry. These limitations need a reviewed policy and potentially a separate local hardening decision; they are not hidden compliance guarantees.

Existing HTML references Google Fonts/preconnect and movie/poster/media embeds involve additional third parties. This task's no-pre-consent-GA result must not be represented as no external processing anywhere on the site. Review font/embedding/proxy behavior, cookies/storage inventory and processors as part of final disclosures. Current restrictive CSP remains unchanged, including legacy ad-related hosts; an allowed origin does not activate advertising, and removing or expanding CSP permissions was not bundled.

**Human legal/rights decisions:** identify the actual controller/business and appropriate address/contact; confirm retention/deletion practices, service providers, international transfers, rights-request process, children's use, applicable GDPR/UK rules and US state thresholds/opt-outs/GPC where relevant. Do not claim compliance from a banner or a future advertising CMP. Assess whether notices can be published before the operator/retention/rights details currently described as unfinished are finalized. Confirm storage-failure withdrawal handling and consent renewal requirements. No legal approval is claimed.

The live Contact page exposes `otttrackerin@gmail.com` and a 48-hour response aim; this establishes a published contact channel, not legal identity, business registration or an operational response SLA. No enquiry was submitted.

The live Sources page names studios/platforms, TMDB, IMDb, YouTube and possible JustWatch watch-provider data. Attribution and the source page's own statements do not prove commercial redistribution rights. Human review must establish provider contracts/terms, poster/still/trailer licenses, permitted caching and advertising use, required attribution and provenance for overviews/cast/ratings/availability. No confidential provider credentials or movie/media records were accessed or changed for this review.

Provider synopses, cast lists and availability facts are not automatically original editorial value. Publish genuine authored reviews and evidence-based streaming/recommendation guides with perspective, methodology, dates, region and rights evidence. Do not invent viewing experience, article counts or original-content certification. No editorial content was published by this task.

Journey's current [minimum requirements](https://journeymv.zendesk.com/hc/en-us/articles/24633185741723-Journey-Minimum-Requirements) include 1,000 premium sessions over 30 days, connected GA4, original brand-safe content, engagement and regular updates. Meeting a numerical threshold does not guarantee approval; image permissions and traffic quality are reviewed. Owner traffic evidence, correct account connection and publisher confirmation remain required.

## Test evidence and limitations

- **124/124 targeted frontend tests PASS**: privacy static renderer/escaping/root guard, React public content, consent, Tracking/analytics, SEO, search, ad containers and styles. Replaced historical-fixture test with four real-generator cases, a net increase of three tests.
- **103/103 Chess frontend presentation tests PASS** across 12 reported suites: board controls, promotion, keyboard/drag/tap, disconnect safeguards, presentation/movement, review and sound. No live game was joined or interrupted; no backend/authentication recovery tests were run.
- **Production-mode Vite build PASS**, using pinned current-Chess public build inputs and ads preparation false. Existing external-outDir and React Router `use client` warnings remain nonfatal. No dependency changes or Docker image build.
- **6 viewports / 66 built-app page checks PASS** (320, 375, 390, 768, landscape 844 and desktop 1440 widths): no horizontal overflow, headings/control labels, keyboard rejection/focus, disabled advertising control, minimum tested 44px banner buttons, explicit React notice paragraph parity, private routes, no ad elements/requests and no page exceptions. Cookie screenshot at 390px was visually inspected. This is targeted accessibility/layout evidence, not WCAG certification or physical-device/Core Web Vitals field measurement.
- **Actual Nginx PASS** in a labelled disposable container using the existing pinned runtime with read-only candidate dist/config mounts: `nginx -t`, four ordinary/Googlebot legal responses with byte-identical body per route, exact current CSP, slash/query/www/HTTPS handling, direct internal-file denial and admin crawler denial. No production network/volume was attached.
- Initial www redirect assertion failed because this Node fetch implementation discarded the supplied Host override. `host-harness.json` reproduces that behavior; Node HTTP with an actual Host header passed. `crawler-first-attempt.json` is retained. This was a harness defect, not a relaxed application gate.
- **Real Google-tag pageview/URL tests FAIL** as described above; **account receipt UNQUALIFIED**. Mock browser passes do not override this failure.
- **Read-only compatibility/drift PASS**: all 52 production containers retain IDs, images, start/restart counts, state/health and sanitized configuration/mount fingerprints. No added/removed containers remain. Current frontend/API pins unchanged. The exact current-Chess rollback image is locally available. API compatibility is supported by unchanged backend/proxy contracts, source preservation and mocked public-page fixtures; no authenticated production sessions or full backend integration were exercised.
- **QA cleanup PASS**: owned disposable Nginx container removed after both attempts; browser contexts and loopback servers closed. Source node_modules is a junction to existing dependencies, not a service. No production or media volumes modified; no Journey/Grow/AdSense loader marker occurs in candidate JS and browser ad-request count is zero. `AdSlot`/placement boundaries remain inert and no environment variable can enable a provider.

Machine-readable evidence: `copy-comparison.json`, `crawler-results.json`, `live-browser-results.json`, `vitest-results.json`, `test-build-results.json`, `chess-tests.json`, `browser-results.json`, `ga-network-results.json`, `scope.json`, `opening-production.json`, `closing-production.json`. All timestamps are UTC in evidence; 22 October 18:xx UTC is 23 October 02:xx SGT.

## Independence, rollback and approval checklist

**Resolved locally:** shared browser/crawler legal copy without API dependency; canonical legal routes and readable initial HTML; no new script/CSP permission; source isolation; targeted regression/build/layout/Chess checks; original artifact preservation; QA cleanup and no observed production drift.

**Remaining technical blockers:** resolve and requalify tag-side history duplicates/full-query collection; verify account stream/settings/receipt; decide storage-failure withdrawal and consent renewal requirements; complete new immutable frontend artifact and deployment-journal qualification after source/account/legal sign-off. No deployment-ready image digest is invented for this source-only build.

**Human approvals/evidence:** finalize privacy/controller/processor/retention/rights/consent policy, substantiate commercial content/image rights and original editorial value, verify GA ownership/traffic and Journey account status. These cannot be replaced by more local tests.

**Eventual frontend-only operation:** build only this reviewed isolated frontend source after blockers clear, bind its immutable image digest and current production drift baseline into the existing qualified recovery-journal deployment entrypoint, and qualify only the frontend Compose service with no dependencies/rebuilds of other services. Obtain fresh scoped production authorization and maintain holds until an approved window. Never use the obsolete paired Journey API/frontend commands or the pre-Chess rollback image. There is no migration/media change to roll back.

**Rollback target:** current frontend `sha256:d53c9d513a20ae566611a2c8d1e73adab83536f2a3acdce3eb05ac9087bcde53`, API unchanged. Qualify that pinned frontend rollback through the existing journal before deployment. It preserves Chess, but restores older privacy/tracking and conditional legacy AdSense behavior; it is not a privacy-safe or always-ads-disabled fallback merely because its image is pinned. Approve a rollback privacy/ads containment policy before production execution. This task did not prepare or execute production mutation commands.

**Before Journey application:** owner evidence of current qualifying sessions, connected GA4, ownership/contact and content/image rights; publisher review/approval is still external. Dashboard preparation can proceed independently, but no readiness/acceptance claim is made.

**Before live ads:** approved account-specific instructions, appropriate updated notices/CMP and vendor choices, ads.txt/onboarding/identity completion, private/Games/auth/admin route exclusions including SPA vendor teardown, acceptable restrictive CSP/custom-framework integration verified with Journey support, layout/performance tests and separate explicit activation approval. Do not guess advertising domains or relax CSP. Existing inert placement components are preparation, not an approved ad integration.

**Recommended next action:** the GA4 owner reviews competing automatic collection and supplies stream/settings/DebugView evidence, while the operator resolves the listed privacy and content-rights decisions. Then rerun the failed intercepted network regression and account receipt check. Production and advertising remain NO-GO; all release holds remain in force.
