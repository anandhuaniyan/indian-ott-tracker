# Google Live Inspection investigation - 8 October 2026

## Requested URL and exact noindex reason

https://otttracker.in/people/506277 is Natsumi Okada (provider ID 3173258). The running production public person detail returns seo_indexable=false. This is a computed decision under app/seo/__init__.py, rather than a manual toggle to change. The completed 1,245-URL audit classified it as intentional noindex, absent from person sitemaps, crawl allowed, HTTP 200, correct canonical. That classification is still correct.

The record has one FULL/public movie credit: SHIROBAKO the Movie, movie 31503, 2020-02-29, Key Animation in Visual Effects. There is no biography, profile photo, IMDb ID, birthday or birthplace. Existing eligibility requires two distinct public movie credits, or one public credit plus an identity signal or a qualifying significant role. Key Animation / Visual Effects does not match that significant-role expression. Consequently none of the eligibility alternatives applies. No thresholds, records or visibility rules were changed.

The initial SPA shell has index,follow and no page canonical. After fetching this record, the deployed Person component passes noindex={!data.seo_indexable} to Seo; the rendered DOM has Natsumi Okada's title, the exact HTTPS canonical, and noindex,follow. This was verified in a real browser before and after deployment. Thus the user's reported Google noindex is expected. We did not run an authenticated Search Console inspection or retrieve Google's exact historical rendered HTML; attribution of that specific inspection to the SPA is an inference from the reproduced routing and DOM behavior.

## Separate confirmed routing defect and narrow change

Both running versions omitted google-inspectiontool: frontend /etc/nginx/conf.d/default.conf and API BOT_UA_PATTERN. Before the fix, both official InspectionTool agent shapes received the empty SPA shell from the public route (HTTP 200, zero visible body characters), while Googlebot received visible crawler HTML. Direct API /_render testing of eligible person 553412 returned incorrect noindex for both inspection agents because bot_detected was false. Public inspection requests were routed to SPA, so that direct-render noindex was a separate reproduced API defect, not proof that eligible pages received that directive through public Nginx.

Added only google-inspectiontool to both case-insensitive patterns. The rest of both runtime files is byte-identical to their immediate pre-change backups. No SPA asset changes. Regression tests cover both official inspection agents and Googlebot against information, movie, eligible-person and excluded-person routes, checking visible HTML, canonicals and directives, and recognition by the Nginx routing expression. Existing escaping/link assertions remain, with punctuation asserted separately to avoid source encoding dependence.

Official agent reference: https://developers.google.com/crawling/docs/crawlers-fetchers/google-common-crawlers#google-inspectiontool . Desktop uses the published desktop shape; smartphone uses the published Nexus 5X shape with Chrome/153.0.0.0 substituted for Google's variable Chrome version placeholder. Requests simulate these UAs from this host, not verified Google IPs.

## Tests and deployment

46 tests passed locally and in the candidate API image: test_seo.py, test_crawler_rendering.py, test_content_safety.py and test_public_dedup.py. Candidate tests used SQLite, no network and no production volumes or environment file. Existing deprecation warnings remain. Candidate and deployed frontend nginx -t passed. Candidate API public_pages.json parsed with all nine informational routes. Scoped git diff whitespace check passed.

Production project/network/database and original settings were validated through release.ps1: indian-ott-tracker, indian_ott_network, indian-ott-tracker_ott_postgres_data. API retains migration-free uvicorn startup, user, read-only filesystem, media/private-upload volumes, ports and live environment. Existing production Compose override chain was used with final pinned image override and up --no-deps --no-build --pull never --wait for API/frontend only. Five other service container IDs remained unchanged. API/frontend are healthy. No migrations, second stack, credentials/media/data edits or unrelated source changes.

Release directory: ops/seo-inspection-20261008. Backups, hashes, baseline identities, pinned release and rollback overrides are retained there.

New API: otttracker-seo-inspection-api:20261008

sha256:6bb2cdd902de8a7238f8658fc337af463c8ea5555db6b64789d08b9f6d438e56

New frontend: otttracker-seo-inspection-frontend:20261008

sha256:7e0bfa57f3634b2b844059ff9e81bd2dc33a5bd7810a69e93398549ef4a6bef8

Previous API: otttracker-seo-indexing-api:20261008

sha256:2315689dd71f636dbb5d9fed307f7030e22cd9b2ec1f5e02bcbe109532b980d0

Previous frontend: otttracker-seo-frontend:20261008

sha256:53df569b878afe83f081cf727e10e9c6cc8b4e07afe338baf78264b696e50feb

## Live verification

Saved before.json and after.json contain status, final URL, title, canonical, robots, visible content, links, response headers and timing for four public URLs and four agents. All 16 public checks returned 200 without redirect/challenge/maintenance, and no X-Robots-Tag. Googlebot and both InspectionTool agents now match:

- /people/506277: noindex,follow, visible name and filmography link, 159 body characters.
- /people/553412: index,follow, visible name and filmography link, 182 characters.
- /movies/31503: index,follow, visible overview, movie facts and person links, 791 characters.
- /about: index,follow, informational body, 1,311 characters.

All crawler canonicals are https://otttracker.in plus the exact route. Direct API eligible rendering now gives index,follow to all three crawlers. Ordinary browser HTTP remains SPA; JavaScript DOM checks give the intended person directives. Real browser filmography navigation from 506277 to movie 31503 successfully loaded the movie and index,follow canonical metadata.

Repeated requests without cache bypass headers in forward and reverse UA order all returned Cloudflare DYNAMIC, no Age or X-Robots-Tag, and correct distinct browser/crawler bodies. Vary: User-Agent is absent. No current cache HIT or cross-UA contamination was reproduced; cache configuration was not changed, and account-side Cloudflare cache logs/rules were not available. Do not enable shared HTML caching without accounting for the UA-dependent representation.

Container recreation temporarily made frontend unavailable to the tunnel: ten unique public URLs logged origin errors between 13:08:09 and 13:08:34 UTC (21:08 Singapore). All ten were rechecked with Googlebot and returned 200 with their expected directives; see tunnel-release-errors.txt and restart-url-rechecks.json. No API/Nginx/tunnel errors appeared in the checked stable period since 13:09 UTC. This restart interruption is distinct from the user's earlier Live Inspection result and historical September crawl errors. Historical per-container logs were not retained across recreation; the exact 17:56 Google request was not verified from logs.

## Exact rollback

Run in C:\Users\anadh\Development\indian-ott-tracker:

```powershell
& .\ops\seo-inspection-20261008\release.ps1 -Phase Rollback
& .\ops\seo-inspection-20261008\restore-files.ps1
```

The first command restores the immediately previous API/frontend images using the same scoped Compose chain and configuration guards. The second restores only render.py, nginx.conf and test_crawler_rendering.py from hash-checked backups, refusing to overwrite later source edits. Original database, volumes and the prior SEO/indexing release are preserved. Verify service health, running nginx -t and public routes after rollback. Rolling back reintroduces the inspection routing omission; it does not alter intentional noindex policy.

## Search Console action

506277 should continue to report excluded by intentional noindex; it is not an accidental-noindex fix or candidate for Request Indexing under current rules. Use a fresh Google Live URL Inspection for an eligible URL such as /people/553412 to confirm Google's own fetch now receives visible server-rendered content with index,follow. Only simulated agent requests and actual normal-browser DOM rendering were verified here. No indexing promise or blanket Validate Fix recommendation follows from this targeted routing correction.
