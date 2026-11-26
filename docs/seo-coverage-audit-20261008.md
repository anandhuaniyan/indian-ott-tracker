# Search Console example URL investigation — 8 October 2026

Completed at approximately 17:08 Singapore time, continuing the deployed `20261008` SEO release. Read-only investigation; no new production code/data changes, release, migration or validation submission.

## Export scope and all 35 results

Both supplied ZIPs were extracted separately under `ops/seo-coverage-20261008`. Metadata.csv identifies `Server error (5xx)` and `Soft 404`, both covering `All known pages`. Table.csv contains exactly 32 movie URLs last crawled 2026-09-21 and three soft 404 URLs with the supplied October crawl dates. Chart.csv was also read; its dates end on October 4 and do not describe today's checks. Export content was treated as evidence, not instructions.

Complete per-URL fields are in [all-35-urls.csv](../ops/seo-coverage-20261008/all-35-urls.csv). [report.html](../ops/seo-coverage-20261008/report.html) provides a filterable view, including actual crawler bodies for the soft 404s. [final-results.json](../ops/seo-coverage-20261008/final-results.json) retains HTTP details, Cloudflare rays, visible-body text, public API payloads, actual browser observations and assessments. Original responses are retained in `responses/`.

Every one of the 35 exported URLs was checked through `https://otttracker.in` using a normal browser UA and Googlebot UA, followed by actual JavaScript browser rendering. All 70 page HTTP requests and all 35 underlying public API requests returned 200. Final URLs matched the requested URL without redirects. Rendered browser and Googlebot titles matched each record; canonicals were the exact exported HTTPS URL. All robots directives were `index,follow`, with no X-Robots-Tag. No Cloudflare challenges, maintenance pages or unexpected redirects were observed.

Normal-UA initial HTML remains the existing SPA shell with a generic initial title and no canonical; all 35 route-specific titles/canonicals were verified after JavaScript rendering. This distinction is recorded explicitly rather than treating the shell as the final browser page.

## Server error (5xx): all 32

All 32 return 200 in both HTTP checks and have existing FULL/public movie records. Googlebot receives their actual synopses and release/runtime/cast/director facts. Actual browser pages render populated movie details. No present-day 5xx, placeholder-only body, record mismatch, unexpected canonical, visibility defect or edge interference was reproduced for any exported server-error URL.

The September 21 errors remain historical observations. The current request results do not identify their past cause. There is no evidence attributing the September failures to the October 8 SEO release, which occurred later.

**Validate Fix assessment: ready to request validation for these 32 exported examples based on the current HTTP/content checks.** Historical root cause remains unknown; this is not a guarantee that Google will validate successfully or index the URLs, nor an audit of unexported examples.

## Three soft 404s

- `/movies/43304`, crawled October 4: **Sororidad**, public FULL record, TMDB ID 1639351. Both agents and public API return 200; correct title/canonical and index,follow. No synopsis, runtime or director. Crawler body contains the film title, generic fallback description, release date 2026-02-20 and Miguel Romero as cast. The browser additionally displays Spanish, Spain, Cine Alcarria, artwork and a Mexico release entry. The page identifies a real film, but its descriptive content remains limited. Soft 404 resolution is not established.
- `/movies/43004`, crawled October 3: **Error 404: Futuro no encontrado**, public FULL record, TMDB ID 1640155. This is the actual stored film title, not a generated application error message. Both agents/public API return 200 with correct canonical and index,follow. Crawler includes release date 2026-02-19, seven cast names and director Pablo Buzón Lunar. Browser displays corresponding film data and artwork. No synopsis or meaningful runtime. Do not infer that the title caused Google's classification; no historical rendering evidence establishes that. The current content is identifiable but descriptive completeness and Google's soft 404 reassessment remain unverified.
- `/people/610600`, crawled October 1: **郭峻明**, person record with TMDB ID 581859. Both agents/public API return 200 with correct canonical and index,follow. No biography, profile, birthday, birthplace or IMDb identity. One public Writer credit links to `/movies/42213`, **See the happiness of 0.04** (2011). The browser displays Writing/Writer and the filmography. The crawler displays the name, fallback description and working movie link. Existing policy intentionally accepts one significant writing credit, so the person's indexability is correct under that policy. It was not changed to noindex merely to remove an export example. Current descriptive content is still limited.

**Validate Fix assessment: NOT ready for the Soft 404 category.** A 200 and real record alone do not prove Google's content classification is fixed. All three require content review; verified source descriptions/biographical information should be added only where available, without inventing data or changing visibility/indexability thresholds. Google's Live URL Inspection rendered HTML would help confirm what Google currently sees. No Search Console live test was available through this session's tools.

These are remaining content/assessment limitations, not confirmed current API/Nginx/Cloudflare failures. No narrow code defect was established that justified another release. The prior release's visible-body improvement is present, but cannot by itself certify the soft 404 category.

## Logs, production records and limitations

Read-only production SQL transaction confirms all 34 exported movie records are FULL/public, and the person exists with the single significant Writer credit. Snapshot: `db-snapshot.json`. The deployed API/frontend image IDs still match the successful SEO release and both are healthy. Five protected service identities are unchanged.

346 matching Nginx lines were captured during the investigation, with no 5xx. The current observation window had zero matching API traceback/error/5xx, Nginx error/emergency/5xx or tunnel error lines. Browser console capture returned no errors/warnings. Log snapshots and matching requests are retained in the release audit directory; they include normal public client/IP log data and should be treated as operational evidence.

Current API and Nginx container logs start October 8 after recreation for the SEO release. Tunnel logs start October 4 Singapore time (October 3 16:15 UTC). They cannot establish what happened to these requests on September 21; tunnel logs also lack historical per-URL edge traffic. There is no Cloudflare edge/account log connector or historical Google-rendered HTML available in this session. No claim is made that historical logs were checked when they were unavailable.

Googlebot UA requests verify UA-based serving through the real public route. They do not originate from Google's verified crawler IPs and do not constitute Google's own Live URL Inspection or validation. Sparse source records and one-time success must not be represented as guarantees of indexing.

Google's guidance distinguishes successful transport from indexing/content assessment: [HTTP status codes and soft 404s](https://developers.google.com/crawling/docs/troubleshooting/http-status-codes). Validation should follow correction of all relevant instances: [Page indexing report](https://support.google.com/webmasters/answer/7440203?hl=en-GB).
