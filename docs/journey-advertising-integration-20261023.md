# Journey advertising integration — implementation

**Ready for isolated code/image review. Advertising is OFF. No production deployment or activation occurred.** This is an implementation report, not another eligibility investigation. Original Journey and paused Chess recovery evidence are preserved.

## Candidate and exact files

Implemented in `ops/journey-advertising-integration-20261023/source`, copied from the latest isolated Journey candidate. The root working frontend and protected workstreams were not modified.

Eleven source/configuration files differ from that candidate:

- `.env.advertising.example`
- `src/main.jsx`
- `src/config/advertisingRelease.js`
- `src/components/AdvertisingIntegration.jsx`
- `src/components/AdvertisingIntegration.test.jsx`
- `src/services/advertising.js`
- `src/services/advertisingConfig.js`
- `src/services/adScriptLoader.js`
- `src/services/journeyProvider.js`
- `src/services/advertisingRuntime.js`
- `src/services/advertisingIntegration.test.js`

`integration.patch`, source/build manifests and the exact artifact inventory accompany the implementation. Historical source, analytics/consent logic, shared legal copy, game/auth/Instagram implementations remain unchanged.

## Architecture implemented

One invisible React component at the router root owns the integration. It adds no ad units, wrappers, spacing, styles, live regions or focus changes. Journey controls automatic placement; existing manual AdSlot/AdPlacementBoundary remain inert.

Configuration combines an explicit build flag (`VITE_ADVERTISING_ENABLED=false`), reviewed release inputs, allowed page types, an exact approved script URL and a verified consent/lifecycle bridge. Flags alone cannot activate anything. The release inputs remain false/empty and the bridge remains null: no fabricated publisher ID, script, CMP or Journey global API.

The head loader uses async, `data-noptimize=1`, `data-cfasync=false`, ownership/conflict checks, one attempt per URL/document, cancellation and bounded timeout. Failed/aborted loads are not automatically reinjected. URL validation restricts future input to the official wrapper host/path and rejects credentials/query/hash/protocol-relative/untrusted URLs.

The serialized runtime requires current route readiness, settled content rather than loading placeholders, approved page type, matching consent-policy version and no privacy-control denial. It passes no query/hash/token context. It deduplicates updates, cancels stale work, calls the reviewed stop contract on withdrawal/private navigation, bounds lifecycle hooks and halts on failure. Failed teardown invokes a separately verified emergency-stop contract; no claim is made that merely removing a script stops vendor code.

Consent changes, cross-tab storage, focus/visibility and restored-page events trigger rechecks. A broken CMP subscription blocks loading. Default OFF installs none of these runtime listeners. Provider failures are contained without disrupting movie/navigation rendering or starting retry loops.

## Supported pages

Automatic route classification supports homepage, numeric movie details, Discover/genre/language discovery, OTT index/platform listings and existing editorial article routes. Search is excluded from automatic vendor loading; Games/Chess, rooms/multiplayer, authentication/admin/account, payment/support/submission and unknown/legal routes remain excluded. The historical search selector-preview API is retained for compatibility but cannot load a vendor or render a manual ad.

Mobile sizing/placement belongs to the approved automatic provider, not competing manual units. The OFF state adds no reserved ad height. Active vendor accessibility, placement density and CLS still require genuine integration qualification.

The official [custom-framework guide](https://journeymv.zendesk.com/hc/en-us/articles/55037817279771-Installing-the-Journey-Script-Wrapper-on-a-Custom-Built-Site), checked 23 October, specifies a single wrapper, post-render execution and account-enabled custom pageload listeners. The [homepage guidance](https://journeymv.zendesk.com/hc/en-us/articles/24233852671643-If-you-re-not-seeing-ads-on-your-site) says homepage content/sidebar placements are intentionally omitted. This implementation does not force them or invent vendor refresh/teardown APIs.

## Tests and immutable image

Latest relevant frontend suites: **188 passed**; existing Chess presentation: **103 passed**; frontend authentication: **6 passed**. No failures/skips in these final runs. These cover disabled/denied/granted/withdrawn/stale consent, routes, cancellation, duplicates, script failure/timeout, CMP failure, async emergency errors and compatibility.

Final clean release browser run: **52 page/viewport checks**, Chromium and WebKit at mobile/desktop widths, synthetic APIs, zero advertising/external-script requests with historical grants. These are not real Journey/CMP or physical-device tests. Production Vite build and Nginx syntax pass; **361/361 packaged static hashes match** the actual local image.

Final immutable candidate:

`sha256:33ae0e13424528323aa4c85fc20d0ddbd00bd5d50cd2b28c162a731277859cad`

Tag: `otttracker-journey:integration-20261023-cae6b9b0acc8`. It uses the exact local78 Nginx base and retains all74 current non-index assets and qualified baseline assets, then overlays the clean OFF build. It is not an approved replacement for production merely because it is built.

One initial browser assertion raced static legal HTML before React boot; waiting for the React-only preferences control fixed the harness without weakening assertions. One isolated Nginx check needed CHOWN for temporary directories; only that disposable network-none container received it. Failures/logs are retained. Intermediate unused owned review images were removed; the final candidate remains intentionally available. No production resources were attached.

## Activation and release limits

Real Journey loading remains blocked pending the genuine account script, publisher approval/custom listeners, reviewed CMP consent bridge and supported SPA stop/refresh/emergency behavior. The current privacy panel remains accurately disabled for advertising. No existing analytics event owner was replaced.

The source preserves the qualifiedd53 feature baseline plus Journey fixes, while actual production is older78/API168. A deployment must explicitly approve that scope; it cannot silently resume Chess recovery or claim a Journey-only delta over78. Bare78 rollback loses new assets and restores legacy privacy/loaders. See the concrete [release proposal](../ops/journey-advertising-integration-20261023/RELEASE-PROPOSAL.md) and [activation steps](../ops/journey-advertising-integration-20261023/ACTIVATION.md).

**Isolated review: GO. Production deployment/activation: not authorized and not ready.** All production holds remain. No database/media/auth changes, production container replacement/restart, cache purge, application submission or traffic investigation occurred.
