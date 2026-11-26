# Journey placement component design — not installed

Companion to [the readiness audit](journey-readiness-audit-20261020.md). These sketches are architecture proposals, not working Journey integration code. No imports, routes, scripts, environment templates or production behavior were changed.

## Contract

Use `MonetizableContent` for a stable, uniquely selectable editorial container and `AdPlacementBoundary` for an optional layout break only if Journey confirms that a dedicated target is needed. Journey normally injects its own units using content selectors. Never render AdSense `<ins>`, call a guessed Journey global, manually refresh impressions, or automatically insert breaks every N paragraphs.

Use three distinct decisions: route permission, reviewed content eligibility and consent/vendor readiness. The first two control inventory eligibility; Journey's approved CMP controls vendor consent behavior. Do not substitute `ott-consent.advertising` for TCF/GPP signals. Privacy disclosure/CMP rendering may have a separate lifecycle from ad inventory.

Proposed build flag: `VITE_JOURNEY_PREPARED_LAYOUT=false` by default. It enables approved targeting/reservation markup, **never a script loader**. A later independent `VITE_JOURNEY_ADS_ENABLED=false` flag must also remain false until account approval, lifecycle qualification and production approval. Setting either flag in an already-running container does not change a compiled Vite bundle. No wrapper URL/ID is supplied in this proposal.

```jsx
// Design sketch only. Explicit content decision must come from reviewed data.
import { useLocation } from 'react-router-dom';

function routeAllowsInventory({ pathname, search }) {
  const denied = /^\/(games|admin|login|signup|verify-email|forgot-password|reset-password|deep-search|readers-corner|request-movie|support|donate|contributions|paynow)(\/|$)/i;
  if (denied.test(pathname)) return false;
  if (pathname === '/search' && new URLSearchParams(search).get('mode') === 'deep') return false;
  return pathname === '/' || pathname === '/search'
    || /^\/movies\/[0-9]+$/.test(pathname)
    || /^\/updates\/[a-z0-9-]+$/.test(pathname);
}

export function MonetizableContent({ decision, children }) {
  const route = useLocation();
  const prepared = import.meta.env.VITE_JOURNEY_PREPARED_LAYOUT === 'true';
  const allowed = prepared && routeAllowsInventory(route)
    && decision?.reviewed === true && decision?.safe === true
    && decision?.rightsCleared === true && decision?.substantialOriginalValue === true;
  // No extra targeted class or reserve on disabled/unknown/ineligible content.
  return <article className={allowed ? 'journey-editorial-content' : undefined}>
    {children}
  </article>;
}
```

This is deliberately stricter than the current metadata score. Do not infer `reviewed` from “data exists” or treat a missing `data.ads.eligible` as true. Route matching is a second guard, not the vendor lifecycle solution. Keep semantic nesting valid: replace an existing article wrapper rather than inserting article-in-article automatically. If a different type of page needs a section/main wrapper, supply a constrained semantic variant during implementation.

`AdPlacementBoundary` proposed props: `placement` from a fixed enum, `pageDecision`, and a vendor-confirmed layout profile. Return null when disabled or ineligible. Approved profiles live in external CSS and define media-query dimensions appropriate for actual supported creatives. Do not accept arbitrary raw HTML, URLs, client IDs or inline size strings. Use stable page/placement keys and descriptive labels. The wrapper/vendor remains responsible for actual creatives and impression lifecycle; the component creates no ad requests.

Candidate placement enum: `home-after-introduction`, `movie-after-editorial`, `search-after-results-group`, `article-in-content`, `article-desktop-sidebar`. These are internal design names, not official Journey slot IDs. Only implement supported candidates after support confirms selectors; often the outer content container is all that is needed.

## Reservation rules

- No placeholder gaps while the feature is disabled, on excluded pages or where content decisions are unknown.
- Where an approved ad layout applies, reserve space from the first render for the supported breakpoint rather than adding a visible block after consent or auction completion. Choose policy for denied consent/no fill before launch; do not collapse a block already in view and shift content.
- No guessed universal 90px/250px reservation. A 300px-wide creative must never force horizontal overflow at 320px viewport with page padding. Creative dimensions, margins and desktop sidebars must fit the actual available container width.
- Layout CSS must be external under the current CSP. Re-measure CLS for real vendor insertion, no fill, expansion, resize and route transitions; a placeholder alone cannot guarantee stability.
- Do not lazy-load the wrapper or its iframes with application IntersectionObservers. Use the vendor-supported loading/reservation behavior. Keep image lazy loading separate.

## Future vendor lifecycle boundary

The later adapter must consume the exact approved account instructions, wait for both content readiness and appropriate CMP readiness, load once where permitted, and use only documented support-approved route handling. Journey's custom-site listeners need enabling through support. React lazy/Suspense and API completion are separate readiness points.

On transitions to excluded pages, prevent new placements and refresh, remove or teardown existing anchors/overlays/units and confirm what network/CMP activity remains. A loaded global script survives component unmount. If Journey offers no reliable supported teardown, isolate transitions with full document navigation and confirm direct excluded pages omit inventory loading. Do not implement a guessed `window.Journey.destroy()` or assume deleting the script node stops execution.

## Verification required before wiring the design

Test flag absent/false/true, every explicit route exclusion and unknown/error/empty state, game and auth aliases, deep-search query mode, malformed content decisions, delayed content, consent grant/revoke, storage failure, repeated navigations, resize/no-fill, and private→public→private transitions. Assert disabled components create neither script requests nor targeted gaps. Use a mock adapter for lifecycle tests; real account scripts require separate authorization. Confirm behavior with real vendor staging checks before considering the design integration-ready.
