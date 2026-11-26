# Journey advertising — final activation preparation

23 October 2026, Asia/Singapore. **Isolated preparation: GO. Production release and live advertising: NO-GO.** This document grants no execution authority. All existing holds remain; Chess recovery has not been reopened.

## Preserved release and evidence

The existing OFF candidate remains exactly:

`sha256:33ae0e13424528323aa4c85fc20d0ddbd00bd5d50cd2b28c162a731277859cad`

Its local Docker image is available. This is the local image/content ID, not a claimed registry manifest digest. No rebuild, retag, source change or advertising activation occurred. Source/build manifests were rechecked against their frozen bytes. Evidence files were hashed, not rewritten. The previous 297 tests, 52 Chromium/WebKit responsive checks, clean production build and 361 packaged-file checks remain preserved; they were not repeated. The earlier GA4 10/10 pageview, 20/20 step and 41/41 payload results are unchanged, not new GA4 receipt evidence.

New evidence is in `ops/journey-advertising-activation-final-20261023/`. Read-only Docker inspection found the same nine project container identities, images, configuration hashes, mounts, starts, health and restart counts as the preceding integration snapshot. Production frontend remains `sha256:78b0b27e04e9da08c36f5cc3654a7f95e240d2ddaf9e744a42974c50372031f0`; API remains `sha256:168e63d6de2c9a927c5ce66610ed2202acc9f5e64fa64bf58c9615588d534562`. The origin Nginx configuration still matches the captured policy. This is container/configuration drift evidence, not a fresh audit of every public edge cache setting or external deployment owner.

## Official integration requirements reviewed

Official documentation was reviewed on 23 October 2026:

- Journey uses one asynchronous head wrapper, supplied in **Settings > Ad Setup**. Journey manages automatic placements; manual ad units are unnecessary. React content must be rendered before the wrapper runs, and the publisher must request custom pageload listeners through the Dashboard Error Form. The public example site identifier must not be used. [Custom-built integration](https://journeymv.zendesk.com/hc/en-us/articles/55037817279771-Installing-the-Journey-Script-Wrapper-on-a-Custom-Built-Site).
- Targeting needs unique, semantic content/sidebar selectors. Preferred names are `journey-content` and `journey-sidebar`; the content marker belongs on the immediate content parent. A sidebar requires 300px usable width and visibility through desktop widths of at least 1280px. Review actual existing selectors with Journey; do not add empty placements or promise a sidebar on unsuitable layouts. [SPA targeting guidance](https://journeymv.zendesk.com/hc/en-us/articles/54691462571419-Why-SPAs-flexbox-grid-layouts-and-utility-class-frameworks-can-cause-ad-targeting-issues).
- Homepage in-content and sidebar ads are intentionally omitted. Homepage eligibility in our router does not promise those placements. [Missing-ads guidance](https://journeymv.zendesk.com/hc/en-us/articles/24233852671643-If-you-re-not-seeing-ads-on-your-site).
- Approved-account onboarding includes terms, site/privacy details, the genuine script, supplied ads.txt and identity verification; launch is a separate dashboard action. Complete identity checks only within the official account flow, never in repository files or chat. [Application to launch](https://journeymv.zendesk.com/hc/en-us/articles/23745987278363-Journey-From-Application-to-Launch).
- Journey provides a ConsentManager-based CMP, requires the privacy-policy URL, and documents a footer Manage Preferences link. Reject All can still permit contextual ads under its documented policy; this differs from our stricter no-ad-request-on-denial contract. EU renewal is documented as up to six months, with earlier renewal after vendor changes or cookie clearing. This does not establish whole-site legal compliance. [Journey CMP](https://journeymv.zendesk.com/hc/en-us/articles/38826992761115-Journey-Consent-Management-Platform-CMP). Journey manages advertising consent settings; regional experiences can include Do Not Sell or Share. [CMP FAQ](https://journeymv.zendesk.com/hc/en-us/articles/38835119439899-FAQ-Journey-s-New-Consent-Management-Platform-CMP).

No genuine publisher configuration, account approval or support confirmation was available in the supplied artifacts. Public guidance alone does not establish an approved lifecycle API or a complete CSP resource inventory.

## Exact missing inputs

1. **Publisher approval evidence:** approved OTTTracker site/account, accepted terms, identity/onboarding status and permission to launch. Traffic/application eligibility and GA4 processed receipt remain separate owner/account gates; no additional traffic investigation was performed.
2. **Actual wrapper:** complete account-issued tag/HTTPS URL containing the genuine site identifier. No API key, password, signing secret or invented `ca-pub` value is needed by this frontend contract. If the genuine issued URL differs from the existing strict URL validator, review the discrepancy rather than weakening validation speculatively.
3. **Actual ads.txt:** complete seller records from Journey, their update mechanism and verification instructions. Current Nginx proxies `/ads.txt` to the API; repository `app/main.py` calls `ads_txt(settings.ADSENSE_PUBLISHER_ID)`, and `app/seo/__init__.py` generates only one Google seller line or empty output. This is not verified Journey ads.txt support. Obtain the real file, then separately review an exact frontend static Nginx route or other supported serving change. No API/database modification was made or implicitly approved here; verify live response after later authorization.
4. **Journey-enabled SPA listeners and selectors:** support confirmation for this site, exact readiness signal/event contract, permitted automatic formats/page types and content selectors. The app's `ott-page-ready` event is not automatically a Journey-recognized event.
5. **Supported CMP/SPA operations:** consent acquisition, subscription/unsubscription, policy/version mapping, bootstrapping, active-route exclusion, withdrawal, navigation and emergency shutdown. No genuine bridge is currently supplied.
6. **Approved resource/security inventory:** exact script, connection, frame, image, style and other dependencies, required attributes/headers and Cloudflare optimization exclusions. No unknown domains or wildcard CSP entries are approved.

Existing release inputs remain `publisherApproved=false`, `consentReviewed=false`, `spaLifecycleReviewed=false`, empty URL/version/page types and `journeyBridge=null`. Both environment switches remain false. An environment flip alone cannot activate this immutable Vite build. A separately reviewed enabled build is required after the real integration exists.

## CMP and SPA integration acceptance contract

The existing `getConsent`, `subscribeConsent`, `onContentReady`, `stop` and `emergencyStop` names are application interfaces, **not Journey APIs**. Implement them only using documented/account-confirmed operations.

Resolve CMP bootstrapping first: the current loader waits for verified consent. If the only CMP arrives inside the blocked wrapper, a user cannot grant that consent. Journey must confirm a supported consent-only/bootstrap sequence and what it requests before a decision. Do not silently load the advertising wrapper to break this dependency, treat a historical checkbox as fresh consent, or equate contextual requests with no collection. If supported behavior cannot meet the approved no-ad-requests-on-denial/withdrawal policy, keep activation blocked; any proposed policy change requires explicit privacy/owner review and new tests.

The actual bridge must qualify unknown/missing/stale consent as denied, version renewal, storage failures, cross-tab withdrawal, GPC/regional opt-outs, restored tabs and an accessible persistent preferences control. Keep analytics decisions separate unless an expressly reviewed unified CMP mapping replaces them. Confirm processors, transfers, controller/contact identity, rights requests and poster/metadata commercial permissions with the owner/legal reviewer; no license or compliance approval is inferred.

Run the real wrapper only after current connected content settles. Confirm automatic targeting after route changes without duplicates, stale callbacks or query/token exposure. Deny Games/Chess, rooms/multiplayer, login/admin/account, sensitive/private, search and unknown routes. The broad eligible movie/discovery/OTT/editorial types still require approved content/rights and Journey targeting; route eligibility alone is insufficient editorial approval.

Withdrawal/private navigation must stop pending and active vendor activity, including refresh timers, workers and frames where present. Removing a script node is insufficient. Bounded stop failure must enter a verified emergency containment path. If Journey cannot support these guarantees, document a separately approved architecture (for example, document-bound transitions after supported shutdown); do not improvise globals, reload active games or claim SPA safety.

## New targeted qualification

**PASS — five adapter listener tests.** Actual React listener component exercised with a mocked runtime: OFF installs no advertising listeners; consent/storage/focus/pageshow/visibility recheck current context; custom readiness bursts coalesce to one animation frame; router/restored-page events use latest private context; unmount cancels queued work, removes listeners and unsubscribes. No URL, publisher identifier or vendor code is involved. This proves adapter wiring only, not Journey's support-side listeners, genuine CMP or browser BFCache behavior end to end. Evidence: `listeners.test.jsx`, `listener-results.json`.

**PASS — 16 inert CSP checks**, eight each in installed Edge/Chromium and WebKit, using loopback infrastructure and the candidate's unchanged policy: exact header applied; self script executed; inline, cross-origin and Journey-origin scripts blocked; Journey-origin fetch/frame blocked; no cross-origin request reached the route fallback or was forwarded. The Journey probe uses only the origin root, never an invented tag or site ID. Evidence: `csp.cjs`, `csp-results.json`.

The first CSP harness attempt found no bundled Chromium executable; `csp-failure.json` preserves that infrastructure failure. Using the existing installed Edge channel fixed the harness without changing source, policy or expectations. An initial local dependency-link command also failed before testing; the corrected QA-only junction and test run succeeded. Both browser engines and the loopback server were closed in `finally`; no QA container was created. The dependency junction is intentionally retained as a local test artifact, not a running resource.

**UNQUALIFIED — real provider/CMP/CSP compatibility.** Negative enforcement tests are not a passing ad integration. Current CSP blocks the wrapper; adding that host alone would not authorize downstream resources. Obtain the genuine inventory, create a separately reviewed minimal candidate policy, run authorized isolated report-only observation alongside existing enforcement, then qualify exact enforced directives. Report-only never relaxes an enforced policy. Test no pre-consent/denied/withdrawn/private-route requests, duplicate prevention, timeout/error/stop behavior, mobile accessibility, actual layouts/CLS and performance with the real account-approved provider. Keep frame-ancestor/other unrelated protections and do not add `*`, `unsafe-inline` or `unsafe-eval` merely to pass.

## Immutable release and rollback preparation

The existing OFF image, manifests and review override are preserved. The new `release-binding.review.json` records exact observed production and candidate identities/hashes. It deliberately records **no enabled image** and **execution prohibited**. Current source contains the inherited qualified feature baseline plus Journey changes; it is not an exact-source delta over the older production frontend. Owner review must approve that consolidated scope; this task does not reopen Chess recovery.

No API, auth, database, Redis or media operation is required by the existing OFF frontend. Future supplied ads.txt/CSP work must be explicitly scoped and requalified; it cannot be assumed already contained in this image.

Before any release: approve exact desired feature/privacy baseline, forward image and configuration, source/static manifests, old/new client assets, freshness of production fingerprints, operator/rollback owner, workstream acknowledgements and a bounded maintenance window. Use a **fresh operation** in the existing durable journal, with deployment intent/recovery metadata committed before Compose; requalify the actual bound entrypoint, interruptions, unknown outcomes, rollback and safety gate. Historical completed operations/approvals must not be reused. Execution scope must be frontend-only, no build/pull/dependency replacement or manual bypass.

**Initial rollback to raw current78 is UNQUALIFIED:** it restores legacy privacy/tracking behavior and lacks newer assets needed by cached documents. Forward asset retention does not solve reverse rollback. Qualify a privacy-safe retained-asset fallback or an expressly reviewed noninterrupting existing-client containment plan before initial deployment. No such fallback is fabricated here.

For a later activated release on the approved baseline, exact OFF image33 is a potential rollback image, subject to qualification against that future forward asset graph, notices and configuration. It is not automatically safe for unknown future features. An OFF image/header cannot retract running vendor code from old tabs; require tested vendor shutdown/containment and clear operator triggers. Never force-reload active games. Freeze only the relevant frontend scope, preserve all other holds, and leave backend/media identities unchanged.

Later health checks must confirm exact forward image/index/static graph and CSP at origin/apex/www, legal/preferences consistency, consent/excluded-route network behavior, frontend health and no protected-container changes. Monitor at least the existing proposal's 180-second observation period, plus a reviewed longer vendor/performance period, for 5xx, restart, collection, layout or functionality regressions. Any unauthorized collection, excluded-route ad activity, failed stop, wrong image/config or protected-service drift triggers containment and the approved rollback. Unknown outcome requires journal reconciliation, never blind retry or false success.

## Activation checklist and minimum approvals

**Completed — preserve, do not repeat without changed assumptions**

- [x] Reusable default-OFF integration, centralized route exclusions, no manual units or default layout changes.
- [x] Frozen candidate and previous tests/build/image evidence preserved.
- [x] New listener wiring and restrictive CSP behavior qualified as described above.
- [x] Read-only container/Nginx drift inspection; no production changes.

**Requires Journey approval/support**

- [ ] Confirm approved site/account and onboarding readiness.
- [ ] Enable and document custom pageload listeners; approve selectors, page types and formats.
- [ ] Resolve CMP bootstrapping, denial/contextual behavior, active shutdown and emergency containment in writing.
- [ ] Obtain exact resource/CSP and optimization requirements; confirm root ads.txt handling.

**Requires genuine publisher configuration**

- [ ] Supply the site wrapper from the dashboard and complete seller records through normal reviewed configuration, not secrets in chat.
- [ ] Supply supported CMP subscription/state/lifecycle contracts and account settings evidence.
- [ ] Complete terms/identity verification inside the publisher account; do not launch yet.

**Requires owner/privacy approval**

- [ ] Approve controller/business details, privacy/cookie/ad disclosures, processors, renewal, regional choices/GPC, withdrawal and storage-failure behavior.
- [ ] Confirm poster/backdrop and TMDB/IMDb data/attribution/commercial permissions and editorial suitability.
- [ ] Approve actual denial behavior and resolve it against the current stricter no-request policy; no silent relaxation.
- [ ] Keep GA4 processed receipt, traffic evidence and publisher acceptance separate; preserve completed navigation evidence.

**Requires further local qualification, then explicit production authorization**

- [ ] Implement only the genuine supported bridge/selector/CSP/ads.txt delta; qualify real provider behavior and new enabled immutable image.
- [ ] Qualify privacy-safe initial rollback, retained assets/existing tabs and a fresh durable journal operation.
- [ ] Approve consolidated frontend scope, exact forward/fallback/configuration, accountable operator, rollback owner, window and hold acknowledgements.
- [ ] Obtain separate explicit production deployment/configuration authorization and advertising activation/dashboard-launch authorization. Neither exists here.

One accountable owner may provide the business/privacy/release decisions if authorized, with appropriate legal review; no invented approvals or extra credential-sharing process is required. Journey must supply its own publisher/support decisions.

## Decision and shortest path

**GO for isolated review of the preserved OFF candidate. NO-GO for production deployment and live ads.** The immediate external action is one publisher-dashboard/support bundle: approval/onboarding status, genuine wrapper and ads.txt, plus a React/CMP support request covering bootstrapping, listeners, denied/contextual requests, excluded-route shutdown and exact CSP resources. In parallel the owner can approve privacy/rights and the desired frontend baseline. Once those inputs exist, implement and qualify only the missing bridge/configuration and safe rollback, then request separate production authorization. More synthetic testing cannot replace these missing inputs.

Changed files in this task: this report and the QA/inspection/binding artifacts listed in `ops/journey-advertising-activation-final-20261023/inventory.json`. No original candidate, application source, production configuration, database, authentication, media, Games, Journey activation state or release hold was modified.
