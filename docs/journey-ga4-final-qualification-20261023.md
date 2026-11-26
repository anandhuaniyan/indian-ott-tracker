# Journey GA4 correction and final privacy qualification — 23 October 2026

**All four readiness decisions remain NO-GO.** Two confirmed local defects were corrected and regression-tested, but the real configured Google tag still emits competing history pageviews. The stream owner must disable that account-side mechanism and provide settings/receipt evidence. No GA4 account setting, production service, database, authentication code, game, media or release hold was changed.

## Decisions

- **A — Local candidate: NO-GO for complete qualification.** Local corrections, source integration, privacy rendering, targeted unit/Chess/browser checks and build pass. Real Google-tag collection fails four navigation expectations and includes a synthetic query string. Do not convert unit-test success into end-to-end analytics sign-off.
- **B — Independent frontend deployment: NO-GO.** GA4 history/settings/receipt, final privacy/rights decisions and a new pinned image/journal-bound operation remain unresolved. Technical frontend-only isolation passes; blocked authentication work is not included.
- **C — Journey application readiness: NO-GO.** Correct connected GA4 property, qualifying traffic, original-content/image rights and publisher review remain unqualified. This is not a publisher rejection.
- **D — Live advertising activation: NO-GO.** No verified publisher approval/account-specific script, CMP lifecycle, ads.txt/onboarding, legal clearance or acceptable restrictive CSP integration. All advertising remains hard-disabled.

## 1. Confirmed pageview root cause

The candidate has one application loader (`Tracking.jsx`) and one application pageview emitter (`analytics.trackPageView`). Source inspection found no second analytics library, standalone GTM container, competing application config initializer, or development-only pageview path. Config is initialized once per document; consent updates and StrictMode replay are deduplicated in unit tests. Reload/new-tab initialization is a new document, not duplicate script injection in one document.

The existing Google tag was fetched only after analytics consent in isolated QA. Its served resource includes `__ccd_em_page_view` configured with **`vtp_historyEvents:true`**. The same resource contains site-search/form/scroll and other enhanced-measurement modules; their presence alone does not prove every event is active. The runtime history flag, actual generated pageviews and the automatic-only diagnostic establish the competing pageview path; no authenticated view of the GA4 admin UI is claimed.

In `automatic-only.json`, the browser suppressed **all manual `page_view` commands** without modifying the actual downloaded Google library or its config. Initial load/grant/consent refresh emitted no pageview. Three history navigations nevertheless generated three pageviews, including the synthetic query string. `movie_view` was a separate legitimate feature event, not a duplicate pageview.

This is the documented difference between initial/config pageviews and Enhanced Measurement history pageviews: **`send_page_view:false` does not disable history measurement**. Google requires the web stream's Enhanced Measurement history option to be disabled for manual ownership. See [Google's manual/history pageview instructions](https://developers.google.com/analytics/devguides/collection/ga4/views?technology=websites).

### Correction to earlier evidence interpretation

The earlier report retained six pageview records for four manual commands. Its parser combined request query/body values and did not correctly enumerate newline-delimited batched POST events. Therefore six was not a reliable full event count, and exact historical batch contents cannot be reconstructed from the reduced record. The mismatch was real, but request counts and event counts must be kept separate.

The new parser merges shared request parameters with **each** POST event line, trims CRLF, retains event name/location/title/referrer and selected non-sensitive fields, and excludes transport identifiers. No client/session IDs or credentials are saved in this evidence. Request arrival action is not automatically the triggering action; an automatic-only diagnostic demonstrated delayed batching. The final matrix waits 11.5 seconds after each action and records commands/history plus payloads. This is bounded test observation, not a guarantee about all future batching delays.

Final candidate result: **15 intercepted requests containing 17 events: 14 `page_view`, 2 `movie_view`, 1 `scroll`.** Ten pageviews were intended. Four specific transitions had two pageviews instead of one; other tested transitions did not duplicate. Scroll and movie-view events are legitimate different event types and were not counted as pageview failures. No intercepted collector request was forwarded to Google.

## 2. Local fixes and exact changed files

The new integration candidate is `ops/journey-ga4-final-20261023/source`. Six incremental files differ from the preserved crawler/privacy candidate:

- `src/components/Consent.jsx`
- `src/components/Consent.test.jsx`
- `src/components/Tracking.jsx`
- `src/components/Tracking.test.jsx`
- `src/content/privacy.json`
- `src/services/consent.js`

### Stream-scoped page context

Initial config assigned stream-scoped page location/title/referrer. Later navigation used global `gtag('set', ...)`, which has lower precedence, so custom events inherited initial-page context. The diagnostic's `movie_view` carried the homepage context. This was an application defect separate from duplicate pageviews.

Tracking now uses documented `gtag('config', sameId, {update:true, send_page_view:false, page_location, page_title, page_referrer})` on an eligible new navigation after initialization. Initial config remains one per document. A repeated consent update or same-URL/hash navigation does not issue another context update/pageview. Explicit manual event fields remain sanitized. No new library or undocumented automatic-measurement flag was added.

Google documents [event/config/global parameter precedence](https://developers.google.com/tag-platform/gtagjs/reference#parameter_scope) and the [non-emitting update option](https://developers.google.com/analytics/devguides/collection/ga4/reference/config#update). The final real tag emitted two legitimate `movie_view` events with `/movies/1` and **Local QA Film | OTT Tracker**; the first movie transition's referrer is the homepage. The observed stale custom-event context is corrected. Competing automatic history measurement remains active and can still use a raw URL.

### Failed consent persistence

Previously a failed withdrawal write left the old stored grant effective. The new document-local denial overrides it immediately, dispatches the normal consent update, and attempts to remove the stale `ott-consent` value (removal can work when quota prevents a write). Optional analytics stops in that document; failed writes never create a new grant. A later successfully persisted explicit choice can clear the document-only block.

If **both write and removal are unavailable**, no persistent or other-tab guarantee is possible from that in-memory safeguard. The UI and shared cookie notice now explain this, instruct the visitor to clear stored choices/close other tabs before reloading, and do not silently reload into the old grant. Normal persisted cross-tab withdrawal and current-tab reload withdrawal pass the real-tag test. Storage-failure hardening is unit-tested; fully blocked storage across reload/other tabs remains a disclosed limitation, not a compliance claim.

Three new regression cases failed before these fixes: **124 passed / 3 failed** (`regressions-before-fix.json`). After correction: **127 passed / 0 failed**. No authentication/session cookie handling changed; only the `ott-consent` preference key is removed in this failure path.

## 3. Pageview ownership model

The intended owner is **the application's manual pageview emitter**, after a matching eligible route/title readiness signal and analytics consent.

- One initial view when a ready eligible document first becomes consented; no view before consent and no duplicate from repeated consent updates.
- One view per completed eligible pathname/query-state navigation, including back/forward returning to a different state. Query-only search/filter changes intentionally count as navigation, while transmitted manual location remains pathname-only. A hash-only or same-URL push is zero.
- Reload/deep-link/new-tab creates a new document and one eligible consented view. Private/noindex routes are zero and clear the manual referrer chain.
- Manual titles match ready content; first external referrer is origin-only, subsequent eligible views reference the previous sanitized public page. Queries/fragments/free-text are omitted from manual payloads.
- A configured Google tag loads only after consent. Advertising purposes remain denied. Withdrawal disables collection and normal same-tab withdrawal reloads; denied documents do not load the tag. Cross-tab storage withdrawal stops the existing document.
- Existing consented feature events remain separate event names, with no retrospective replay of pre-consent activity. No analytics was silently disabled as a substitute for fixing ownership.

**Required uncompleted part:** the account owner must disable competing Enhanced Measurement history pageviews and review other automatic collection. Source config alone cannot establish this property-level condition; the final run proves it is still unmet. No live setting was changed by this task.

## 4. Real Google-tag browser collection matrix

The final matrix used a fresh, frozen `qualified-dist` manifest, real configured Google code, synthetic local API fixtures and loopback pages. Every analytics collector call was intercepted and answered locally. The library was not edited or replaced with a mock for the final run. Commands were wrapped only for evidence logging; the earlier automatic-only diagnostic is explicitly separate.

- initial denied homepage: expected **0**, observed **0** pageviews — PASS.
- grant analytics on homepage: expected **1**, observed **1** pageviews — PASS.
- consent update without navigation: expected **0**, observed **0** pageviews — PASS.
- homepage to movie detail: expected **1**, observed **2** pageviews — FAIL.
- movie detail to search: expected **1**, observed **2** pageviews — FAIL.
- query-string navigation: expected **1**, observed **2** pageviews — FAIL.
- hash-only navigation: expected **0**, observed **0** pageviews — PASS.
- back over hash-only entry: expected **0**, observed **0** pageviews — PASS.
- back to previous search state: expected **1**, observed **1** pageviews — PASS.
- forward to changed query state: expected **1**, observed **1** pageviews — PASS.
- private route: expected **0**, observed **0** pageviews — PASS.
- return public privacy route: expected **1**, observed **2** pageviews — FAIL.
- page reload with saved grant: expected **1**, observed **1** pageviews — PASS.
- direct movie deep link with saved grant: expected **1**, observed **1** pageviews — PASS.
- cross-tab withdrawal: expected **0**, observed **0** pageviews — PASS.
- navigation after cross-tab withdrawal: expected **0**, observed **0** pageviews — PASS.
- reload denied direct deep link: expected **0**, observed **0** pageviews — PASS.
- reject optional analytics: expected **0**, observed **0** pageviews — PASS.
- grant then current-tab withdrawal: expected **1**, observed **1** pageviews — PASS.
- withdraw in current tab and reload: expected **0**, observed **0** pageviews — PASS.

Overall: **16 of 20 step expectations PASS; four FAIL**. Sum: intended **10**, observed **14** pageviews. In addition, **query minimization FAILS** because the automatic search-history pageview contains the dummy `/search?q=qa-sensitive&token=qa-secret`; manual pageview location is `/search`. The query also propagates through automatic history referrers where observed. These are synthetic QA values, not real user information or credentials.

Corrected context is visible in `matrix-progress.json`/`real-tag-matrix.json`: movie and search titles/referrers now match their pages, including custom `movie_view`. Extra history pageviews remain extra even where their corrected titles match. No extra initial view or consent-update view was observed; hash-only/back-over-hash steps were zero. Back/forward-to-different-state each produced one in this tested sequence; do not claim every navigation duplicates.

Evidence includes `automatic-only.json`, `real-tag-matrix.json`, `matrix-progress.json`, script/config fingerprints, sanitized commands/history and per-step payloads. `real-tag-matrix.cjs` **exited 1** because mandatory expectations failed. It must not be treated as successful delivery because transport executed or the broader unit suite passed.

Harness issues were investigated: the first homepage request failed because the loopback fixture incorrectly rejected its own root directory. That local test guard was corrected; the retained `real-tag-harness-error.json` is not an unresolved production HTTP failure. A diagnostic matrix was run while its output directory changed; it is explicitly labelled `diagnostic-matrix-not-final.json`/note and excluded from immutable final-candidate evidence. The final run used the fresh frozen directory after build completion. Previously qualified candidate directories were never changed.

## 5. GA4 account and receipt status — UNQUALIFIED

No GA4 tool/connector was available. Browser inventory exposed only the in-app browser and MCP Apps, both without open tabs; no authenticated analytics session was available. Owner settings evidence was requested, but no answer/account proof arrived during qualification. No credentials/tokens are requested in reports. The unchanged measurement ID is masked **G-...2PP8**, SHA-256 `9f158feef73ad1e608549ad09e23831480b48f6af7634db35d0eb6b90cdc0b1e`; built output matches the current production baseline configuration.

**Receipt is UNQUALIFIED.** Seventeen intercepted local events were **not sent** to Google and cannot establish processing, traffic, eligibility or Realtime/DebugView receipt. Fetching the real script establishes its behavior only in the test environment.

Exact actions to close the account gate:

1. Owner confirms the intended property/web stream matches this deployment's ID and has appropriate ownership/access. Provide a dated settings screenshot or an authorized read-only review, without credentials.
2. An authorized property **Editor or above** opens Admin → Data streams → web stream → Enhanced Measurement settings → Page views advanced settings, and disables **Page changes based on browser history events** for this manual model. Review automatic site-search/form collection and other Google tag automatic detection; disable unnecessary sensitive collection or establish verified redaction. Check for GTM/edge/other tag duplication. This is an account change, not a local source patch; it was not performed here. [Google's settings guidance](https://support.google.com/analytics/answer/9216061?hl=en).
3. After confirmed settings propagation, rerun the frozen real-tag matrix once. Require 10 intended/10 observed pageviews for this exact sequence, zero private/denied/withdrawn collection, correctly sanitized location/referrer/title, and separately classified legitimate feature events. New failures require investigation; do not edit the Google response or suppress unexpected collector requests to manufacture a pass.
4. Owner performs a small authorized real-collection session with debug mode restricted to their test browser (approved debugger/Tag Assistant). In the correct GA4 property, open **Admin → DebugView** and **Reports → Realtime**, record test time/timezone and check the expected named events and page locations/titles/referrers through initial grant, movie/search, query/back/forward, reload/deep-link and withdrawal. Confirm absence on denied/private/withdrawn steps. Explain any internal/developer filters and diagnostic delay. Share redacted screenshots/event details, not session tokens.
5. Preserve dated stream settings, successful intercepted matrix and account receipt evidence as separate sign-offs. Then provide a private latest complete 30-day sessions-by-country/source/landing/device export and engagement/invalid-traffic context for Journey evaluation. No traffic numbers were inferred here.

## 6. Privacy and content-rights findings

### Technical PASS

- Shared legal JSON generates UA-independent initial HTML and React paragraphs. Privacy/cookie pages are public without login; ordinary/Googlebot-compatible Nginx responses match byte-for-byte per route. Canonical/HTTPS/www/slash behavior and existing private crawler restrictions pass; CSP is byte-identical to production.
- Notices describe identifiers/technical processing, manual event minimization, analytics consent, withdrawal limits and disabled advertising. Cross-tab withdrawal works normally; local storage-failure behavior is now accurately disclosed and safer.
- No AdSense, Journey or Grow loader occurs in built candidate JS; ad components remain inert, and no environment setting enables a vendor. Advertising checkbox is disabled; historical grants normalize to false. Browser QA observed no ad requests/layout containers.

### Technical FAIL / limitation

- Real automatic history collection still duplicates four manual views and includes a query string. Manual-field guarantees are not global Google-tag guarantees. Account setting correction is mandatory.
- Complete blocking of persistent storage cannot persist a withdrawal across reloads or reliably notify every other tab. The current document fails closed and the limitation is visible; a stricter persistent consent strategy cannot be claimed to pass from this change. Decide its policy requirements before deployment.
- Consent has no enforced renewal/policy version. Whether/how renewal is required needs a defined policy; do not claim indefinite consent is approved.
- Existing Google Fonts/preconnect, posters, external links and embeds require a whole-site processor/cookie inventory. No-before-consent-GA is not proof of no third-party network activity anywhere. Browser tests are targeted, not a complete cookie/legal certification.

### Requires legal/rights review

- Controller/business identity/contact, retention, deletion process, processors/international transfers, applicable jurisdictional rights, children, US privacy opt-outs/GPC and the storage-failure/renewal policy need human review. The published contact address is a channel, not legal-identity or compliance evidence. No legal approval is claimed.
- Movie details display `movie.overview`, poster/backdrop paths, cast/crew/ratings and availability from supplied data. Rendering that information, caching images or writing a Sources page does not prove commercial rights or original authorship. No records/media were changed; no provider secrets were inspected.
- Obtain provenance/contracts and commercial permissions for posters/stills, metadata/synopses, ratings, trailers and watch-provider information. [TMDB's official FAQ](https://developer.themoviedb.org/docs/faq) distinguishes non-commercial developer use and commercial licensing, and specifies approved-logo/notice attribution. [IMDb's data guidance](https://help.imdb.com/article/imdb/general-information/can-i-use-imdb-data-in-my-software/G5JTRESSHJBBHTGX) and [photo/video guidance](https://help.imdb.com/article/imdb/general-information/can-i-use-a-photo-or-video-from-your-site-for-my-web-site-or-publication/G7V6PHXKDLLK7AS6) do not establish this site's commercial permissions. No license is presumed from API accessibility or attribution.
- The frontend source scan found generic Sources text asserting attribution, but did not establish the required TMDB approved-logo/non-endorsement presentation or a commercial agreement. Verify actual contracts and required attribution in an approved About/Credits plan; treat the existing assertion as unverified. Do not invent permissions or add an endorsement claim. Backend-rendered Sources parity would need qualification if that page is changed later.
- Confirm actual original editorial output with named authors, genuine viewing/research, original analysis, sources/check dates and correction policy. Provider descriptions and cast/availability facts alone do not certify editorial value. No synthetic review or Web Series feature was introduced.

### Requires Journey confirmation

Publisher acceptance, connected GA4/traffic quality and qualifying sessions, content/rights expectations, and eventual custom-React wrapper/CMP/private-route teardown/CSP integration remain external. No application/approval or live-ad eligibility is claimed. Use the official Journey requirements referenced in the earlier readiness report; no invented analytics, word-count threshold or publisher guarantee is supplied here.

## 7. Integration, isolation and compatibility

Original candidate: `ops/journey-advertising-20261023/source` (21-file Journey diff). Newer legal candidate: `ops/journey-privacy-ga4-20261023/source` (24-file diff). This task's integrated source overlays only the six files listed above onto the latter. **All 769 original artifact hashes and all 394 privacy-candidate artifact hashes remain unchanged.**

`INTEGRATION.md`, `incremental.patch`, `frontend-only.patch`, `scope.json` and `integrate.cjs` define/reproduce the integration without deploying. Reconstruction into a fresh directory matched **all 278 source files** byte-for-byte. Existing/outside-workspace destinations are rejected. Package/dependency manifests and measurement configuration are unchanged. No second library or dependency install occurred.

The complete release still differs from deployed Chess source in **24 frontend files**, listed in `scope.json` and full patch:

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

No authentication/backend source or database migration is included. All 174 explicitly selected Games/Auth/Instagram files match current Chess source, and eight authentication backend source hashes remain unchanged. Frontend game-presentation tests pass; production matches were not joined/interrupted. API compatibility is based on unchanged contracts/proxy paths and mocked public fixtures, not a full authenticated production integration test.

Read-only opening/closing production inspection shows the same **52 containers** with unchanged IDs/images/start times/restarts/health and sanitized configuration/mount fingerprints; no additions/removals remain. Frontend is `sha256:d53c9d513a20ae566611a2c8d1e73adab83536f2a3acdce3eb05ac9087bcde53`; API is `sha256:168e63d6de2c9a927c5ce66610ed2202acc9f5e64fa64bf58c9615588d534562`. Existing 74-file Chess baseline reproduction evidence remains applicable to that unchanged pin. No Games, Instagram, OTT correction, media or authentication operation was performed.

The future independent rollback target is the current pinned Chess frontend, whose image remains available; do not use the pre-Chess Journey rollback or paired API release. That older current-production frontend also restores older privacy/tracking and conditional legacy AdSense behavior, so a privacy/ads containment policy must be approved for rollback. No new deployment image or journal-bound release was prepared while mandatory analytics gates fail.

## 8. Verification and cleanup

- **127/127 targeted tests PASS**, including GA4 manual ownership/stream update, consent/storage-failure, cross-tab withdrawal, renderer/privacy parity, SEO, search, inert ads and styles. Three regression cases were red before local fixes and green afterward.
- **103/103 relevant Chess presentation tests PASS**, including movement, board/keyboard/drag/tap controls, promotion, review/disconnect safeguards and audio classification. No authentication recovery or unrelated backend suites ran.
- **Production Vite build PASS** with current-Chess public inputs, unchanged GA ID, ads preparation false and no dependency changes. Final `qualified-dist` is fresh and hash-frozen; diagnostic `candidate-dist` is not a release payload. Existing React Router directive and external-outDir warnings are nonfatal. No Docker image rebuild occurred.
- **66 responsive page checks across six viewports PASS** (320/375/390/768/landscape 844/desktop 1440 widths), including legal paragraph equality, consent keyboard/focus/44px banner controls, headings/control labels, no overflow, no ad elements/requests and no page exceptions. Updated 390px cookie screenshot was visually inspected. This is not WCAG certification, physical-device testing or field Core Web Vitals evidence.
- **Disposable real Nginx PASS**: syntax, legal response equality for ordinary/Googlebot-compatible UAs, same CSP, canonical redirects, query behavior, private-crawler denial and direct internal-file denial. Final checks used `qualified-dist`; the labelled container was removed.
- **Real Google-tag matrix FAIL**, 16/20 step expectations passing, 10 intended/14 observed pageviews, automatic query exposure. This failure is retained and blocks release.
- **GA4 processing/receipt UNQUALIFIED**, no authenticated account proof. Interception was intentionally not delivery.
- **Isolation/drift/cleanup PASS**: frozen build and source hashes, both earlier candidates preserved, zero production drift, owned QA containers removed, browser contexts/loopback servers closed. No production DB/media/Redis changes, API restart, ad activation, auth modification or hold removal.

Rerunnable evidence scripts return failures rather than silently approving a gate: the real-tag matrix exits nonzero on mismatch; the local test/build wrapper now propagates subprocess failures; source/drift verification rejects a changed production fingerprint. No failed mandatory gate was bypassed.

## 9. Remaining blockers and next action

The next required action is **owner-side GA4 history/automatic-collection correction plus dated settings evidence**, followed by one repeat of the frozen collector-interception matrix and authorized minimal DebugView/Realtime receipt check. No more repeated tests against unchanged account settings are needed. Preserve the existing Measurement ID.

Complete the listed privacy/controller/consent decisions and commercial image/metadata/attribution evidence separately. After mandatory technical and human gates pass, qualify an immutable frontend-only image and integrated recovery-journal rollback operation, reconcile current drift/holds, and request new explicit production authorization. No deployment command, database change, authentication work, signing-key/session operation or live advertising is authorized by this report.
