# Journey GA4 account requalification — 23 October 2026 (SGT)

**Requalification is blocked by missing account evidence and newly observed production drift. All four readiness decisions remain NO-GO.** No production action, account setting change, implementation rebuild, database write, authentication change, restart, live-ad activation or release-hold removal occurred in this task.

## Decisions

- **A — Local candidate: NO-GO for complete qualification.** The existing frozen candidate is intact. Account correction and post-correction real-tag verification are UNQUALIFIED; its last completed real-tag run failed. This does not revoke the previous passing local code/regression checks.
- **B — Frontend deployment: NO-GO.** GA4 settings/receipt, privacy/rights decisions and reconciliation with a newer production frontend are unresolved. No new immutable deployment image/journal operation was prepared.
- **C — Journey application readiness: NO-GO.** Correct GA4 connection, qualifying traffic, commercial content/image rights and publisher review lack evidence. No publisher rejection or approval is claimed.
- **D — Live advertising: NO-GO.** Publisher acceptance, account-issued instructions, appropriate CMP/disclosures, ads.txt/onboarding, route lifecycle and CSP qualification are not established. The isolated candidate's advertising remains hard-disabled. The newer production image's advertising behavior was not inspected or certified by this task.

## 1. Account settings evidence — UNQUALIFIED

The user requested requalification after an owner correction, but supplied no dated settings evidence or affirmative owner record establishing that correction. Instructions to change a setting are not evidence that it changed.

Current checks found:

- No connected GA4/Google Analytics tool among available tools.
- Browser inventory exposed in-app and MCP Apps browsers with **no open tabs**; no authenticated GA4 session was available. No login, new access grant or account setting modification was attempted.
- No dated owner evidence was supplied in this request or found in the reviewed Journey evidence directories. A request for that evidence was issued; none was received before reporting.
- Frozen candidate ID remains **G-...2PP8**, SHA-256 `9f158feef73ad1e608549ad09e23831480b48f6af7634db35d0eb6b90cdc0b1e`. Its built JS still contains the same configured ID. This proves local configuration preservation, not ownership of the intended GA4 stream.
- Prior source inspection established one application loader/manual emitter and no standalone GTM container in the frozen candidate. Account-side additional destinations, tags, GTM and edge injection remain **UNQUALIFIED**, especially after the production frontend change below.

Required dated owner evidence (redact credentials, access tokens and unrelated account information):

1. Property/web stream identity and matching Measurement ID; record date, time and timezone, and accountable owner/reviewer.
2. Enhanced Measurement → Page views advanced settings showing **Page changes based on browser history events disabled**.
3. Automatic site-search review: actual on/off state, query parameters, collected fields and any approved redaction. If retained, the real-tag test must still demonstrate no sensitive query/search-term exposure. Review form/outbound and other automatic collection as relevant.
4. Review of competing GTM containers, additional Google tag destinations/config calls and edge-injected tags. Record what was checked and the outcome rather than assuming absence.

An authorized Editor or above can review/change Enhanced Measurement under Admin → Data streams → web stream → settings. This task only requests proof; it did not perform that change. [Google's account-settings guidance](https://support.google.com/analytics/answer/9216061?hl=en).

Google explicitly distinguishes config pageviews from history measurement: `send_page_view:false` alone does not disable Enhanced Measurement history events. [Official manual-pageview guidance](https://developers.google.com/analytics/devguides/collection/ga4/views?technology=websites).

## 2. Real-tag requalification — NOT RUN / UNQUALIFIED

The known-failing matrix was **not rerun**, because the required account correction could not be verified. This does not assert that today's account settings are unchanged; their current state is unknown. No public tag fetch was substituted for owner/account evidence.

Last completed evidence, carried forward and clearly historical:

- `ops/journey-ga4-final-20261023/real-tag-matrix.json`: **10 intended / 14 observed pageviews**, 16/20 step expectations passed, four failed, with synthetic query-string exposure.
- **15 intercepted requests / 17 events:** 14 `page_view`, 2 legitimate `movie_view`, 1 legitimate `scroll`. Feature events are not duplicate pageviews. No collector requests were forwarded to Google.
- The served tag at that prior run contained history measurement enabled. Its automatic-only diagnostic emitted pageviews with manual views suppressed. That establishes the earlier cause, not the current account state.

Existing frozen implementation/harness is preserved. After dated owner/account evidence is accepted, repeat the **same 20-step sequence** using `ops/journey-ga4-final-20261023/real-tag-matrix.cjs` and its frozen `qualified-dist`; do not rebuild source, edit Google's response, change expected counts or filter out unexpected requests.

Required outcomes remain:

- Initial denied load, repeated consent update, same-URL/hash transitions, private routes and denied/withdrawn navigation: zero unauthorized collection.
- Initial eligible grant, homepage/movie/search/query navigation, eligible back/forward changes, reloads, direct deep links and later eligible grant: the documented sequence totals **10 intended / 10 observed pageviews**.
- Current-tab and cross-tab withdrawal work; all page titles, locations and referrers correspond to the correct ready route. Inspect **all** events for sensitive URL/query/referrer/search-term exposure, not only manual pageviews.
- Parse newline-batched POST events separately from HTTP request counts; retain legitimate feature events under their actual names. A nonzero test exit or failed payload check remains a failed gate.

If account proof shows the settings were not corrected, stop at that finding rather than repeatedly running the same matrix. If correction is documented but one fresh matrix still fails, retain NO-GO and investigate that new evidence.

## 3. Actual GA4 receipt — UNQUALIFIED

No Realtime or DebugView inspection occurred because authenticated authorized access was unavailable. No synthetic collector traffic was sent in this task. Intercepted requests from the previous qualification do **not** prove Google accepted or processed events.

Owner receipt checklist, after the intercepted matrix passes:

- [ ] Confirm the correct property/web stream and matching deployed/candidate ID; record reviewer, time/timezone, relevant internal/developer filters and test-browser identity without publishing cookie/client/session identifiers.
- [ ] Use a small authorized browser session tied to the **qualified isolated candidate**, with debug mode limited to that browser. Do not treat the newer unqualified production frontend as proof of this candidate's behavior.
- [ ] Open GA4 DebugView (Admin → DebugView) and Reports → Realtime; verify the property selector and capture redacted timestamps/screenshots/event details.
- [ ] Observe initial load/grant, movie/search, query/back/forward, reload and deep-link events with correct page location/title/referrer. Check `movie_view` separately. Use a minimal session; no bulk synthetic traffic is needed.
- [ ] Confirm no collection before consent, on private routes or after same-tab/cross-tab withdrawal. Explain any filters/delays before interpreting missing events as success.
- [ ] Retain dated account-settings evidence, successful interception results and actual receipt evidence as **three separate** records. Never paste passwords, private keys or authentication tokens into reports.

No receipt PASS will be issued solely from a successful script request, HTTP response, tag download or screenshot of aggregate traffic.

## 4. Owner privacy and rights approval checklist

All items below remain **OPEN — no legal/rights/publisher approval supplied**. Record the decision, supporting evidence, reviewer and date before sign-off.

- [ ] **Business/controller identity:** legal operator, appropriate address/contact, responsibilities and rights-request channel. A published email is not proof of business identity or a legal assessment.
- [ ] **Privacy disclosures:** actual processing/purposes, retention/deletion, cookies/storage, applicable jurisdictional rights, international transfers, children and US privacy opt-outs/GPC where applicable. Do not certify legal compliance from the banner alone.
- [ ] **Consent renewal:** define policy/version, renewal trigger and retention/expiry. Current code has no enforced policy-version renewal; approve requirements before treating it as final.
- [ ] **Storage-failure handling:** the local fix stops optional analytics in the current document and tries to remove the stale preference. If storage writes/removal both fail, the safeguard cannot persist through reload or guarantee other-tab withdrawal. Approve the disclosed behavior or commission stronger handling; do not sign it off as universally persistent denial.
- [ ] **Third-party processors:** inventory Google Analytics, existing fonts/preconnects, media/embeds, streaming links and other relevant services. Before-consent GA blocking is not a whole-site no-third-party guarantee. Confirm vendor agreements/transfers and disclosure accuracy.
- [ ] **Poster/backdrop commercial permissions:** retain the applicable source, license/permission, commercial advertising use, caching/redistribution limits and required attribution for each relevant class of assets. No media permissions have been inferred from reachable image URLs.
- [ ] **TMDB/IMDb data/attribution:** verify actual commercial terms/contracts for data/images/ratings/synopses and required logos/notices. Existing source text claiming attribution is not evidence of compliance. Prior review did not establish approved TMDB logo/non-endorsement presentation or commercial agreements. See the provider references in the prior final qualification; no license is invented here.
- [ ] **Original editorial content:** identify genuinely authored original reviews/guides/recommendations, viewing/research basis, author/editor, dates, sources and rights. Metadata/overviews/cast/availability rendering alone does not certify original editorial value. No article or Web Series feature was created.
- [ ] **Journey requirements:** verify account/site ownership, connected GA4, qualifying traffic and publisher decisions; obtain account-issued integration/CMP/ads.txt/custom-React instructions only after approval. Any ad activation requires separate explicit authorization.

## 5. Journey eligibility — UNQUALIFIED / NO-GO

The current official requirements include **1,000 premium sessions over 30 days**, connected GA4, original brand-safe content, engaged readership and frequent updates. Image rights and traffic quality are reviewed; a minimum does not guarantee acceptance. [Journey minimum requirements](https://journeymv.zendesk.com/hc/en-us/articles/24633185741723-Journey-Minimum-Requirements).

No GA4 country/session export, authenticated connection proof, rights clearance or publisher acceptance was available. No traffic/engagement/revenue numbers were fabricated. The owner must supply a private complete 30-day sessions-by-country/source/landing/device export and engagement/invalid-traffic context for Journey to evaluate; sessions are not pageviews.

## 6. Candidate preservation and current production drift

Fresh hash verification PASS:

- Original Journey inventory: **769 files**, zero mismatches.
- Privacy/crawler inventory: **394 files**, zero mismatches.
- Latest GA4 candidate inventory: **796 files**, zero mismatches.
- Frozen `qualified-dist`: **76 files**, zero mismatches; same Measurement ID and no AdSense/Journey/Grow loader markers. No source, dependency, test harness or candidate artifact was changed by this task.

Previous test results are **carried forward, not rerun**: 127 targeted tests, 103 Chess presentation tests, 66 responsive checks, build and Nginx crawler/privacy checks passed. They do not certify the new production image discovered below. No QA infrastructure was created, so there were no new disposable services to clean up.

### Newly discovered production baseline change

Read-only Docker inspection found 52 containers, no additions/removals against the last checkpoint, but **21 container records differ** in IDs, image/start/restart and/or sanitized configuration/mount fingerprints. `drift-summary.json` identifies the changed fields without exposing environment values. Their change owner and release scope are not established by this task; do not assume a maintenance hold or compatibility.

- Current frontend: **`sha256:78b0b27e04e9da08c36f5cc3654a7f95e240d2ddaf9e744a42974c50372031f0`**.
- Previous qualified Chess frontend: **`sha256:d53c9d513a20ae566611a2c8d1e73adab83536f2a3acdce3eb05ac9087bcde53`**.
- API image remains **`sha256:168e63d6de2c9a927c5ce66610ed2202acc9f5e64fa64bf58c9615588d534562`**, but its start/restart/configuration record also differs. An unchanged API image is not proof that all surrounding state is unchanged.

The current frontend image is locally available; **availability is not rollback qualification**. The old d53 Chess image must not automatically be used to roll back this newer production release. The frozen Journey candidate is based on d53; compatibility with 78b0 and any intervening work is **UNQUALIFIED**. No production bundle/source was replaced or rebuilt, and no external changes were undone.

Before a deployment artifact can be prepared, reconcile the current frontend's provenance/source/image manifest and approved features, confirm Chess/Games compatibility and determine a current approved rollback target. Assess rollback's privacy/analytics/conditional-ad behavior explicitly: older frontend images can restore older notices and legacy tracking/AdSense paths. A safe rollback needs an approved containment policy and journal-bound exact digests, not simply an image that exists.

All mandatory technical gates have **not** passed. Consequently Phase 5's condition to prepare a new immutable frontend-only image is unmet. No new image, deployment command, production rollback operation or release-hold change was prepared/executed. Preserve authentication, Games, Instagram, OTT-data and other existing holds.

## 7. Evidence, exact changes and next action

New files only: this report and `ops/journey-ga4-account-requalification-20261023/` containing preservation checks, sanitized read-only production inspection/script, drift summary, gate decisions and a changed-file inventory. No implementation files changed.

Evidence files:

- `preservation.json` — candidate/build/config preservation, no test/build rerun.
- `production-readonly.json` — timestamped current sanitized container/image fingerprints; production mutations false.
- `drift-summary.json` — changed fields/current-versus-prior frontend; compatibility UNQUALIFIED.
- `gates.json` — separate account, receipt, test and four readiness decisions.

**Exact next actions:** provide dated matching-stream settings/competing-tag/site-search evidence; reconcile the newer production frontend and its approved rollback baseline; then run one unchanged frozen real-tag matrix once the account correction is verified. Require 10/10 pageviews and zero unauthorized/sensitive collection, followed by authorized minimal actual receipt evidence. Complete the owner privacy/rights checklist before deployment/application/activation decisions.

Do not infer that today's settings are corrected, repeat the previous failing matrix without new evidence, or deploy from the old Chess baseline. Production execution remains prohibited; all holds remain in force. Stop here pending the external evidence and baseline reconciliation.
