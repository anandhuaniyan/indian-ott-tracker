# Journey by Mediavine advertising readiness — 23 October 2026

**Advertising preparation remains independent of authentication recovery. No authentication code or tests were changed/run. No production deployment, database write, migration, restart, configuration change, live ad activation or third-party installation occurred. All existing holds remain in force.**

## Decisions

- **A — GO: local advertising preparation only.** Existing infrastructure was reused, two scoped frontend improvements were tested, and a current-Chess-based candidate was isolated. This is not legal, publisher or deployment approval.
- **B — NO-GO: independent frontend readiness deployment.** Technical source isolation passed. Production crawler/React notices still diverge; actual GA4 account/receipt/settings and human privacy review remain open. A new immutable frontend artifact/journal-bound operation and production authorization are not prepared. The blocked authentication release was not bundled or used as a prerequisite for local work.
- **C — NO-GO: ready-to-submit Journey application.** Premium-session eligibility, correct GA4 connection, ownership/account standing, content originality/rights and approval status lack evidence. This means readiness is unverified, not that Journey has rejected the site. Dashboard preparation/owner-led evidence collection can proceed without scripts.
- **D — NO-GO: live advertising activation.** No publisher approval or account-issued integration has been verified; CMP, custom-framework lifecycle, exclusions/teardown, ads.txt, legal and CSP gates remain unresolved.

Machine-readable decisions: `ops/journey-advertising-20261023/decisions.json`.

## Existing implementation and production distinction

The 20 October reports, frozen 21-file Journey candidate and CSP plan were reviewed. The old package targets frontend image `919f…`, predating the successful Chess deployment. Do not reuse its paired API/frontend deployment commands or old rollback target.

Current read-only production verification found frontend `sha256:d53c9d513a20ae566611a2c8d1e73adab83536f2a3acdce3eb05ac9087bcde53` and API `sha256:168e63d6de2c9a927c5ce66610ed2202acc9f5e64fa64bf58c9615588d534562`. The deployed frontend is the qualified Chess image. Its qualified source was copied into a new local QA directory; a fresh baseline build reproduced **all 74 files byte-for-byte** against the deployed Chess image manifest. The Journey changes were three-way merged against their historical base, with no conflicts. All **175 protected Games/Auth/Instagram files** remain byte-identical to current Chess source. Other dirty checkout features were excluded.

Production still contains the **legacy tracking implementation**: Google tag initialization before analytics grant (with its consent-mode commands), and a conditional AdSense loader/slot path. Static bundle inspection found the expected GA identifier, no standalone GTM container marker, and no Journey/Grow loader marker. This is code/configuration evidence, not proof of live network collection or absence of edge-injected tags. No existing advertising preference was changed, and no ad script was executed by this task.

The isolated readiness candidate instead has:

- `ADVERTISING_AVAILABLE=false`, inert `AdSlot`/`AdPlacementBoundary`, historic advertising grants normalized to false and a disabled advertising control. Legacy AdSense environment values cannot activate its code. Built JavaScript contains no AdSense loader, Journey wrapper or Grow loader markers.
- Consent-gated GA initialization, one manual SPA pageview owner, readiness/title synchronization, StrictMode/same-URL/hash deduplication and sanitized manual location/referrer parameters. Before-grant events are discarded, not retrospectively replayed.
- Central ad route/content eligibility and reusable semantic wrappers. A layout-preparation flag can mark reviewed content; it cannot authorize vendor code. Actual public-page placement wiring, approved content decisions and vendor lifecycle remain incomplete. These components are preparation contracts, not Journey ad units.
- Frontend privacy/cookie copy and accessible preference controls. The matching historical crawler-copy fixture is used only in local tests; current production crawler text **does not match**.

## Current official eligibility requirements and site evidence

Journey's dedicated [minimum requirements](https://journeymv.zendesk.com/hc/en-us/articles/24633185741723-Journey-Minimum-Requirements) confirm: at least **1,000 premium sessions over 30 days**, connected GA4, original brand-safe content, engaged human readership and regular updates. Traffic quality and the overall site are reviewed; minimums do not guarantee acceptance. Image attribution/permissions matter, and excessive AI/brand-safety issues can disqualify a site. Ownership changes require reapplication.

- **Traffic/geography — UNVERIFIED.** No GA4 country/session export or dashboard access was available. No visitor, revenue or engagement figures are invented. Sessions are not pageviews/users. India-focused subject matter does not establish a premium-country threshold or disqualification; Journey determines the qualifying markets and sessions.
- **GA4 connection — UNVERIFIED.** A valid configured identifier is not evidence that Journey is connected to the owner's intended property.
- **Originality/rights — INCOMPLETE.** Source renders supplied movie overviews, cast/crew and availability data. Their existence is not proof of original editorial value or redistribution/advertising rights. An editorial article model and reviewed-author fields exist; production publication quantity, authenticity, rights and reader engagement were not established by the synthetic fixtures.
- **Platform — custom React is documented, acceptance unverified.** The custom-site integration exists, but grid/SPA lifecycle needs publisher support. No movie-information-specific exception or automatic approval was found in the reviewed official guidance.

Mediavine's [current program update](https://www.mediavine.com/blog/two-years-of-journey-by-mediavine/) explains premium markets with examples including US/UK/Canada/Australia and confirms **Grow is optional**. No 30-day Grow installation is required to apply. Older affiliate/help text may conflict; use current dedicated requirements and [What's New](https://journeymv.zendesk.com/hc/en-us/articles/54637967339163-Journey-by-Mediavine-What-s-New), not outdated mandatory-Grow/10,000-session advice. No Grow code was installed.

[Application/onboarding](https://journeymv.zendesk.com/hc/en-us/articles/23745987278363-Journey-From-Application-to-Launch) uses the unified publisher application, site details/privacy link, account-issued script and ads.txt, and identity verification before launch. No separate mandatory DNS TXT challenge was established from these documents; follow the actual dashboard instructions rather than inventing one. Domain/operator authority and the correct GA stream remain owner verification items. No application, account connection, identity submission or activation was performed.

## Content and original-value work

Journey [best practices](https://journeymv.zendesk.com/hc/en-us/articles/24632817602715-What-are-best-practices-for-a-website-monetized-by-Journey-by-Mediavine) favor original knowledge/perspective, useful structure and human engagement; an aggregation-only strategy is risky. The following are recommendations, not invented publisher word-count or article-count rules:

1. Publish authored movie reviews with a real viewing basis, named writer, review date, clear opinion/reasoning and spoiler policy. Do not label a provider synopsis or an unwatched-film AI summary a review.
2. Prepare evidence-backed streaming guides: regional availability, checked-at date, subscription/rental distinctions and links to primary platform evidence. Human analysis should explain uncertainty and practical viewing choices.
3. Create curated OTT recommendation articles with stated selection criteria and individual editorial explanations, rather than lists copied from provider rankings.
4. Add original release-calendar explainers and methodology: announced versus verified dates, regional differences and correction provenance. Existing factual correction work can inform original explanations without inventing verification.
5. Review poster/still/biography licensing and attribution, affiliate disclosures and rights to use material commercially. Keep author/reviewer/rights evidence. No new movie records, original-review claims, articles, Web Series or editorial backend feature were created in this task.

## GA4 verification

Production entrypoint contains the expected valid identifier masked **G-...2PP8**, SHA-256 `9f158feef73ad1e608549ad09e23831480b48f6af7634db35d0eb6b90cdc0b1e`. Candidate build inputs and compiled bundle match that identifier. Identifier values are public configuration, but full values were omitted. Account ownership, correct stream, consent-mode/property settings, referral exclusions and event receipt remain unverified. No connected GA4 tool/account evidence was available.

Local tests verify no GA loader before grant, correct ready-page titles/paths, SPA/back/forward navigation, duplicate pageview suppression, private/noindex behavior, filter/search/movie event guards and withdrawal. Manual search events omit free text; manual page location omits query strings/fragments. Movie-specific custom events are sent only when tracking is active; events blocked before consent are not replayed on grant. Navigation is measured by virtual pageviews, not a promise that every menu click has its own custom event.

**New correction:** cross-tab withdrawal or storage clearing now updates the current document's disable flag and sends denied consent. Two regression cases failed before the fix (**8 passed / 2 failed**) and pass after it. Listener cleanup is included. This does not delete vendor cookies, undo previously sent data or prove live third-party automatic-event behavior.

The browser transport is deliberately mocked. No real GA events were sent and no DebugView/Realtime receipt is claimed. [Google's SPA verification guidance](https://developers.google.com/analytics/devguides/collection/ga4/single-page-applications) calls for checking virtual pageviews and parameters in DebugView. Before deployment/GA sign-off, the owner must verify:

- Correct property/web stream and one pageview owner; disable competing Enhanced Measurement history pageviews for this manual strategy and inspect any independent GTM/edge injection.
- Automatic site-search/form/URL collection does not reintroduce free text, query tokens or private-route data. Review all automatic events, not only our manual payloads.
- Actual initial load, movie/search navigation, same URL/hash, back/forward, denied/granted/withdrawn consent and private entry produce expected network payloads and account events, with no duplicates.
- Export a complete latest 30-day session breakdown by country, source/medium, landing-page group and device, plus engagement/internal/bot context. Let Journey evaluate qualifying traffic. Store exports privately, not in the repo.

Basic consent blocking intentionally changes reporting coverage compared with the deployed tag-before-grant approach. Owner acceptance is required; do not weaken consent to inflate application traffic.

## Proposed placements and exclusions

All placements below are future proposals, subject to original-value review, Journey support and mobile/CLS tests. No slots, reserved gaps or requests were enabled.

- **Homepage:** between complete content sections after meaningful introductory/discovery content; preserve hero/navigation and poster rows.
- **Movie details:** after substantial authored review/guide text, then between complete editorial sections. Never overlay poster, trailer, streaming availability actions, ratings or facts. Metadata-only pages remain ineligible unless content review establishes value.
- **Search:** after a complete result group and only with enough results; no ad beside the search input, live suggestions, filters, empty/error states or deep-search flow.
- **Movie listings:** between complete card rows; never split poster cards or displace interactive controls. Current central policy does not yet allow general `/discover`, genre/language or platform listings; do not infer approval from a route's existence.
- **Release calendar:** after a complete date/week group, away from date filters and schedule controls. Calendar is currently denied by default; a reviewed content/layout profile is future work.
- **Editorial articles:** natural paragraph/section breaks under an authored article heading. Existing `/updates/:slug` is a candidate route, but publication flags/reviewed content and approved targeting must be verified.
- **Other information pages:** default deny; assess About/methodology separately without adding ads to legal pages or thin utility screens.

Games/Chess, multiplayer/room paths, authentication/account/admin, interactive readers, support/donation/payment/request flows, deep search, legal, malformed and unknown routes remain excluded. A route allowlist is not enough once a global vendor script has run: public→game/private transitions need vendor-supported exclusion/teardown or an approved document boundary. No custom refresh API, fictional ad-unit identifiers or global wrapper was invented.

Journey's [custom-framework instructions](https://journeymv.zendesk.com/hc/en-us/articles/55037817279771-Installing-the-Journey-Script-Wrapper-on-a-Custom-Built-Site) say its wrapper manages placements and requires rendered content plus custom page-load listeners enabled through support. These React containers are semantic preparation only and do not replace account-issued instructions.

## Privacy, consent and security findings

The new isolated consent button reads **Allow analytics**, matching the available category. Advertising remains disabled/unchecked; old advertising grants normalize to false. Reject/save, keyboard Escape, focus handling and storage-error notices remain. Other-tab withdrawal now synchronizes the tracking guard. The preference store uses `ott-consent` with a timestamp; it is not a complete vendor-purpose CMP or an enforced policy-version/expiry system.

**Deployment blocker:** current production `/privacy` and `/cookies` crawler objects differ from the candidate frontend. Nginx routes crawler public pages through the existing API renderer. A frontend-only static bundle does not update that renderer. The passing privacy-copy test uses the historical proposed matching JSON as a **test fixture**, not current production text. No backend overlay was prepared. Decide a separately authorized disclosure synchronization approach; do not slip in the old two-object API package, restart the API or bundle blocked authentication changes.

Human/legal review checklist:

- Identify controller/contact, purposes/legal bases, retention, processors, transfers, rights requests, complaint process and applicable age/children protections.
- Assess EEA/UK consent validity, necessary-storage classification, ease of withdrawal, existing analytics grants, renewed purpose/vendor/policy choices and retention of consent evidence. [EDPB consent guidance](https://www.edpb.europa.eu/documents/guideline/guidelines-052020-on-consent-under-regulation-2016679_en) and [ICO tracking guidance](https://ico.org.uk/for-organisations/uk-gdpr-guidance-and-resources/online-tracking/) are review inputs, not site certification.
- Determine applicable US-state law thresholds, sale/sharing/targeted-advertising obligations, opt-out links, recognized preference signals including GPC where applicable, and rights handling. Do not assert all visitors/laws use one rule. [California Attorney General guidance](https://oag.ca.gov/privacy/ccpa).
- Review consent expiry/re-prompt rules, historical grants, blocked storage, cross-tab behavior and withdrawal when an existing choice cannot be persisted. No vendor-cookie deletion or retroactive data removal is promised. The storage-failure UI reports inability to save; do not treat that as proven worldwide withdrawal compliance.
- Audit embedded video, outbound/affiliate links, logs/security data and other services separately; this GA guard does not gate every third party.
- After approval, reconcile Journey's vendor CMP with the existing analytics panel. Do not map a single local advertising boolean to TCF/GPP/vendor permissions. [Journey CMP guidance](https://journeymv.zendesk.com/hc/en-us/articles/38826992761115-Journey-Consent-Management-Platform-CMP) requires a privacy link and explicitly does not certify all site processing.

No legal compliance or publisher approval claim is made.

Current Nginx/Cloudflare/CSP settings were not changed. Journey [CSP guidance](https://journeymv.zendesk.com/hc/en-us/articles/55945386401947-Why-Your-Content-Security-Policy-Shouldn-t-Allowlist-Ad-Domains) describes changing demand domains and nonce-based trust. Do not replace current XSS protections with a permissive header, blanket sources or unknown domains. The prior restrictive CSP plan still needs publisher-supported script/non-script requirements, per-response nonce delivery and Cloudflare cache/transform testing. Existing font/inline-style console diagnostics are not fixed or declared clean by this task.

## Exact scope, tests and build

No root frontend/backend source changed. The deployable candidate is **frontend-only** under `ops/journey-advertising-20261023/source`; it differs from current qualified Chess source in exactly these 21 files (15 runtime/content/style files and 6 test files):

- `src/app/App.jsx`.
- `src/components/AdContainers.jsx`.
- `src/components/AdContainers.test.jsx`.
- `src/components/AdSlot.jsx`.
- `src/components/Consent.jsx`.
- `src/components/Consent.test.jsx`.
- `src/components/Seo.jsx`.
- `src/components/Tracking.jsx`.
- `src/components/Tracking.test.jsx`.
- `src/content/privacy.json`.
- `src/pages/Public.jsx`.
- `src/pages/Public.test.jsx`.
- `src/services/advertising.js`.
- `src/services/analytics.js`.
- `src/services/analytics.test.jsx`.
- `src/services/consent.js`.
- `src/services/pageReadiness.js`.
- `src/services/privacyCopy.js`.
- `src/services/privacyCopy.test.js`.
- `src/services/privateRoutes.js`.
- `src/styles.css`.

New semantic corrections to prior Journey work are the consent label and cross-tab consent listener/tests. All other scoped functionality was reused/rebased rather than rebuilt. Source locks/dependencies and protected games/auth/Instagram code match the current Chess baseline. `frontend-only.patch` is incremental against that baseline. The `app/seo/public_pages.json` beneath this operation is a **historical test-only fixture**, outside the frontend build context; it is not a backend release artifact or production parity proof.

- Current-Chess baseline reproduction: **74 files matched**, no mismatch.
- Relevant frontend tests: **121 passed, 0 failed**, across tracking, consent, ad boundaries, analytics, privacy copy, SEO, public/search pages and styles. No backend/authentication suite ran.
- Red/green cross-tab regression: **2 failed before**, both passed after.
- Production-mode Vite build: **PASS**, with prepared layout false and inherited public build inputs/GA configuration. Existing React Router module-directive and outDir notices remain nonfatal. No Docker frontend image was built/pushed.
- Responsive/browser checks: **6 viewports / 66 page checks**, 320×844, 375×812, 390×844, 768×1024, 844×390 and 1440×900. Passed no horizontal overflow, headings/labelled controls, initial focus, keyboard rejection and 44px consent buttons, privacy flows and zero ad elements/requests. GA loader was mocked after grant; external requests were blocked. Mobile cookie and desktop home screenshots were visually inspected.
- These are synthetic-data desktop-browser emulations, not physical-device, full accessibility, field CWV, real-GA receipt or Journey delivery qualification. No LCP/INP/CLS score is claimed. Poster lazy-loading exists; future ad reservations must be profile-specific and tested for no-fill/resize shifts.
- The first sandbox run failed eight suite imports due temporary-file ENOENT, with 44 tests completing and no failed assertions. It is retained in `vitest-sandbox-failure.json`; rerun with appropriate local test access passed. No application failure was hidden.

## Independent release and rollback assessment

**Technical frontend isolation PASS; release decision B remains NO-GO.** No API code/image, database migration, authentication integration, Nginx change, dependency update or protected-game implementation is in the candidate. The production authentication NO-GO is unchanged and was not re-investigated. The two unresolved privacy objects prevent calling this a complete policy-consistent frontend-only rollout.

Opening/closing read-only inventory found **52 containers with no drift, additions or removals**. Production still uses the expected Chess frontend, and all eight authentication source hashes remain unchanged. No release hold was removed or inferred expired.

Current Chess frontend `sha256:d53c9d513a20ae566611a2c8d1e73adab83536f2a3acdce3eb05ac9087bcde53` is locally available as the future frontend-only rollback reference, preserving Chess. Do not roll back to old `919f…` or the 20 October combined Journey/API package. Returning to the current production frontend would also restore its legacy analytics/conditional AdSense behavior, so fallback privacy/consent behavior needs review; image availability alone is not policy acceptance.

For a later independently approved release: resolve disclosures and live GA gates, review the exact 21-file diff, build/pin a new frontend-only image over the current Chess artifact, preserve prior hashed assets for open tabs, and bind the qualified durable deployment journal/preflight to the new forward/current-Chess rollback digests. Review current image/config/hold drift and test health/static caching, public routes and disabled advertising. Do not reuse the old authorization, runbook or pre-Chess rollback digest. No deployment command was executed or prepared as approved.

## Remaining-work checklist and next action

**Completed:** official requirements refreshed; existing implementation audited; current production base reproduced; candidate isolated/rebased; clearer consent action; cross-tab withdrawal fix; scoped tests/build/browser checks; disabled-ad and source-preservation proofs.

**Still needs implementation/design:** disclosure synchronization approach, approved editorial content/rights workflow, future listing/calendar profiles, account-issued vendor lifecycle and public→excluded-route handling, CMP integration, restrictive CSP/cache design, policy-version/expiry/storage-failure decisions and later field performance validation. Do not start a new CMS/Web Series feature or authentication work to achieve these.

**Requires your approval/owner input:** complete 30-day GA4 evidence and property confirmation; authorized DebugView/network verification; legal/controller/rights review; the narrow disclosure delivery/release scope; any external account connection/application, third-party integration or production execution. Existing production holds remain mandatory.

**Requires Journey approval/instructions:** acceptance, actual wrapper/site ID, custom listener/selector configuration, exclusion/teardown support, ads.txt seller records, CMP/identity onboarding and supported CSP architecture. No dummy script, account ID or seller entry should be installed.

**Can proceed independently now:** local frontend preparation, editorial briefs/rights inventory, GA evidence collection planning and privacy review. No blocked authentication changes or tests are needed for this work.

**Must wait:** production readiness rollout until B gates/holds are resolved; application-ready sign-off until C evidence exists; all live scripts/ads/CMP vendor activation until D and explicit approval. No advertising revenue/approval date is promised.

**Recommended next action:** have the publisher provide a private latest-complete-30-day GA4 country/session/engagement export and confirm the intended property, while reviewing controller/disclosure details and deciding how crawler and React notices can be synchronized in a separately authorized scope. This is the shortest evidence-led path forward without coupling the work to authentication remediation.

Browser/loopback QA processes were closed. No disposable Docker infrastructure was created. Source copies, test fixtures, builds and evidence remain local for review. Authentication, Chess/Games, OTT corrections, Journey and Instagram holds remain unchanged. Stop after preparation/reporting; no production authorization is implied.
