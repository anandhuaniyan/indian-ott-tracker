# Test and verification results

All new browser tests use loopback synthetic APIs with external requests blocked. No production analytics or database writes.

## Fresh execution

- SEO red control: **5 passed,1 failed** before the fix; stale artwork confirmed in observed test output/seo-before.json.
- Relevant frontend suites: **128 passed,0 failed,0 skipped** (vitest-results.json/tests.log), covering ad boundaries, consent, tracking, SEO, analytics, shared legal copy, Public/Search and styles.
- Production Vite build: **exit0**. Existing Router/outDir notices are retained and nonfatal. No container image built.
- Editorial completeness tool: **11 passed,0 failed**, synthetic positive/negative records; not proof of real licenses/viewing.
- Chromium/WebKit  x 390/1440: **4 passed**. Actual built movie-to-privacy navigation removes stale artwork; one canonical/main heading, named buttons, no overflow, denied Google loader absent, no ad nodes. No physical-device/full accessibility audit claimed.
- Raw public audit: **16 responses 200**:12 crawler-style pages, robots/sitemap index,2 ordinary legal pages. No scripts executed. A child movie-sitemap request returned 403; complete real movie/search/content audit remains unqualified.
- Production drift/source/routing preservation: final sealing receipts are authoritative; no change is inferred merely from earlier healthy status.

## Harness failures retained as limitations

Initial new-browser run could not find WebKit in its default cache. Corrected only the path to the already-installed qualified cache; full four-case run passed. No installation/assertion suppression. Separate audit module needed __file__; after correction protected sitemap403 remained unresolved. No bypass or movie-audit PASS claimed.

## Preserved, not rerun

Frozen real-tag **10/10 pageviews,20/20 steps,41/41 payload checks**, zero forwarded collectors. Prior 66 responsive and 103 Chess checks remain historical. Recovery 314/314 files,24 layouts,38 motion samples remain historical; no paused recovery tests repeated. Tracking/consent and protected Games/Auth source remain unchanged; irrelevant authentication recovery/capacity matrices were not run.

## Unqualified

GA4 saved UI/receipt/traffic; full live content/image rights; field CWV/CrUX and screen-reader/physical devices; restricted sitemap/movie/search samples; approved ad/CMP/SPA lifecycle; production-safe rollback/open tabs; maintenance acknowledgements. Unavailable account/legal/vendor tests are not passed or hidden as skips.
