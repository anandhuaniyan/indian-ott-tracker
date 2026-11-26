# Journey GA4 owner-correction verification — 23 October 2026 (SGT)

**The previously failing real-Google-tag matrix now PASSES: 10 intended / 10 observed pageviews, all 20 steps, and all 41 independent context/privacy checks.** No implementation, expected count or downloaded Google code was changed to obtain this result. All collector requests were intercepted; actual GA4 receipt remains **UNQUALIFIED**.

This is a follow-up to `docs/journey-ga4-account-requalification-20261023.md`. Earlier reports/evidence remain unchanged and are historical checkpoints, not today's runtime result. No production deployment, account-setting mutation, database write, authentication change, restart, signing/session operation, ad activation or hold removal occurred.

## 1. Owner report and saved-settings evidence

The owner reported in this chat on 23 October 2026 SGT:

- Site: https://otttracker.in; web stream **15729389524**.
- Measurement ID matches the frozen candidate: **G-...2PP8**, SHA-256 `9f158feef73ad1e608549ad09e23831480b48f6af7634db35d0eb6b90cdc0b1e`.
- Page loads enabled; browser-history pageviews disabled; automatic Site search disabled.

This is dated **owner-reported evidence**, not an authenticated inspection of the saved settings. No screenshot or evidence path accompanied the response. Current tool inventory has no GA4 connector, and the available in-app/MCP Apps browser inventories have no open tabs or authenticated analytics session. No credentials were requested, entered or saved.

**Delivered-tag correction — PASS in isolated runtime.** The real tag fetched for the same configured Measurement ID no longer includes `__ccd_em_page_view` or `__ccd_em_site_search` in its delivered resource/function list; its recorded history module is absent, rather than the earlier enabled module. More decisively, actual generated requests now match the manual model without history duplicates or synthetic query exposure. This corroborates the reported correction. Presence/absence of minified modules alone is not the sole proof and does not replace authenticated account ownership/settings inspection.

**Saved account UI/ownership — UNQUALIFIED.** Retain a dated screenshot or authorized inspection showing the matching property/stream and saved options, with reviewer/time/timezone. Page loads remaining enabled is compatible with the application's per-document `send_page_view:false`; it was not changed by this task. No competing-tag account review was supplied.

## 2. Frozen inputs and unchanged test

- Reused the 76-file frozen `ops/journey-ga4-final-20261023/qualified-dist`; no build, dependency install or source reconstruction.
- Copied the existing `real-tag-matrix.cjs` byte-for-byte into a new evidence directory; harness SHA-256 **`e6f342561983ea7cb5dc5b1e188d19573e8fe0537bdfd69a9fc8a686a44d4366`** matches the original.
- A local junction points to the frozen build. All results are written under `ops/journey-ga4-owner-correction-20261023`, leaving earlier candidates and evidence untouched.
- The final matrix used the actual existing Google tag, not a mock, edited vendor response or automatic-only diagnostic. Logging instrumentation remains the same as the earlier matrix. Synthetic API fixtures and the prior qualified baseline CSP were used; this does not qualify the newer production configuration.
- Collector calls were captured and answered locally exactly as before; this was observation of generated requests, not selective suppression of unexpected events to change the count. Batched POST events were parsed individually. All 20 expectations remained unchanged. The run exited **0** after one complete attempt.

## 3. Exact 20-step result

- initial denied homepage: expected 0, observed 0 pageviews — PASS.
- grant analytics on homepage: expected 1, observed 1 pageviews — PASS.
- consent update without navigation: expected 0, observed 0 pageviews — PASS.
- homepage to movie detail: expected 1, observed 1 pageviews — PASS.
- movie detail to search: expected 1, observed 1 pageviews — PASS.
- query-string navigation: expected 1, observed 1 pageviews — PASS.
- hash-only navigation: expected 0, observed 0 pageviews — PASS.
- back over hash-only entry: expected 0, observed 0 pageviews — PASS.
- back to previous search state: expected 1, observed 1 pageviews — PASS.
- forward to changed query state: expected 1, observed 1 pageviews — PASS.
- private route: expected 0, observed 0 pageviews — PASS.
- return public privacy route: expected 1, observed 1 pageviews — PASS.
- page reload with saved grant: expected 1, observed 1 pageviews — PASS.
- direct movie deep link with saved grant: expected 1, observed 1 pageviews — PASS.
- cross-tab withdrawal: expected 0, observed 0 pageviews — PASS.
- navigation after cross-tab withdrawal: expected 0, observed 0 pageviews — PASS.
- reload denied direct deep link: expected 0, observed 0 pageviews — PASS.
- reject optional analytics: expected 0, observed 0 pageviews — PASS.
- grant then current-tab withdrawal: expected 1, observed 1 pageviews — PASS.
- withdraw in current tab and reload: expected 0, observed 0 pageviews — PASS.

Total **10 intended / 10 observed `page_view` events**. All 20 steps passed. Legitimate feature events are separate: **2 `movie_view` and 1 `scroll`**, for **13 total events in 11 intercepted collection requests**. Zero collection requests were forwarded to Google.

Independent `validate-context.cjs` reads the unaltered matrix result rather than modifying it. Its **41 checks PASS**:

- Every eligible pageview has the expected ready page title, pathname-only location and sanitized previous-public-page referrer. Initial/direct/reload and return-from-private cases have the expected empty referrer.
- No query string/fragment appears in any captured location/referrer, and no synthetic sensitive marker appears in any captured event field checked by the parser.
- There are zero collector requests/events on the tested initial denied, private, cross-tab withdrawal, subsequent withdrawn navigation, denied deep link, explicit rejection and current-tab withdrawal steps. This is not merely zero pageviews while hidden feature requests continue.
- Movie-view events retain movie URL/title context and are not counted as pageview duplicates. Before-consent events are not replayed merely to satisfy feature-event counts.

These are bounded results for the documented sequence and captured event fields, not proof that every untested automatic interaction or all future property settings are safe. Cookie consent persistence/storage-failure limitations remain as documented in the prior final qualification.

## 4. Competing-tag inspection

The frozen candidate retains the previously reviewed single application initialization/manual pageview owner; its source and build are unchanged. Runtime behavior now shows one pageview per intended navigation and none on duplicate-consent/hash steps in this test.

Read-only inspection of the **current production index and entry bundle** found:

- One entry module `/assets/index-aC5Pnc_0.js` and the expected configured Measurement ID.
- Google gtag loader present; **no standalone GTM container marker** in those inspected files.
- Legacy **AdSense loader code present**; no Journey/Grow wrapper marker in the inspected entry. Static presence does not prove execution/activation, and marker absence is not a complete chunk/runtime/edge audit.

This does not prove that no additional Google destinations, account-configured tags, lazy chunks, Cloudflare injection or runtime configuration exists. Those parts remain **UNQUALIFIED** and need the owner/account/edge review. No ad preference was granted, no production script was executed for this inspection, and no ad integration was installed.

## 5. Actual GA4 receipt — UNQUALIFIED

No authenticated property, DebugView or Realtime session was available. No actual collection was forwarded from this matrix. A successful collector interception or script fetch does not prove acceptance or processing by Google and supplies no traffic eligibility figures.

`GA4-OWNER-RECEIPT.md` contains the exact remaining checklist:

1. Provide dated saved property/web-stream evidence matching stream 15729389524 and the configured ID, showing history off/site-search off, page-load state and competing-tag review. Redact unrelated data, credentials and client/session identifiers.
2. Use authorized access to the correct property and a small approved test session tied to this frozen candidate or a separately qualified endpoint. The currently deployed frontend is a different baseline; its receipt cannot automatically qualify the candidate.
3. Restrict debug mode to the test browser. Inspect Admin → DebugView and Reports → Realtime; record timestamps/timezone and relevant internal/developer filters.
4. Verify expected page_view and legitimate feature event names with correct locations/titles/referrers through initial grant, movie/search, query/back/forward, reload/deep-link and withdrawal. Verify absence before consent/on private routes/after same-tab and cross-tab withdrawal. Do not bulk-generate synthetic traffic.
5. Save redacted event details/screenshots. Keep **saved settings**, **intercepted runtime** and **actual receipt** as three distinct evidence sets. Never silently change the intercepting matrix to forward traffic.

No password, private key, cookie, access token or authentication credential should be pasted into a report.

## 6. Production compatibility, rollback and holds

Current production frontend remains **`sha256:78b0b27e04e9da08c36f5cc3654a7f95e240d2ddaf9e744a42974c50372031f0`**; API remains **`sha256:168e63d6de2c9a927c5ce66610ed2202acc9f5e64fa64bf58c9615588d534562`**. Both were running/healthy in final read-only inspection. These image observations do not establish all application behavior or absence of unrelated activity.

The frozen candidate was based on the earlier qualified Chess frontend **`sha256:d53c9d513a20ae566611a2c8d1e73adab83536f2a3acdce3eb05ac9087bcde53`**. Compatibility/provenance reconciliation with the newer 78b0 image remains **UNQUALIFIED**. Do not rebuild from the dirty checkout, replace newer features with the old baseline, or presume d53 is the correct rollback target for a new release.

Before any deployment artifact is prepared, obtain the current frontend's source/manifest/release provenance, preserve its approved Chess/Games behavior, determine and qualify the appropriate pinned rollback target, and bind exact digests into the existing durable recovery journal. Review rollback's older privacy/GA behavior and conditional AdSense code; image availability alone is not privacy-safe rollback qualification. No image or deployment/rollback operation was prepared in this task.

All authentication, Games, Instagram, OTT-data and other existing production holds remain untouched. No production DB/media/Redis operations, container restart, Web Series work or advertising activation was performed. Current implementation/build files, eight authentication backend source hashes and all earlier candidate inventories verify unchanged: **769**, **394** and **796** files, zero mismatches. No unrelated source change was bundled.

## 7. Remaining privacy/rights/publisher decisions

The owner checklist in the account requalification report remains open: business/controller identity, notices/retention/rights/transfers/processor inventory, consent renewal/policy version and fully blocked storage behavior, commercial poster/backdrop permissions, TMDB/IMDb data and attribution agreements, actual original authored editorial content, and Journey account/traffic/site acceptance.

The current-tab storage-failure safety fix does not persist across reload when storage removal/write are both blocked; human approval cannot be represented as a technical guarantee that does not exist. Required provider attribution/commercial rights are not inferred from API access or the source page's assertions. No licenses, legal approvals, original-viewing claims, traffic figures or publisher acceptance were invented.

Journey application/live-ad readiness still requires connected GA4/qualifying traffic evidence and publisher review, followed by account-issued integration/CMP/ads.txt/onboarding, route lifecycle and restrictive CSP qualification. This runtime PASS does not activate or authorize advertising. No second analytics library was introduced.

## 8. GO/NO-GO decisions

- **A — Complete local candidate readiness: NO-GO pending independent saved-account/competing-tag evidence and actual receipt.** Its isolated technical runtime gate is now **PASS** (20/20 steps, 10/10 pageviews, 41/41 context/privacy checks). Do not describe this scoped PASS as authenticated account verification.
- **B — Frontend deployment: NO-GO.** Receipt/account evidence, current-frontend reconciliation, privacy/rights review and immutable image/journal/rollback qualification remain open. No deployment approval is requested while these fail.
- **C — Journey application readiness: NO-GO.** Correct account connection/traffic eligibility, content rights/originality and publisher decision remain unqualified. No rejection or approval is claimed.
- **D — Live advertising: NO-GO.** Publisher acceptance and account-issued integration/CMP/CSP/private-route/ads.txt/legal/activation gates remain open. Frozen candidate advertising remains disabled.

## 9. Evidence and next action

New report and evidence only: `docs/journey-ga4-owner-correction-20261023.md` and `ops/journey-ga4-owner-correction-20261023/`. Key files are `owner-evidence.json`, `real-tag-matrix.json`, `context-validation.json`, `matrix-progress.json`, `production-tag-inspection.json`, `production-images-after.json`, `preservation.json`, `decisions.json` and `GA4-OWNER-RECEIPT.md`.

The matrix closed its browser contexts and loopback server in its finally block and completed successfully. No disposable container was created. The build junction remains an evidence input reference; no service is running from it. Previous unit/Chess/responsive/build results were carried forward without unnecessary repetition because implementation and all frozen inputs are unchanged.

**Next:** provide dated saved settings/competing-tag evidence and perform the minimal authorized receipt checklist; reconcile the newer production frontend provenance/rollback; resolve owner privacy/rights/publisher decisions. Do not rerun this now-passing matrix without a settings/source change or a new unresolved concern. Production execution remains prohibited and all holds remain in force.
