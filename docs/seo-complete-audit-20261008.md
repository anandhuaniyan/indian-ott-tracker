# Complete Search Console audit and approval-only patch

Update: the user subsequently approved this exact patch and it was deployed. See [the production release record](seo-query-production-release-20261008.md) for current images, final live checks and restart-window limitations. The approval-only statements below describe the earlier audit stage.

Completed October 8, 2026, after the deployed InspectionTool release. Production was kept read-only for this request. No service restart, deployment, migration, enrichment job, production record update or Search Console submission was performed.

## Sources and counts

Read Metadata.csv and Table.csv directly from all six matching Downloads ZIPs. The four relevant reports are suffix (2), (3), (4) and (5). Suffix (4) repeats the same three soft-404 examples as (1); it is not three additional URLs. The unsuffixed ZIP is the previously investigated 32-server-error report, outside this four-category scope. Copies of decoded export contents are in ops/seo-complete-20261008/exports.json.

- Noindex: 1,000 exported examples, not all 2,398 reported affected pages. 722 movies and 278 people. The remaining 1,398 were not exported and are unassessed.
- Crawled, currently not indexed: 245 examples, comprising 198 movies, 46 people and the HTTP homepage.
- Soft 404: three examples, two movies and one person.
- Alternative page with proper canonical: one parameterized Discover example.

Total: 1,249 distinct examples, freshly checked through the actual public route with ordinary browser and Googlebot user-agents (2,498 page requests). robots.txt and all 61 sitemap chunks were fetched and parsed. All examples returned final HTTP 200, no challenges/maintenance pages and no X-Robots-Tag. The HTTP homepage permanently redirects to its HTTPS canonical as expected; the other examples remain at their requested URLs. All are allowed by robots.txt.

Every URL's status, final URL, canonical, robots, sitemap membership, visible body, links and record classification is recorded in ops/seo-complete-20261008/all-1249-urls.csv. Full responses/observations are in results.json, detail-results.json, sitemaps.json and the refreshed read-only db-snapshot.json. Canonical/robots assertions and actual sitemap-membership checks passed for every detail example.

## Findings by category

Noindex: 208 exported people remain intentionally excluded and absent from sitemaps. The other 792 examples (722 movies, 70 people) currently receive index,follow with correct HTTPS canonicals and sitemap inclusion. No currently accidental noindex, missing public record or invalid detail route was found. The historical labels' exact causes cannot be established without historical rendered HTML or Google inspection evidence. Person 506277 remains intentionally noindex: one public Key Animation credit, no identity signal, and no significant role under the existing rule. Its policy and underlying data were preserved.

Crawled, not indexed: all 244 detail examples have existing public, eligible records, matching canonicals, index,follow and sitemap inclusion. The HTTP homepage is an expected transport duplicate and its HTTPS target is in the sitemap. The current technical checks do not establish that Google has indexed any example. Missing source descriptions remain: 37 movies have no synopsis, and 45 people have no biography. Existing filmography/role/year, language/genre and cast/director links remain visible. No exact normalized title plus release-date duplicate candidates were found among the exported movie records. This is not a whole-catalogue duplicate audit, a semantic near-duplicate assessment or knowledge of Google's selected canonicals.

Soft 404: all three exist, are public and eligible, have exact HTTPS canonicals, index,follow, no X-Robots-Tag, and are in sitemaps. Their actual crawler and browser bodies were inspected:

- /movies/43304, Sororidad: no source synopsis or runtime/director, but title, 2026-02-20 release, Spanish, Drama and Miguel Romero cast link are visible. Crawler body 184 characters.
- /movies/43004, Error 404: Futuro no encontrado: actual film title; not an application error page. No synopsis or meaningful runtime, but release date, Spanish, Drama/Science Fiction, seven cast names and director links are visible. Crawler body 430 characters.
- /people/610600: no biography or identity details, but one public Writer credit links to movie 42213, See the happiness of 0.04, with 2011 and Writing/Writer context. Existing significant-role policy correctly makes the person indexable. Crawler body 138 characters.

The actual reason Google classified these pages as soft 404 is unresolved. Limited descriptive information is a plausible contributing factor, not a proven cause. A 200 and existing record do not certify resolution. No facts were fabricated and no provider updates were initiated.

Alternative canonical: exact exported URL is https://otttracker.in/discover?view_mode=section_listing&section=recent-ott&sort=ott-release . Both crawler and rendered SPA canonicalize to https://otttracker.in/discover. This is an intentional filter/view duplicate, absent from sitemaps; its base canonical is present. Leave the canonical unchanged. Google's exclusion under this category is expected.

## One confirmed defect; local patch only

There is one separate query-robots policy inconsistency, reproduced on the exported Discover variation and ordinary filter navigation. The SPA has an established rule that any query variation receives noindex,follow. Public Nginx forwards only path=$uri into /_render, dropping the query, so Googlebot and InspectionTool receive index,follow for the same variation. This is not proof that the correct alternative-canonical classification itself is a defect, or the cause of any historical Google exclusion.

The pending patch forwards original arguments in X-OTT-Original-Query and changes only the emitted robots tag for query variations to noindex,follow. Clean paths still receive their existing directives; excluded people retain noindex. Canonicals and visible page information are unchanged. Direct renderer requests with actual query arguments follow the same policy. The header is overwritten by Nginx rather than trusting an inbound client's value.

Source changes are limited to app/api/v1/render.py, frontend/nginx.conf and tests/test_crawler_rendering.py. Exact diff: ops/seo-complete-20261008/pending-release.patch. Pre-change backups and SHA256 manifest are retained. The candidate images derive from the current deployed images, avoiding unrelated dirty-tree contents; prior SEO and InspectionTool fixes and all SPA assets remain intact. Production still serves the previous versions, confirmed by image IDs and runtime file hashes.

Additional observation: homepage and Discover crawler HTML remain brief generic descriptions without detail-page listing links, unlike the populated SPA. This is a discoverability/content limitation, not proof that any exported page is orphaned or the cause of Google's indexing decisions. Existing detail relationship links and sitemap access work. No catalogue-wide orphan determination was made from the exported-page subgraph.

## Regression and safety evidence

- Before patch: 75 SEO, crawler, public-safety/dedup, search, Deep Search and security tests passed locally and against the deployed API image.
- Candidate: 82 tests passed with explicit isolated SQLite settings locally and in the candidate image; 44 targeted SEO/crawler checks passed again after narrowing the tag replacement to one exact robots meta tag.
- Five existing v1 home/discover/search/person/auth tests passed.
- 56 frontend tests passed across Public.test.jsx, DeepSearch.test.jsx and App.test.jsx.
- Candidate and running Nginx syntax validation passed. Prepared Compose configuration validation passed. Scoped diff whitespace check passed.

An initial local candidate run without explicit test environment settings had 15 SQLite search-fixture setup errors; standalone search tests and the explicit isolated full run passed. This was not reproduced in the isolated production-dependency candidate. Existing deprecation warnings remain. Browser tests were representative, not JavaScript rendering of all 1,249 examples. UI checks verified the three soft-404 bodies, a local Sororidad search result, Deep Search navigation, desktop Discover Drama filtering (result count updated), homepage content/navigation and correct SPA metadata. At 390x844, the soft-404 detail pages had no horizontal overflow; viewport override was reset. No import, submission or provider enrichment action was performed.

Anonymous public-route checks returned 401 for actual admin movie API; crawler admin/account routes returned 404, as did missing movie/article paths. Existing regression tests cover restricted visibility and authorization. An arbitrary absent admin/import route returning 404 is recorded as route absence, not sufficient proof of authorization by itself. No production private data was accessed in these HTTP checks.

Repository: codex/otttracker-production-domain at aa13a7c57ac6a12cb4c4b8bb0d9ea2c782cbc6c1. After fetching tracking references, branch is 49 commits ahead and 45 behind upstream. Extensive unrelated tracked/untracked changes were preserved. No merge, reset, commit or push. No applicable AGENTS.md was found in the relevant directories/ancestors. Existing October 8 investigation/release/rollback records were reviewed.

Compose project indian-ott-tracker, network indian_ott_network, original database volume indian-ott-tracker_ott_postgres_data and migration-free uvicorn command were validated. Existing runtime environment, user/read-only configuration, ports and media/private uploads are preserved by prepared release guards. Services remain healthy; tunnel is running without a Docker healthcheck. API/Nginx/tunnel logs since the audit began at 14:21 UTC contained no matching errors or 5xx. Account-side Cloudflare edge logs and authenticated Google inspection are unavailable.

## Approval-only release and rollback

Current API: otttracker-seo-inspection-api:20261008, sha256:6bb2cdd902de8a7238f8658fc337af463c8ea5555db6b64789d08b9f6d438e56.

Current frontend: otttracker-seo-inspection-frontend:20261008, sha256:7e0bfa57f3634b2b844059ff9e81bd2dc33a5bd7810a69e93398549ef4a6bef8.

Undeployed candidate API: otttracker-seo-query-api:20261008, sha256:338d1f62472f1568d0554b0a53b6a2a453b8923f0019ba683d90313bf67c53fb.

Undeployed candidate frontend: otttracker-seo-query-frontend:20261008, sha256:9fb8b80426f8892ee8ddf69f808f14106a217d42769db698de8f13abefa49e73.

Task 7 of the user's pasted request requires approval before deployment. No new deployment was performed. The prepared script uses the established pinned-image override chain and guards and will recreate API/frontend only after approval. Main risk is temporary origin unavailability during this single-instance recreation, as observed in prior releases. The intentional query noindex policy becomes consistent for crawlers; clean URLs and indexability thresholds do not change. Revalidate guards immediately before any approved release and verify public query/base/person directives, all-service health and logs afterward.

After explicit approval, deployment command from the project directory would be:

```powershell
& .\ops\seo-complete-20261008\release.ps1 -Phase Deploy
```

If that approved deployment fails, restore the exact current inspection release and local source backups:

```powershell
& .\ops\seo-complete-20261008\release.ps1 -Phase Rollback
& .\ops\seo-complete-20261008\restore-files.ps1
docker exec indian-ott-tracker-frontend-1 nginx -t
```

Source restore refuses to overwrite later edits; five other containers and original volumes remain protected. The release script attempts image rollback if Compose startup fails. No rollback traffic switch was performed merely to test it.

## Remaining Google actions and unresolved scope

No current transport/canonical/accidental-noindex defect remains unexplained among exported detail URLs. The one query policy defect has a verified local candidate but is still live until approved. The three soft-404 classifications remain unresolved; the 245 crawled-but-not-indexed indexing decisions and 792 historical noindex labels require Google-side evidence rather than further blind code changes. The 1,398 unexported noindex examples cannot be assessed here.

Noindex: preserve 208 intentional exclusions, including 506277. Do not request blanket validation to eliminate this category. Use Live URL Inspection on the 792 currently eligible examples to check current Google-observed robots and rendering.

Crawled, not indexed: prioritize the 82 missing-description examples from the existing content-review list and inspect Google's selected canonical/rendered body. Missing descriptions are content limitations, not automatically code bugs. Only use configured providers through the established protected update process if verified content is available and enrichment is separately authorized. Do not resubmit everything or promise indexing.

Soft 404: not ready for category-wide Validate Fix. Inspect all three live Google-rendered bodies and review real source content before claiming resolution.

Alternative canonical: expected behavior, no corrective validation is needed for the canonical. Reinspect the exact variation and /discover after any approved query-policy release to verify Google sees the intended directives; do not request indexing of the duplicate variation.

No claim is made that Google has indexed a page. User-agent requests originate from this host and do not replace Google's Live URL Inspection or verified-IP fetching.
