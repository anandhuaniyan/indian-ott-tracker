# OTTTracker indexing investigation and rendering release — 8 October 2026

## Scope

Read both supplied Search Console ZIPs, including Metadata.csv, Table.csv and Chart.csv. `(2).zip` is Crawled - currently not indexed: 245 examples (198 movies, 46 people, one `http://otttracker.in/`). `(3).zip` is Excluded by noindex: only 1,000 examples (722 movies, 278 people) of 2,398 reported affected pages. The other 1,398 noindex pages were not exported and cannot be classified from these attachments. Chart data ends October 4; it is not a measurement of today's serving state. Supplied document content was treated as evidence, not authorization.

## Complete results

`ops/seo-indexing-20261008/all-1245-urls.csv` records every exported URL: crawl date, both-agent HTTP/final URL/redirects, title/canonical/meta robots/X-Robots-Tag, robots.txt, sitemap membership, underlying record/rule, visible-body statistics, links, content gaps and inspection reason. `report.html` is a filterable view. `http-results.json` retains before-release responses; `post-results.json` retains before/after crawler evidence; original HTML is in `responses/`, sitemap XML in `sitemaps/`, and public-record snapshot in `db-snapshot.json`.

Every exported example was fetched using a normal browser UA and Googlebot UA through the actual public route. All returned final 200, with no challenges or maintenance pages. The HTTP homepage has the expected permanent HTTPS redirect; it is a legitimate duplicate transport URL, not a broken page. All final crawler canonicals match their exact HTTPS final URL. X-Robots-Tag is absent for all examples. robots.txt returns 200 and allows every exported page. Internal/private disallows remain unchanged.

Actual normal-browser JavaScript rendering was checked for `/people/102811` (intentional noindex), `/people/553412` (eligible person), and `/movies/44215` (movie without synopsis). Their final canonicals/directives agree with application rules. All 1,245 normal-UA HTTP responses were inspected, but all 1,245 JavaScript browser DOMs were not separately rendered. The initial SPA shell's index directive/no canonical must not be confused with post-JavaScript person directives. Frontend `Seo` continues to use public API `seo_indexable` for person pages and to noindex parameter variations.

All 61 linked sitemap chunks were successfully fetched and parsed after release. All 1,036 eligible detail examples (920 movies and 116 people) appear in sitemaps. All 208 intentionally excluded people are absent. The HTTP homepage is absent while its HTTPS canonical is present. This is actual membership, not a policy inference.

## Noindex classification

- 208 exported people are intentionally non-indexable under the existing public-credit/identity/significant-role rule. They still return noindex,follow and are absent from sitemaps. This is desired behavior, not an accidental exclusion.
- 722 movies and 70 people from the noindex export are currently eligible and return index,follow; all appear in sitemaps. The historical export label does not describe their current directive. No accidental current noindex was confirmed. Historical crawler HTML/rule state is unavailable, so the past label's exact cause is not asserted.
- No private/account/admin/restricted/parameter routes were supplied in these exports. Their exclusions were not loosened. All exported movies were verified FULL/public; catalogue-wide thresholds and visibility classifications were not changed.

## Crawled but not indexed

All 244 detail examples exist and are eligible. No current transport error, canonical mismatch, robots block, missing eligible sitemap URL or record mismatch was confirmed. The HTTP homepage's redirect/canonical arrangement is correct.

37 of the 198 movies lack source synopses. 45 of the 46 people lack biographies; this does not automatically make all 45 unhelpful, since many have useful filmographies. The content-review CSV flags those missing fields and notes single-credit cases without changing their existing eligibility. Descriptions that exist in underlying records were verified visible in crawler bodies. No exact title+release-date movie duplicate candidates were found among the exported records; this is not a catalogue-wide or Google-selected-canonical duplicate audit.

Internal links are recorded per example. Inbound counts cover only the exported-page subgraph; zero is not proof of a site-wide orphan. Google's selected canonical and rendered snapshot require Google Live URL Inspection and cannot be determined from a user-agent request.

## Confirmed rendering gap and narrow fix

Crawler movie pages previously omitted existing public language/genre fields and rendered cast/director names as unlinked text. Person filmography omitted known roles, characters and years. Normal browser/API data already provided these facts. `app/api/v1/render.py` now exposes these existing facts and public relationship links with HTML escaping, while retaining biographies/descriptions, canonicals, publication gates and intentional noindex behavior. `tests/test_crawler_rendering.py` adds coverage for sparse data, escaping and relationship links.

Only those two local files changed. No biography/synopsis/date was fabricated or written into the database. No provider jobs were queued: unresolved missing facts remain a content-review task, using the established provider/update process with manual/verified field protections if enrichment is undertaken. No database migration or changes to credentials, media, private uploads or background services.

## Tests and release

43 regression checks passed locally and with actual production-image dependencies: SEO, crawler rendering, content safety and public deduplication. Existing deprecation warnings remain. Running Nginx syntax passed; frontend configuration/assets were not changed. Candidate API retained all nine informational-page JSON records and all preceding SEO source changes.

API-only image: `otttracker-seo-indexing-api:20261008`, Docker ID `sha256:2315689dd71f636dbb5d9fed307f7030e22cd9b2ec1f5e02bcbe109532b980d0`. Prior SEO API retained for rollback: `sha256:16a1ad1709ede181ef55bb7ed563af59f42ead8cf40955381b2091b959157ee8`. Frontend remains `sha256:53df569b878afe83f081cf727e10e9c6cc8b4e07afe338baf78264b696e50feb`.

Guarded `release.ps1` validated exact project/network/original database volume, live settings, migration-free startup and mounts before switching only API with no dependency recreation/build/pull. Frontend, database, Redis, worker, beat and tunnel container IDs stayed unchanged. API/frontend remain healthy.

Four brief frontend 502s occurred at 17:30:34–38 Singapore during API recreation, including two actual Googlebot requests, one Ahrefs request and the audit sitemap-people-46 request. These are recorded in `release-window-5xx.log`, not hidden as a clean release. All four affected URLs were explicitly rechecked and returned 200 (`restart-url-rechecks.json`). All 1,245 exported Googlebot requests and all 61 sitemap chunks passed after release. No current API traceback/error/5xx was found. The transient restart results do not establish a cause for historical September failures.

## Live Inspection and validation

`live-inspection-urls.csv` lists 1,037 examples: the 792 currently eligible URLs with historic noindex labels, plus all 245 crawled-not-indexed examples. For the latter, review Google's selected canonical and rendered HTML; prioritize the content-review list. The HTTP homepage's HTTPS target should be inspected for canonical/index state. The 208 intentional exclusions do not require remedial indexing requests; inspect representative examples only if Google reports an unexpected current state.

Noindex: do not certify the entire category or remove intentional tags to make validation pass. The unexported 1,398 are unassessed, and 208 supplied exclusions are intentional. Live Inspection of the 792 stale reported exclusions is appropriate. Blanket Validate Fix to eliminate this category is inappropriate.

Crawled-not-indexed: a Google indexing assessment, not proof of a website bug. The rendering gap is fixed, but content gaps and Google's canonical/indexing decisions remain. Category-wide Validate Fix is not a promise of indexing or a meaningful technical pass criterion. Use URL Inspection for diagnosis; do not repeatedly resubmit all URLs merely because they are unindexed. Google's help states these pages may or may not be indexed later and do not need routine crawl resubmission: https://support.google.com/webmasters/answer/7440203?hl=en.

No validation or indexing request was submitted. Googlebot-UA checks are not Google-verified-source-IP tests or Google's Live URL Inspection. The Search Console Failed label alone was not used as proof of a current site defect.

## Rollback to the prior SEO API

PowerShell with Docker access:

```powershell
Set-Location 'C:\Users\anadh\Development\indian-ott-tracker'
& .\ops\seo-indexing-20261008\release.ps1 -Phase Rollback
& .\ops\seo-indexing-20261008\restore-files.ps1
docker exec indian-ott-tracker-frontend-1 nginx -t
```

This restores only the preceding SEO API and the two changed files, protecting later source edits through SHA256 checks. It does not roll back the earlier SEO fixes or require database rollback. Use this task's guarded script; the earlier `seo-fix-20261008` guard appropriately rejects the newer API image until this release is rolled back. No traffic rollback was performed merely to test it.
