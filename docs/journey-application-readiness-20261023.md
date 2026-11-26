# Journey application readiness — 23 October 2026 (SGT)

**The frozen candidate's isolated GA4 technical tests remain PASS. Actual GA4 receipt and saved-account settings are UNQUALIFIED; traffic/rights/publisher approval and production Chess-baseline reconciliation are unresolved. All four complete-readiness decisions remain NO-GO.**

No completed Google-tag, navigation, consent, payload, responsive, Chess or build test was repeated. No synthetic production analytics was generated. No production deployment, database write, authentication change, container restart, media modification, live-ad activation, release-hold removal or Web Series development occurred. Changes are this report and new release-evidence files only.

## 1. GA4 receipt and account evidence

**Actual receipt — UNQUALIFIED.** Current available-tool inventory contains no GA4 connector. Available browser surfaces have no open tabs/authenticated GA4 session. No new account screenshots, export or authorized inspection evidence was supplied. Realtime/DebugView were therefore not inspected; no processing or traffic receipt is claimed.

**Saved settings — UNQUALIFIED; owner attestation/runtime corroboration recorded.** On 23 October the owner reported https://otttracker.in, stream **15729389524**, Measurement ID **G-...2PP8** (matching `G-P5PVB32PP8`), page loads enabled, browser-history pageviews disabled and automatic Site search disabled. The existing configured tag's delivered behavior corroborated the change, but no saved settings screenshot/authenticated account review was provided. Stream ID is not necessarily the GA4 property ID; the intended property must be confirmed separately.

**Technical browser generation — PASS, carried forward:** 10 intended/10 observed pageviews, 20/20 steps and 41/41 payload/context/privacy checks passed in `ops/journey-ga4-owner-correction-20261023`. Its 11 intercepted requests contained 10 page_view, 2 legitimate movie_view and 1 scroll event. Collector requests forwarded: **zero**. No duplicate history pageviews, sensitive query exposure or unauthorized collection was observed in that tested sequence. This is not evidence Google processed the events.

The same Measurement ID remains in the frozen build and the currently inspected public entry bundle. Existing candidate code has one reviewed manual-pageview owner; absence of a standalone GTM marker in the inspected entry is useful static evidence, not proof about all lazy chunks, account destinations or Cloudflare injection. Complete competing-tag/account/edge review remains open.

### Exact owner account/receipt checklist

1. **Saved settings:** sign in through normal Google access; select the intended property, Admin → Data streams → OTTTracker web stream. Save dated/redacted evidence of stream 15729389524, the matching Measurement ID, page loads on, browser-history pageviews off and Site search off. Include reviewer, time/timezone and competing-tag/additional-destination review. No passwords, tokens or cookies should be shared.
2. **Existing receipts first:** open Reports → Realtime in the same property. Inspect available ordinary traffic; do not create synthetic visits merely to populate a report. Capture event names, page titles/locations and timestamps, distinguishing page_view from movie_view and other feature events. A Realtime total alone does not prove the frozen candidate's implementation or consent restrictions.
3. **Candidate-specific receipt, only with explicit small-session authorization:** use the exact frozen candidate or a separately qualified endpoint. Do not substitute the current production frontend, which has a different Chess baseline, and do not disable collector interception in the existing regression harness. No forwarding harness or synthetic session was prepared/executed by this task.
4. For an authorized diagnostic session, enable device-specific debug mode using Google Tag Assistant/approved preview; do not enable debug for everyone or change release source. Open Admin → Data display → DebugView, select the test device and click received events to inspect page_location/page_title/page_referrer and movie navigation fields. Record time/timezone, endpoint/build identity and relevant internal/developer filters. Confirm initial grant and eligible movie/search/reload/deep-link context and distinguish feature events.
5. Correlate consent state and the prior browser evidence with receipt: denied/private/withdrawn and cross-tab-withdrawn actions must not send events. Missing DebugView events alone can also result from filters/privacy controls; absence in a report by itself is not proof of no collection. Capture a bounded sequence and explain delays/filtering rather than generating repeated traffic.
6. Store redacted settings, session/event details and receipt screenshots privately. Keep **saved configuration**, **generated/intercepted requests** and **GA4 processing receipt** as distinct sign-offs. Remove diagnostic mode after the authorized session.

Google's [DebugView instructions](https://support.google.com/analytics/answer/7201382?hl=en) describe device-specific debugging and parameter inspection; its [GA4 Realtime report](https://support.google.com/analytics/answer/9271392?hl=en) documents page-title and event-name reporting. No Universal Analytics legacy workflow is used here.

## 2. Current official Journey requirements and site assessment

Official documentation was refreshed in this task; earlier mandatory-Grow/10,000-session assumptions must not be used.

The dedicated [minimum requirements](https://journeymv.zendesk.com/hc/en-us/articles/24633185741723-Journey-Minimum-Requirements) specify at least **1,000 premium sessions over 30 days**, connected GA4, original brand-safe content, engaged readership and frequent updates. Site/traffic/content are reviewed together; meeting a threshold does not guarantee acceptance. Image permissions and human traffic matter, and ownership changes require reapplication.

- **Qualifying traffic — UNQUALIFIED:** no authenticated session/engagement export was available. No visitor, session, revenue or eligibility figure is invented. Pageviews/users are not sessions.
- **Geography — UNQUALIFIED:** [Mediavine's current program update](https://www.mediavine.com/blog/two-years-of-journey-by-mediavine/) identifies premium-market examples such as US/UK/Canada/Australia and says other-country traffic is not penalized. These examples are not a complete list or a basis for inventing an India exclusion. The same update makes Grow optional and removes the prior 30-day Grow installation requirement. No Grow code is needed merely to collect application evidence.
- **GA4 integration — partly technically evidenced:** the isolated manual tracking/consent behavior passes, but saved stream ownership/connection and actual receipts remain unverified. A configured tag does not prove the publisher dashboard is linked to the correct account.
- **Content quality/originality — not certified:** movie descriptions, cast/crew, ratings, artwork and availability are useful supplied information, but rendering them does not establish original editorial analysis, rights or engagement. Owner must identify real authored reviews/guides/recommendations with provenance, dates and editorial judgement. No unwatched-film review or fabricated original-content claim is acceptable.
- **Navigation — local technical evidence carried forward:** public legal/contact links and responsive layouts passed targeted checks; this is not a whole-site live quality or accessibility certification. The public homepage currently returns 200. Verify publisher-facing live content and navigation against the eventual approved release, not synthetic QA article fixtures.
- **Privacy/consent — local preparation passes within tested scope, legal decisions open:** readable shared notices, consent gating and withdrawal were qualified locally. Controller/retention/processor/renewal/rights questions below remain unresolved.

Journey [best practices](https://journeymv.zendesk.com/hc/en-us/articles/24632817602715-What-are-best-practices-for-a-website-monetized-by-Journey-by-Mediavine) favor distinctive expertise, original additions and useful navigable structure rather than aggregation alone. Treat engagement/geography/content guidance as evaluation factors, not invented word-count/article-count guarantees. Where the general best-practices wording says sessions/month, use the more specific current premium-session/30-day minimum above.

**Traffic evidence needed:** a complete latest 30-day GA4 export, with date range/timezone, sessions by country, source/medium, landing-page group and device, plus engagement and internal/developer/bot filtering context. Reconcile totals and retain exports privately. Journey determines qualifying premium traffic; no inferred minimum from search visibility or a successful pageview test is valid.

**Publisher approval — UNQUALIFIED:** no approved dashboard/account evidence was available. Official [application-to-launch instructions](https://journeymv.zendesk.com/hc/en-us/articles/23745987278363-Journey-From-Application-to-Launch) use the unified application, publisher review, terms/site/privacy details, account-issued script/ads.txt and identity verification before launch. No application, terms acceptance, ID submission or script installation was performed. Do not send identity documents into this repo/chat; any required verification belongs in the official owner-led flow.

## 3. Privacy and commercial-rights owner review

Each item needs an accountable reviewer, dated decision and supporting evidence. **OPEN** is not legal clearance; no commercial license or publisher acceptance is inferred.

- [ ] **Privacy policy:** approve accurate purposes/data categories, retention/deletion, rights requests, jurisdictions, children and transfers. The candidate limits query minimization claims to manual events and explains identifiers/cookie limits; final operator details remain to be finalized.
- [ ] **Controller/business identity:** document the actual operator and appropriate contact/address. The published contact email is a channel, not proof of legal identity or a compliance assessment.
- [ ] **Consent renewal:** define policy version, expiry/renewal trigger and evidence retention. Current implementation has no enforced policy-version renewal; requirements must be decided before calling that final.
- [ ] **Cookie/storage failure:** acknowledge that normal persisted withdrawal/cross-tab handling passes. The local failure safeguard stops analytics in the current document and attempts stale-grant removal; if writes/removal both fail, it cannot persist through reload or guarantee every other tab. Approve the disclosed limitation or require further scoped work. No claim of durable denial under blocked storage is made.
- [ ] **Third-party processors:** inventory GA, existing fonts/preconnects, media/embeds, links and other processors, with applicable agreements/transfers/cookies. GA-before-consent blocking is not a whole-site no-third-party-network guarantee.
- [ ] **Commercial posters/backdrops/stills/trailers:** retain source and permission/license covering the actual advertising/commercial use, caching and redistribution. URL accessibility, metadata APIs and attribution do not independently confer image rights. No media was modified.
- [ ] **TMDB data/images and attribution:** establish applicable commercial permission and required approved-logo/non-endorsement presentation. [TMDB's FAQ](https://developer.themoviedb.org/docs/faq) distinguishes non-commercial developer use from commercial licensing and gives attribution requirements. Prior source review did not establish that the required approved-logo presentation/commercial agreement exists; generic Sources assertions do not close this gate.
- [ ] **IMDb metadata/ratings:** retain the actual permitted source/license and required attribution. [IMDb's official guidance](https://help.imdb.com/article/imdb/general-information/can-i-use-imdb-data-in-my-software/G5JTRESSHJBBHTGX) describes limited non-commercial dataset terms and directs commercial licensing separately. No scraped-data permission or right to republish a commercial movie database is presumed.
- [ ] **Original editorial material:** approve authorship, viewing/research basis, quotations/licensed media, sourcing, review/update dates and corrections. Publish genuine analysis; provider synopses/cast/availability alone are not original reviews. No editorial publication or Web Series development occurred here.
- [ ] **Advertising disclosures:** approve future vendor/purpose/CMP choices and sponsorship/affiliate disclosures before activation. The candidate says advertising is disabled and has inert components; those statements must be considered separately from the existing production/rollback bundle's conditional legacy AdSense path.

Technical readiness, human legal/rights approval and Journey approval are separate gates. A future CMP does not retroactively certify the whole site's compliance.

## 4. Frontend scope, Chess compatibility and rollback evidence

### Existing isolated release scope — PASS relative to its recorded baseline

`ops/journey-ga4-final-20261023/scope.json` records **24 frontend files** changed against the **d53 Chess Ultimate baseline**, including the earlier 21-file Journey preparation and scoped build-time legal renderer/Nginx additions. Its six latest overlays correct stream page context and consent/storage handling with tests/shared copy. No backend API implementation, authentication implementation or migration is included. Historical test-only API notice fixtures are not backend deployment payloads.

All earlier inventories remain intact (769 original, 394 privacy, 796 final candidate and 16 owner-correction files); the frozen **76 build files** have zero hash mismatches. Eight authentication backend source hashes are unchanged. All 174 explicitly protected Games/Auth/Instagram files previously matched the d53 source baseline. These are preservation/source-scope facts, not evidence of compatibility with a different running frontend image.

No code, dependency, image, source reconstruction or test condition was changed. Carried-forward results remain 127 targeted frontend tests, 103 Chess presentation tests, 66 responsive checks, build/Nginx checks and the successful 10/10 real-tag qualification. They were **not rerun** and must not be represented as fresh tests of the current public frontend.

### Public production binding — fresh read-only evidence

- Frontend container: **`sha256:78b0b27e04e9da08c36f5cc3654a7f95e240d2ddaf9e744a42974c50372031f0`**, running/healthy.
- API: **`sha256:168e63d6de2c9a927c5ce66610ed2202acc9f5e64fa64bf58c9615588d534562`**, running/healthy. A healthy unchanged image is not proof of all backend workflows.
- Public https://otttracker.in/ returns 200 and references `/assets/index-aC5Pnc_0.js`. That bundle matches the inspected container's entry bundle **byte-for-byte**. The mismatch is therefore tied to the public entry in this observation, not just an assumed Docker target.
- Nginx configuration SHA-256 **`2b0f3c484c1cf14acd249962c5f7901c9cfc3a83f4933886892da40e86a7b8c4`** and CSP match the frozen preparation baseline exactly. This narrows the configuration concern; no CSP relaxation was introduced or proposed. The candidate's qualified exact legal-route additions are still a future frontend configuration change, not currently deployed.
- Current entry contains the configured GA ID and legacy AdSense loader code; no standalone GTM/Journey/Grow marker was found there. Static marker presence is not proof of live activation, and absence does not cover every chunk/edge/account path. No browser ad grant or production analytics session was generated.

### Provenance correction and unresolved compatibility — NO-GO

Earlier follow-up reports called the different 78b0 image a **newer** frontend. The evidence does not support that chronology. `ops/chess-selection-release-20261018/FINAL-REPORT.md` identifies **78b0 as the original/pre-selection baseline**, with 4d0f deployed afterward. `docs/frontend-release-reconciliation-20261018.md` confirms that relationship. The **22 October** Chess Ultimate report records **d53** as the successful later release. These are immutable image identities; timestamps on current containers do not turn an older image into a newer feature release.

Why the public site currently serves 78b0 instead of the later d53 image is **not established**. It may reflect a restore/replacement/other operation, but no cause or operator is inferred. No rollback, repair, rebase or production change was performed to resolve it. Current-78b0-to-candidate scope is **not** the same 24-file diff; automatically deploying the d53-based candidate could also change intervening Chess/other release behavior.

**Deployed Chess Ultimate preservation/compatibility — UNQUALIFIED.** Obtain accountable runtime/release provenance and an approved desired Chess baseline. Then prove the exact release diff against that baseline and run only newly affected compatibility checks if source or target conditions change. The successful local d53-based Chess tests do not prove the older current bundle has Ultimate behavior.

### Conditional independent release/rollback plan — evidence only

The candidate is independent of authentication **at its recorded source baseline**: no auth release, API replacement, database migration or media payload is required. That does not waive the current frontend mismatch or owner/privacy gates.

Both immutable 78b0 (current public image) and d53 (historically qualified Ultimate image) are locally available. Neither is automatically an approved new-release rollback target merely because it exists. The phrase “current pinned Chess frontend” must be resolved explicitly:

1. Confirm desired production/Chess baseline and owner-approved rollback image, preserving current approved features; resolve why an older image is active.
2. Bind the exact reconciled source/build/image manifests and reviewed frontend-only scope. Do not use the dirty root checkout, overwrite prior candidates, include backend fixtures or reuse obsolete paired Journey API/frontend commands.
3. Review rollback's privacy/consent/analytics behavior and legacy AdSense activation path. Define an approved ad/consent containment policy; an image pin alone does not ensure advertising remains disabled or notices remain accurate.
4. Only after mandatory gates pass, qualify an immutable frontend-only image and the existing durable recovery journal, frontend-only no-dependency scope, health checks and rollback triggers. Preserve API/authentication, database, media, Games/Instagram/OTT-data holds. Request fresh explicit production authorization separately.

No deployment or rollback mutation commands were issued/prepared as an executable approved operation. No new image was built. Existing release holds were neither removed nor treated as authorization; maintenance ownership/window are not inferred from this read-only audit.

## 5. Decisions and exact next steps

- **A — Complete local candidate readiness: NO-GO pending saved account/receipt sign-off.** The frozen isolated technical qualification is **PASS** and remains valid within its tested context. Its success is preserved without repeating tests or pretending to have account access.
- **B — Independent frontend deployment: NO-GO.** Current public Chess-baseline reconciliation, approved rollback/containment, account/receipt, privacy/rights and journal-bound image gates remain unresolved.
- **C — Journey application readiness: NO-GO.** Need connected GA4/qualifying 30-day traffic, ownership/content rights/originality and publisher review. This is not rejection; owner evidence preparation can proceed without scripts.
- **D — Live advertising: NO-GO.** Publisher acceptance, account-issued integration/onboarding, appropriate notices/CMP/CSP/custom-SPA exclusions/teardown and separate activation authorization remain open. No live-ad code was installed or enabled by this task.

**First owner action:** supply dated/redacted saved stream settings and authorized actual GA4 receipt evidence using Section 1; if a controlled candidate-specific traffic session is needed, explicitly authorize its bounded endpoint/browser/session before generation. Do not paste credentials/tokens. Supply the private 30-day traffic evidence and the Section 3 privacy/rights decisions in parallel.

**First release-owner action:** reconcile the public 78b0 pre-selection image with the recorded d53 Ultimate release and designate the approved target/rollback baseline. Until that is explained, do not build/deploy an old-baseline Journey payload to “fix” production. No test repetition is needed unless this reconciliation changes source, account settings or test conditions.

New files only: this report and `ops/journey-application-readiness-20261023/` with `ga4-status.json`, `preservation-and-scope.json`, `release-readonly.json`, `nginx-comparison.json`, `decisions.json`, read-only inspection helpers and a changed-file inventory. No QA services were started, so none needed removal. All production holds remain in force. Stop here; production execution is prohibited.
