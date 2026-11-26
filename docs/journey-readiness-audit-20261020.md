# OTTTracker.in — Journey advertising readiness audit

Audit date: 20 October 2026 (Asia/Singapore). Scope: local source, official documentation, existing frontend tests and an isolated frontend build. **Decision: preparation can proceed; advertising launch is blocked pending evidence and fixes. This is not Journey approval.**

No production deployment, service restart, database access, production data change, Cloudflare change, advertising installation, or publisher application was performed. This report and its design appendix are proposals; application source remains unchanged. The working tree already contains extensive unrelated changes; this audit does not certify those changes for release.

## 1. Eligibility and current official requirements

Journey's current [minimum requirements](https://journeymv.zendesk.com/hc/en-us/articles/24633185741723-Journey-Minimum-Requirements) specify at least **1,000 premium sessions over 30 days**, a connected GA4 account, original brand-safe content, an engaged audience and regular updates. Under-threshold traffic, incompatible platforms and extreme safety concerns or excessive AI can disqualify a site. Meeting minimums does not guarantee acceptance.

Mediavine's [current program update](https://www.mediavine.com/blog/two-years-of-journey-by-mediavine/) identifies premium markets such as the US, UK, Canada and Australia. Grow is optional; a 30-day Grow installation is no longer a prerequisite. Do not use older 10,000-session or mandatory-Grow guidance. India-focused subject matter is not itself disqualifying, but Indian traffic alone does not establish the premium-session threshold. Have Journey resolve country classification rather than guessing a complete premium-market list.

Applications start at publishers.mediavine.com/join and use GA4. [General Mediavine evaluation guidance](https://help.mediavine.com/what-does-it-take-to-get-approved-by-mediavine) also calls for good Google advertising account standing and clean human traffic.

Eligibility assessment:

- **Traffic: unknown.** No GA4 property access, sessions export, country breakdown or Journey dashboard was available. Request the latest complete 30-day sessions by country, source/medium, landing-page group and device, with engagement and bot/internal-traffic context. Distinguish sessions from users/pageviews. Separate editorial/catalogue audiences from game traffic for analysis without altering raw reporting. Journey decides which sessions qualify.
- **Platform: supported in principle, integration unqualified.** Journey explicitly documents [React/custom-built sites](https://journeymv.zendesk.com/hc/en-us/articles/55037817279771-Installing-the-Journey-Script-Wrapper-on-a-Custom-Built-Site). It asks custom sites to request page-load listeners through its Dashboard Error Form. Support must confirm async content readiness, route exclusions and navigation teardown for this exact SPA before launch.
- **Originality: material risk.** Movie templates predominantly render metadata; the local advertising-quality score does not establish editorial authorship. Published content quantity, originality and rights cannot be certified without a representative published corpus and provenance review.
- **Trust pages: source-level foundation present.** About, contact, methodology, sources, corrections, editorial policy, privacy, terms and cookies have routes and footer links. Public reachability and deployed parity were not established.
- **Privacy and ad compatibility: not launch-ready.** Consent/disclosure mismatch, CSP restrictions, ad-network transition and game exclusions require work below.
- **Ownership, account standing, identity and image permissions: unverified.** Supply publisher/account evidence and a rights register. Do not infer licensing from an image being available at a metadata provider URL.

## 2. Evidence boundaries

Primary source inspected: `frontend/src/app/App.jsx`, `main.jsx`, `components/{Tracking,Consent,AdSlot,Seo,ui}.jsx`, `services/{analytics,consent,privateRoutes}.js`, `pages/{Public,Search}.jsx`, styles, Vite config, Dockerfile, Compose frontend build arguments, `frontend/nginx.conf`, `app/services/content_quality.py`, `app/models/editorial.py`, public article handlers and `app/seo/__init__.py`.

Only nonsecret configuration templates were reviewed; production credentials were not needed. Local source is not proof of the currently deployed bundle or Cloudflare settings.

Public web retrieval returned a homepage title but no readable body; privacy and updates retrieval failed. Direct public HTTPS checks from the execution environment failed DNS resolution for homepage, privacy, ads.txt and updates. These are **inconclusive access checks, not proof of a site outage**. No live browser/mobile screenshots, production GA network payloads, GA4 DebugView, CrUX or Lighthouse measurements were obtained. No numerical CWV pass or production tracking success is claimed.

## 3. Blockers and recommended fixes

### B1 — Establish traffic and account eligibility (application gate)

Owner: publisher. Produce the GA4 30-day breakdown above, connect the correct property in Journey when applying, and establish account standing/ownership. Check self-referrals, duplicate tags and spikes from campaigns/bots. Avoid buying or incentivizing traffic. Save dated exports privately, not in the repository.

### B2 — Prove editorial value and rights (application gate)

Owner: editorial. `Movie` prints `movie.overview`, cast, external ratings, artwork, trailers and streaming records. `evaluate_movie_ads_quality()` awards points for overview length, artwork, credits and other metadata, with a threshold of six; this measures completeness, **not originality**. A rich imported record can pass it without any original writing.

Replace reliance on that score for future Journey eligibility with an explicit reviewed editorial/safety/rights decision. Review movie descriptions for provider provenance and permitted reuse; don't label paraphrased provider summaries as independent reviews. Maintain source attribution and permissions for posters, stills, cast portraits, trailers and quotes. Moderate comments and Dream Cast content; avoid ads beside unsafe or unreviewed material. The application must represent the whole site's real content mix, including AI-assisted stories and interactive content.

### B3 — Align consent implementation, policy and CMP (launch gate)

Owner: frontend/privacy. `Tracking` loads gtag whenever an ID exists, sends denied default consent where no choice exists, then queues manual pageviews. This is an advanced-consent-style setup capable of cookieless requests; it is **not** the policy's promise that analytics scripts load only after consent. `anonymize_ip` and denied storage are not proof that no personal data is processed. The policy's “only aggregated” wording is also too broad for event-level collection.

Choose and document the analytics consent model. Given the current promise, a basic blocking model is the simplest proposed fix: load optional GA only after analytics consent, send the current sanitized pageview once after grant, and honor withdrawal. If choosing another model, assess its legal basis and update disclosures before release. Do not automatically map a coarse advertising checkbox to all vendor/purpose permissions.

The existing banner provides separate unchecked optional categories, reject, save, reopen, validation and a reload on preference save. These are useful foundations. It does not implement vendor/purpose consent, TCF/GPP, GPC, policy-version expiry or a verifiable consent history. Journey's [CMP](https://journeymv.zendesk.com/hc/en-us/articles/38826992761115-Journey-Consent-Management-Platform-CMP) uses ConsentManager and industry frameworks; its [FAQ](https://journeymv.zendesk.com/hc/en-us/articles/38835119439899-FAQ-Journey-s-New-Consent-Management-Platform-CMP) describes geography-dependent choices and Journey-managed programmatic-ad settings. Use account-specific onboarding to resolve how it coexists with analytics preferences. Avoid competing banners and contradictory consent states.

### B4 — Confirm pageviews and eliminate sensitive payloads (measurement gate)

Owner: frontend/analytics. See section 4. Manual navigation emission works in local tests, but deployed receipt, history auto-measurement, correct titles/referrers and sensitive-data filtering remain open.

### B5 — Enforce exclusions for all SPA transitions (launch gate)

Owner: frontend/Journey. `isPrivateRoute()` excludes admin, auth, deep-search and several transactional routes but **does not exclude `/games`**. The generic loader can therefore load existing AdSense on a game route if configured and consented, even if that page has no explicit slot. A script loaded on an eligible page also persists across client-side navigation to excluded pages. Slot hiding alone cannot stop automatic anchors, overlays, refresh timers or CMP/network effects.

Use a strict positive allowlist and explicit denials for `/games` and descendants, `/admin`, auth/token routes, `/deep-search`, `/search?mode=deep`, support/request/payment flows and reader gameplay/interactive chapters. Default unknown routes, errors, empty results and unsafe/unreviewed content to no ads. Confirm vendor-supported exclusion and teardown, including auto placements; if reliable SPA teardown is unavailable, use a fresh document transition across ad boundaries after support review. This is required before enabling the wrapper.

### B6 — Resolve Nginx CSP and edge behavior (launch gate)

Owner: frontend/security/Journey. The source CSP allows selected Google endpoints but not Journey's wrapper or its dynamic demand chain. Strict `style-src 'self'` and restrictive frame/connect/img policies also need qualification. Google Fonts are requested by `index.html` but the current CSP does not permit their stylesheet/font hosts, an independent existing conflict. Inline style usage in the app also merits browser-console verification.

Journey's [CSP guidance](https://journeymv.zendesk.com/hc/en-us/articles/55945386401947-Why-Your-Content-Security-Policy-Shouldn-t-Allowlist-Ad-Domains) says static ad-domain lists become incomplete and discusses upgrade-insecure-requests and nonce/strict-dynamic alternatives. **Do not simply remove the current CSP or paste that example into production.** `upgrade-insecure-requests` alone is not equivalent XSS protection; adding it does not neutralize existing restrictions. A nonce-based approach needs fresh per-response nonces, matching script attributes and cache-safe response generation, which the current static Vite/Nginx build does not supply. `strict-dynamic` covers script trust, not every image/frame/connect rule. Prepare a reviewed full policy in isolated staging, coordinate with Journey, and observe report-only violations before enforcing a changed policy. This report proposes no security-header mutation.

Cloudflared is configured in Compose; live WAF, Rocket Loader, Transform Rules, cache behavior and response-header overrides are unknown. Verify Rocket Loader/script optimization exclusions per official wrapper attributes and [optimization guidance](https://journeymv.zendesk.com/hc/en-us/articles/24233502730267-How-to-Resolve-Script-Optimization-Conflicts). Don't wrap vendor ad iframes in a second lazy loader. Allow legitimate onboarding checks through scoped rules rather than disabling WAF globally. Check both edge and origin headers; multiple CSP policies intersect rather than overwrite each other.

Nginx routes recognized crawlers to FastAPI `/_render`; browsers receive the SPA. Verify equivalent editorial content, legal pages, status codes and availability for both paths. Current source `X-Frame-Options: DENY` controls embedding this page, not its outbound ad iframes; outbound frames are governed by `frame-src`. Keep unrelated protections unless a proven incompatibility requires review.

### B7 — Transition existing ad code and ads.txt correctly (launch gate)

Owner: frontend/API/publisher. Current components and Vite ownership metadata target AdSense, not Journey. Do not run competing inventory by accident. The current `/ads.txt` API generates only a single Google seller record from `ADSENSE_PUBLISHER_ID`, while Journey supplies its own complete account file. Nginx already proxies this root path to the API, so adding a frontend static file alone would not change the served file. After approval, prepare an explicit ads.txt serving/update strategy using the real dashboard file, preserve required authorized sellers, validate GET/HEAD, HTTPS apex/www behavior and cache freshness. Never fabricate seller IDs or copy another publisher's file. Follow [custom-site ads.txt guidance](https://journeymv.zendesk.com/hc/en-us/articles/24703689013403-How-To-Install-Ads-txt-For-Custom-Sites-Not-On-Wordpress-Squarespace-Shopify-or-Blogger).

### B8 — Qualify layout and performance (launch gate)

Owner: frontend. Source review finds responsive grids, narrow-screen rules, image aspect ratios, asynchronous image decoding and route-level lazy imports. The consent dialog has a viewport-height limit, scroll support and 44px controls. These support mobile use but do not establish a visual pass.

Risks: `Art` lazily loads all images, including movie hero/poster candidates for LCP; the hero uses `original` as its fallback image size. The shared `Public` module bundles many public pages into one chunk. The existing `.ad-slot` reserves only 90px and is absent until consent; larger creatives or consent-driven insertion can shift content. Fixed consent and future anchor ads can overlap. Async API loading replaces a loading view with substantial content and needs measured layout stability.

Prioritize eager/high-priority loading only for the actual above-fold LCP image, suitable responsive sizes and dimensions, while keeping lower content lazy. Use supported placement reservation rules and stable content skeletons. Avoid above-fold ad insertion, late collapse of visible no-fill containers and arbitrary creative-size assumptions. Do not put ads inside interactive cards, forms, carousels, watch buttons or controls.

## 4. GA4 verification results

**Verified locally:** `main.jsx` mounts `Tracking` inside `BrowserRouter`. One effect configures GA once with `send_page_view:false`; another watches pathname and search. `analytics.trackPageView(location)` constructs page_path and page_location, with document.title. Commands use Google's required Arguments format. Existing tests confirm one initial manual pageview plus one on navigation to Discover, single script/config initialization, no-op without an ID, consent updates and no manual pageview on private token routes.

**Not verified in production:** real measurement ID in the deployed artifact, property ownership, successful `g/collect` delivery, GA4 processing, event deduplication and Journey access. Local tests stub GA; they do not load Google's real script.

Remaining defects/risks:

1. `send_page_view:false` disables config emission; it does not establish the property's Enhanced Measurement history settings. Pick one tracking owner. For the current manual implementation, disable automatic history-based pageviews in the property and check all duplicate GTM/GA injections. Private-route auto-events must also be prevented.
2. Tracking runs outside lazy page content. `Seo` sets title in a later effect after content fetch. The initial/manual event can contain the previous or generic title. Move emission behind a deliberate route/content-ready boundary and deduplicate by the chosen navigation identity.
3. No explicit virtual page_referrer update is supplied. Verify preceding public virtual URL versus external entry referrer; do not leak private previous URLs.
4. Query strings are copied wholesale into page_location/page_path. Public routes can carry sensitive/arbitrary parameters; `analytics.search()` also sends free text. Use an allowlist/redaction policy, omit tokens/emails and sanitize search terms. The policy's assertion that no free text is transmitted is inconsistent with the search implementation.
5. Private-route suppression only guards this manual pageview helper; global GA initialization and auto events can still observe the document URL. Test direct token entry with network inspection, not just the stubbed manual event test.
6. Consent save reloads the app. Validate grant/revoke reload behavior to avoid duplicate initial views or silently missing the first consented view. Distinguish expected cookieless behavior if retained from cookie storage.

Acceptance sequence in a controlled test property: direct home load → movie → search query change → editorial article → back → forward → private auth token page → games → home; repeat with denied/granted/revoked consent and cold/warm caches. Assert exactly one intended public pageview per counted navigation, no private URL/token leakage, correct title/location/referrer and no second history-generated event. Define whether filter-only changes are pageviews or filter events. Use browser network payloads and [Google's SPA DebugView procedure](https://developers.google.com/analytics/devguides/collection/ga4/single-page-applications?hl=en); test counts alone cannot certify receipt. Keep staging/test-property traffic out of publisher eligibility data.

## 5. Editorial value and content opportunities

Metadata has strong utility, especially region-specific, timestamped OTT verification with uncertainty states and correction channels. Cast lists and supplied synopses remain factual/third-party material; they are not sufficient evidence of an original review. Home has explanatory editorial copy; reuse of the same copy across pages adds limited distinct value. The current quality gate is a site heuristic, not an official Journey decision.

The existing `EditorialArticle` model has body, summary, author, review/publication timestamps, content type, indexability and a separate default-false ads eligibility flag. Public handlers require PUBLISHED plus reviewed/published dates. `/updates` is feature-gated by `VITE_ENABLE_OTT_UPDATES`, default false in build templates. Actual deployed state and published inventory are unknown. `UpdateArticle` currently renders blank-line-separated paragraphs, limiting headings, lists and citations. Extend structured editorial rendering and author identity before scaling guides. Its schema labels every author Organization; distinguish named people when appropriate.

Proposed initial editorial program (planning suggestions, not Journey word-count or article-count requirements):

- **Original film reviews:** a named writer's viewing-based verdict, performance/craft analysis, strengths, limitations, audience fit, spoiler boundaries and verified viewing options. Keep external IMDb ratings distinct from the author's rating. Never generate a firsthand viewing claim from metadata.
- **Weekly streaming guide:** a human-selected set across Malayalam/Tamil/Telugu/Hindi/Kannada, explaining why each earned a place, runtime/mood, region/language/subtitle checks and availability verification date. Go beyond copied release roundups.
- **Decision guides:** legal rental versus subscription, dubbed versus original versions, how to verify streaming availability by country and how theatrical-to-OTT windows differ. Explain uncertain information explicitly.
- **Recommendations:** short films for a 90-minute evening, family choices with content caveats, performance-focused lists and underseen regional releases with meaningful comparison and a disclosed selection method.

Add bylines/author profiles, actual review dates, evidence citations, update notes, rights credits, spoiler/accessibility cues and links between articles and relevant movie records. Start with a manageable weekly review and guide cadence and audit actual usefulness before increasing volume. Avoid bulk AI rewrites, automatically publishing verification records as articles, or adding filler solely to create ad slots. Publish and collect real engagement before judging readiness.

## 6. Proposed ad placement design

Journey's custom-site documentation says its wrapper manages placements; **no custom ad code or units are required**. The reusable React design should expose semantic content containers and enforce page policy, not imitate AdSense `<ins>` units or invent a Journey refresh API. CSS selector settings should be confirmed with Journey; see [placement selectors](https://journeymv.zendesk.com/hc/en-us/articles/55300174276763-How-to-Use-Ad-Placement-Selectors-to-Retarget-Your-Ads). Full design and noninstalled React sketch: [journey-placement-design-20261020.md](journey-placement-design-20261020.md).

Recommended locations, subject to Journey's actual controls:

- **Homepage:** consider a break after the first substantial discovery/editorial section; no ad between header and first useful answer. Keep sparse or metadata-only sections excluded until content suitability is confirmed.
- **Movie details:** after original reviewed editorial/availability explanation, before a later related-content section. Never between title and watch information, inside cast grids, beside a trailer's controls, ratings form or Dream Cast interface. Require explicit safe/editorial/rights eligibility; missing API eligibility must deny.
- **Search:** at most a candidate break after a full result group, with enough nonempty results; keep initial viewport, query input, filters, pagination and deep-search mode clear. Search is a lower-priority surface; accept no ads there if Journey cannot support it safely.
- **Editorial:** normal paragraph flow after a useful introduction, with later breaks only where length and vendor density rules support them. Optional desktop sidebar only where the layout has genuine width. No mobile sidebar or manually built sticky overlay. Header/intro must retain editorial priority.
- **Never:** gameplay and game catalogue routes initially, interactive reader chapters, auth/admin/token routes, transactional forms, private pages, errors, unknown routes, empty results or unreviewed/unsafe content. Legal pages remain available for privacy disclosures/CMP but have no advertising placements.

The privacy page may need vendor disclosure functionality even while ad inventory is excluded; resolve this with Journey rather than indiscriminately preventing its privacy integration.

## 7. International privacy and consent checklist

This checklist is a release worklist, not a finding that every law applies. Determine territorial scope, business thresholds and actual data flows with the operator. Use [GDPR text](https://eur-lex.europa.eu/eli/reg/2016/679/oj), [ICO advertising-cookie guidance](https://cy.ico.org.uk/for-organisations/direct-marketing-and-privacy-and-electronic-communications/guidance-on-the-use-of-storage-and-access-technologies/how-do-the-rules-apply-to-online-advertising/), [CPPA applicability FAQ](https://www.cppa.ca.gov/faq.html) and [California GPC enforcement guidance](https://oag.ca.gov/privacy/ccpa).

- [ ] Identify the controller/operator, real contact and jurisdiction; document representative/DPO requirements if applicable. Add an effective date and version to disclosures.
- [ ] Inventory GA, AdSense/Journey, Cloudflare, API logs, accounts, comments, email, requests, donation/payment references, multiplayer/voice features, reader progress and embedded media; distinguish public data from identifiers and technical data.
- [ ] Disclose purposes, categories, recipients, legal bases, retention periods/criteria, transfers and safeguards, rights, complaint mechanism and contact. Current short policy is incomplete for the wider feature set and contradicts actual analytics behavior.
- [ ] Complete the current Journey dashboard privacy setup after approval, including correct privacy URL and notice location; verify injection after React renders/navigates. [Journey requires specific notice language](https://journeymv.zendesk.com/hc/en-us/articles/23333871934107-Privacy-Policy). Its notice does not replace the site's own disclosures.
- [ ] For applicable EEA/UK rules, implement prior valid consent for nonessential storage/access, granular purposes/vendors, equally usable rejection and easy withdrawal. Nonpersonalized advertising can still require storage consent; a boolean or NPA flag alone is insufficient.
- [ ] Integrate the account's approved CMP/TCF/GPP signals; resolve legitimate-interest objections and consent changes before loading/updating ad demand. Keep analytics consent independently correct. Confirm applicable Google CMP requirements with the approved setup.
- [ ] Record consent policy version/time and expiry/re-prompt rules; handle missing/corrupt/unavailable storage conservatively. Never treat historic consent to AdSense as automatic consent to new vendors/purposes.
- [ ] For applicable US state laws, assess sale/sharing and targeted advertising; provide the required opt-out/“Do Not Sell or Share” mechanism, honor recognized universal signals including GPC, and avoid undoing an opt-out with another site preference. Check relevant state thresholds and requirements individually; CCPA is not universal to every visitor/site.
- [ ] California's current FAQ lists revenue of $26.625m, buying/selling/sharing data of 100,000 California residents/households, or 50% revenue from selling/sharing as alternative applicability thresholds, with other scope conditions. Do not confuse Journey's traffic threshold with privacy-law applicability.
- [ ] Establish access, deletion, correction, portability and appeal processes where applicable; verify identity proportionately, honor response deadlines and propagate requests to vendors as required. Keep rights handling out of public analytics.
- [ ] Assess minors/child-directed content across games and stories, age/parental-consent duties and advertising restrictions; excluding game inventory alone does not settle sitewide obligations.
- [ ] Review international transfer/vendor agreements, retention/deletion and regional requirements beyond the EU/UK/US based on actual audiences, including the site's Indian audience. Do not claim global compliance from a banner alone.
- [ ] Test fresh EEA/UK, relevant US state, GPC and other-region scenarios, keyboard/mobile access, accept/reject/customize, withdrawal after prior grant, region changes and denied storage. Inspect actual cookies, local storage and network requests before/after choices.

## 8. Performance and mobile acceptance plan

Use measured field data when available; Google's [Core Web Vitals targets](https://web.dev/articles/vitals) are p75 LCP ≤2.5s, INP ≤200ms and CLS ≤0.1, separately assessed on mobile and desktop. These are performance goals, not a claim that Journey publishes these exact eligibility thresholds.

Run Lighthouse lab checks on home/movie/search/editorial before ads and again in approved staging after integration; use Search Console/CrUX field evidence where sufficient traffic exists. Do not substitute Lighthouse TBT for field INP. Record cold/warm cache, device/network settings, consent state and viewport. Test at 320, 360, 390, 768 and desktop widths, landscape, keyboard, zoom and long translated CMP copy. Check overflow, readable content, navigation, forms and anchor/consent safe areas.

Measure late API content, image/font loading, consent changes, lazy ad insertion, no-fill, navigation and back/forward. Confirm no creative overlaps or accidental-click zones. Avoid runtime inline slot styling that the CSP blocks. Final reserved sizes and placement density must follow supported formats and measured layout, not an assumed fixed creative height.

## 9. Implementation sequence and approval gates

1. **Evidence first:** publisher supplies GA4/rights/account material; compare current deployed source with a frozen candidate. Confirm Journey's current requirements again at application time.
2. **Local fixes:** analytics consent/payload/title/referrer, route allowlist, content-readiness boundaries, editorial authoring structure, image priorities and layout reservation. Keep ads disabled. Add meaningful tests for exclusions, consent transitions, navigation and sensitive-data protection.
3. **Content/privacy preparation:** review representative high-traffic movie and article samples, create original writing, complete privacy inventory and decide CMP coordination. No production article/database edits under this audit authorization.
4. **Journey review:** apply when evidence supports it; obtain approval and actual account-specific wrapper, ads.txt and CMP instructions. Confirm custom page-load listeners, selectors, exclusions and teardown with support. No guessed integrations.
5. **Isolated staging:** use a separate Compose project, ports, volumes, credentials and test fixtures; no production DB/Redis mounts, tunnel, workers, crawlers, email or social publishing. Use vendor-approved test mode only; otherwise keep mocks and wrapper absent. Qualify CSP and cache behavior there.
6. **Release review:** attach diff, immutable artifacts, test results, before/after performance, policy/CMP behavior, vendor instructions, exclusion proof and rollback evidence. Obtain explicit approval for production changes. This audit stops before that gate.

## 10. Deployment and rollback plan — proposal only

Before any future approved deployment, freeze a minimal release commit/artifact and inventory current image digests, Compose/build args, Nginx/edge configuration, assets, privacy text and ads.txt. Reconcile unrelated working-tree changes instead of building the entire dirty tree. Use a reproducible lockfile-based build; the current Dockerfile copies only package.json and uses npm install, while local package-lock.json exists. Qualify a future npm-ci Docker build separately.

Vite `VITE_*` values are **build-time and public**; adding a runtime container environment variable will not toggle an existing bundle. Any proposed feature flag must be threaded through Docker ARG/ENV and Compose build args, and a rebuilt artifact prepared. Never put secrets in these variables. Prepare an already-built disabled artifact as well as the approved enabled artifact, so rollback does not depend on a fresh build. A true runtime kill switch would require a separately designed, cache-controlled configuration mechanism.

After explicit release approval, use the existing controlled release process during an agreed window; don't recreate PostgreSQL/Redis or unrelated workers. Validate Nginx syntax and asset paths before switching. Make only reviewed Cloudflare changes and scoped cache invalidations. Verify public routes, ads.txt, privacy/CMP, GA, direct/private/game routes and eligible→excluded→eligible navigation immediately. Monitor console/CSP errors, frontend failures, server health, ad dashboard and performance. Stop on private/game ad leakage, consent violations, broken navigation or material performance regression.

Rollback: switch to the prebuilt prior/disabled frontend image, restore the exact previous Nginx/edge configuration and authorized ads.txt/notice state as coordinated with Journey, invalidate only affected cached HTML/assets/config and verify new clean sessions. Disabling a future-load flag cannot unload a vendor already executing in open tabs; exercise vendor teardown where supported and require a fresh document load across the boundary. Do not roll back the database or restore production data for a frontend advertising release. No schema changes are proposed for the initial integration; if later needed, qualify them separately with a compatible rollback. Keep audit evidence and vendor/account settings recorded for diagnosis.

## 11. Tests and build evidence

Artifacts: `reports/journey-readiness-20261020/`. Commands executed from `frontend`, using installed dependencies; no install, Docker command or backend test touched production services.

- Targeted analytics/consent: `npm test -- src/components/Tracking.test.jsx src/services/analytics.test.jsx src/components/Consent.test.jsx --pool=threads --maxWorkers=1 --reporter=verbose`: **3 files, 20 tests passed**. See `analytics-consent-tests.log`.
- Build: `npm run build -- --outDir ../reports/journey-readiness-20261020/build`: **passed**, 190 modules transformed. Output isolated from frontend/dist. Main JS 263.20kB / 83.80kB gzip; Public 89.98kB / 24.91kB gzip. These are bundle sizes, not measured load times. React Router “use client” directives were ignored with bundler warnings; output-directory warning notes it was not emptied.
- Full suite with compatible worker mode: `npm test -- --pool=threads --maxWorkers=1 --reporter=dot`: **89 files, 1,117 tests passed**, exit 0, 90.36 seconds. See `frontend-tests-threads.log`. One existing uncontrolled-to-controlled input warning appeared in DreamCastAdmin tests; it did not fail the suite.
- Default full suite initially reported **86 files failed, 3 passed; 37 tests passed**, largely temporary transformed-module ENOENT failures in this sandbox. Serial default-pool retry reported **88 files failed, 1 passed; 5 tests passed**, same temporary-path issue. The successful thread-pool run avoids that environment problem without changing application source or test configuration. All logs are preserved; the passing run does not resolve the audit findings or certify production behavior.
- No production GA receipt, live mobile layout, CWV measurement, real ad delivery, vendor exclusion lifecycle or CMP legal-compliance certification was performed. Those remain explicit acceptance gates.

**Next decision:** approve a scoped local preparation implementation after reviewing these blockers. Production changes and advertising installation require separate explicit approval and Journey account-specific instructions.
