# TV Series Phase 4 — data-source licensing review

24 October 2026, Asia/Singapore. **Synthetic local development is authorized. Live TMDB ingestion, TMDB/JustWatch availability collection, artwork downloads and new schedules remain disabled pending verified applicable permissions. No commercial approval is established.** This is an evidence review, not legal advice or a finding that private agreements cannot exist.

## Verified authorization and search scope

The owner explicitly confirmed during Phase 4 that no TMDB commercial approval or JustWatch permission document has independently been confirmed, and authorized continued fixture-based development only. Synthetic fixtures are generated locally; no new third-party artwork asset was downloaded. The browser reuses the previously qualified Phase 3 build and blocks remote image/font requests.

Searches covered existing Markdown/text documentation in `docs/` and `ops/`, repository README references, and the TMDB/series configuration and implementation references. Search results contain document paths only in `ops/tv-series-phase4-20261024/licensing-search.json`. No environment-file values, API keys, tokens, private contracts or production configuration were copied into that evidence. Private files outside this scope were not inspected. A filename or keyword search cannot establish absence of an agreement held elsewhere.

## Exact existing non-secret evidence paths

- `docs/journey-final-readiness/CONTENT-LICENSING-REVIEW.md`: explicitly UNQUALIFIED; no supplied agreement establishes commercial data/artwork clearance. Distinguishes source labels/public URLs from permission and calls for a rights register. **An unresolved review, not a grant.**
- `docs/journey-application-readiness-20261023.md`: open owner decisions for commercial posters/backdrops/stills, TMDB data/images/attribution and other metadata. **No signed approval.**
- `docs/journey-privacy-ga4-qualification-20261023.md`: source-page attribution does not prove commercial redistribution rights; provider, image and caching permissions remain for human review.
- `docs/tv-series-expansion/ARCHITECTURE.md`: TMDB proposed as the initial metadata source subject to permitted use; JustWatch attribution and source scope are required. Anime-source licensing is separately unresolved.
- `docs/tv-series-expansion/IMPLEMENTATION-ROADMAP.md`: confirms source permissions are prerequisites to real import/publication, not something conferred by the architecture.
- `docs/OTT_RESEARCH.md`: existing movie-source technical behavior and requirements to verify provider commercial use, quotas, attribution, caching and retention before enablement. **Technical operating policy, not a license.**
- `docs/ADMIN.md`: configured-provider/health reporting and licensed-use prerequisites. **Configuration capability, not approval.**
- `docs/poster-recovery-first-batch-20261016.md`: historical identity/URL/HTTP/image validation and stopped operational work. Its operational approval/readiness terminology does not establish a rights-holder commercial grant for new TV imports.
- `app/config/settings.py`: technical credential settings and new OFF-by-default series flags/rights-reference fields. Credential presence was checked as a boolean only. **An API key proves technical access only.**
- `app/services/tmdb/client.py`: credential-safe transport, retries and source request handling. It does not grant or validate licenses.
- `app/services/series_ingestion.py`, `series_jobs.py`, `series_metadata.py`: explicit source-rights reference admission and separate availability admission. A reference string is an operator assertion; application code cannot certify a legal agreement.

Other matching historical operational reports are listed in `licensing-search.json`; search hits and workstream hold permissions are not treated as TMDB/JustWatch grants. No existing movie source, record or job was changed by this review.

## Official source requirements checked

The [TMDB FAQ](https://developer.themoviedb.org/docs/faq) distinguishes permitted noncommercial developer use from commercial licensing and specifies attribution/logo/non-endorsement presentation. OTTTracker's eventual revenue use must be assessed against its applicable agreement. API data access does not independently resolve every artwork owner's rights.

The [TMDB series watch-provider documentation](https://developer.themoviedb.org/reference/tv-series-watch-providers) describes country-specific provider results through its JustWatch partnership, supplied TMDB links and required JustWatch attribution. It does not establish that this owner has completed all applicable usage, commercial, retention or artwork permissions. Do not assume a separately signed JustWatch agreement is universally required or that attribution alone settles the applicable contractual scope; obtain source-specific confirmation.

The [season provider endpoint](https://developer.themoviedb.org/reference/tv-season-watch-providers) is separate scope. The [rate-limit guidance](https://developer.themoviedb.org/docs/rate-limiting) requires respectful request behavior and handling 429; rate admission is a technical safeguard, not permission.

Official reference checks were documentation reads only. No credentialed TMDB TV API call, JustWatch collection, image download or bulk import was made. A direct documentation-schema fetch returned 403; no attempt was made to bypass it or treat that fetch as permission evidence.

## Evidence still required

1. A dated, non-secret rights-register reference identifying the contracting operator, source/agreement/version, permitted development and commercial use, territories, expiry and evidence custodian. Keep confidential agreements outside public artifacts.
2. Explicit scope for TV metadata, synopses, cast/crew, external identifiers, storage/caching, correction and redistribution; do not assume a movie integration's technical capability covers TV.
3. Artwork scope for posters, backdrops, episode stills, transformations, hotlinking versus download/hosting, caching and advertising use. API access and a working URL are insufficient evidence.
4. Applicable TMDB/JustWatch provider-feed permission, country/season coverage, retention/cache terms, required attribution and supplied-link handling.
5. Review of the actual TMDB approved-logo/non-endorsement and JustWatch presentation before public exposure. No new logo or purported approval was invented in this task.
6. Any later anime-specific source/crosswalk permission. No AniList, IMDb dataset or other additional-source importer is introduced here.

## Restrictions and next step

Keep `SERIES_INGESTION_ENABLED`, `SERIES_SCHEDULES_ENABLED` and `SERIES_AVAILABILITY_ENABLED` false in real-source environments; rights-reference settings remain empty by default. Public/account series flags also default false. Fixture tests explicitly enable only their isolated process. The adapter never downloads media files.

**GO: synthetic isolated implementation, tests and review. NO-GO: live source ingestion, real availability collection, artwork downloads, automated source jobs or publication on the present licensing evidence.** The next rights action is to supply and review the applicable non-secret evidence reference. It does not authorize production execution or change any existing movie behavior or release hold.
