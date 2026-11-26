# GA4 verification and owner evidence checklist

Site https://otttracker.in; Measurement ID **G-P5PVB32PP8**; stream **15729389524**. Owner-reported correction is dated 23 October 2026 SGT. Available in-app/MCP browser inventories contain no authenticated tabs; no GA4 connector is available. No credentials or synthetic production session were requested/generated.

## Decisions

- **PASS:** matching configured public Measurement ID and one intended application pageview emitter. A supplied stream ID does not independently establish account ownership.
- **PASS, preserved:** frozen real-tag10/10 pageviews,20/20 navigation/consent steps,41/41 payload/context checks, zero forwarded collectors. This covers initial/deep-link/reload/history navigation, sanitized context, distinct movie_view events and tested normal withdrawal/cross-tab restrictions.
- **PASS, unit evidence:** private/noindex/error readiness, disabled analytics, deduplication and disclosed document-level storage-failure behavior in relevant suites. This is not an all-browser persistence guarantee.
- **UNQUALIFIED:** authenticated saved settings and competing account destinations/GTM/edge configuration. Owner reports page loads on, history views off, Site search off; delivered-tag/runtime evidence corroborates correction, not saved ownership/UI.
- **UNQUALIFIED:** actual GA4 receipt and historical production analytics accuracy. Interception or successful HTTP transmission does not prove processing.
- **UNQUALIFIED:** durable withdrawal when both storage writes and removal fail, including other existing tabs/reloads. Current-tab blocking and its disclosed warning do not solve inaccessible persistent state.
- **NOT APPLICABLE:** active advertising integration; candidate has no available provider.

The new SEO cleanup preserves tracking, consent, title/location/readiness code. Relevant unit regressions pass; the completed real-tag matrix was not rerun. Requalify affected cases only if those assumptions change.

## Exact owner workflow

1. Sign in normally; select the property owning OTTTracker. Admin â†' Data streams â†' matching website/stream/Measurement ID. Capture dated/redacted saved page-load/history/site-search options, reviewer/timezone, property identity and additional-destination/competing-tag review. Do not send passwords, cookies or tokens.
2. Inspect **existing ordinary traffic** in Reports â†' Realtime. Save event names/page context and timestamps; distinguish page_view from movie_view/scroll. Totals alone do not qualify the frozen candidate.
3. Candidate-specific receipt requires separate authorization for a bounded diagnostic session on its exact endpoint/build. Do not substitute production 78 or disable interception in the frozen harness. No forwarding diagnostic session is authorized here.
4. After that approval, use device-specific Tag Assistant/debug mode, Admin â†' Data display â†' DebugView, select the device and inspect page_view/movie navigation parameters: page_title, page_location, page_referrer, event times, consent state and expected count. Record endpoint/build and internal/developer filters. Check Realtime too; remove debug mode afterwards.
5. Correlate denied/private/withdrawn browser requests with receipt. Missing DebugView events alone can reflect filtering/delay, not proof of zero collection. Keep evidence private/redacted.

Official [SPA measurement](https://developers.google.com/analytics/devguides/collection/ga4/single-page-applications) and [receipt verification](https://support.google.com/analytics/answer/9333790), checked 23 October. Historical detail: `docs/journey-ga4-owner-correction-20261023.md`. No account setting changed.

## Optional connection route

Plugin discovery found Windsor.ai advertising GA4 reporting capability, currently uninstalled/unconnected. It was already suggested within the last seven days, so no duplicate suggestion was issued. No installation, permission change or account read occurred. An owner may choose that connection after reviewing its third-party data access, or supply the manual redacted evidence above. Reporting capability does not itself prove access to saved Admin settings or DebugView. No claim that every possible integration is unavailable.
