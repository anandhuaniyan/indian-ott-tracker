# Texla investigation and repair preparation — 17 October 2026

## Decision and production boundary

**CONFIRMED: Texla already exists. Keep local movie ID `47999`, TMDB `1642924`, IMDb `tt40240465`. Do not import another movie.** This is primarily incomplete database metadata exposed by correct language filtering, together with discovery/enrichment coverage weaknesses. It is not evidence of a broken title index or popularity ranking.

**Status: investigation complete; repair and code proposal await approval. No production repair, import, database write, task invocation, migration, deployment, restart, image replacement, configuration change or media download was performed.** Reader's Corner, Games, Instagram, Dream Cast and newer homepage functionality were not changed. Earlier homepage candidates are not deployment inputs.

Evidence is in `ops/texla-investigation-20261017/`. PostgreSQL reads used repeatable-read, READ ONLY transactions with a 30-second statement timeout, followed by rollback. Official TMDB requests fetched JSON metadata only. Docker operations were inspect, bounded logs and execution of disposable read-only inspection processes.

## Production observations and provenance

Database `ott_tracker`; Alembic revision `c13a2026dream` (a migration revision, not a PostgreSQL schema name). Initial database observation: `2026-10-17T06:16:03Z`; search/history observation: `06:17:52Z`. Exact final observation timestamp is in `final-observations.json`.

Observed application images:

- API: `sha256:168e63d6de2c9a927c5ce66610ed2202acc9f5e64fa64bf58c9615588d534562`
- Frontend: `sha256:78b0b27e04e9da08c36f5cc3654a7f95e240d2ddaf9e744a42974c50372031f0`
- Worker: `sha256:34261293c09a0d3c3fc0377843928e1399b3d053fae668b769c314600d80c5f0`
- Beat: `sha256:662f023d5bf5f04dc2625b8900d1411f7c1f973a06ef7c3f7beccd3109f76192`

Local HEAD is `aa13a7c57ac6a12cb4c4b8bb0d9ea2c782cbc6c1`. **UNKNOWN:** exact Git provenance of production images. Seventeen inspected source files read from the current API container match workspace text; that does not establish a clean working tree or the provenance of the whole release. The workspace contains substantial pre-existing changes. No existing application source was edited for this investigation.

`runtime-before.json` and `runtime-after.json` are equal across all eight observed containers, including IDs, images, starts, restart counts and hashes of configuration/mount/network inspection data. All are running; configured health checks report healthy. No service in the observation set restarted. Fingerprints contain no exported environment secrets.

Final closure check at `2026-10-17T06:26:29Z` reconfirmed identical runtime identities/configuration fingerprints, unchanged Texla row since the final database observation, and unchanged inspected application source. Evidence: `closure-check.json`. This is a targeted preservation check, not a claim that unrelated normal production activity stopped.

Deployed frontend bundles were also read directly, without executing the page: `Public-DIGc1Jhs.js` references `/api/v1/search`, `/api/v1/discover` and `/api/v1/deep-search/movies`; `DeepSearch-D-J9mKup.js` references the live movie/person routes. Bundle SHA-256 values are recorded in `frontend-bundle-audit.json`.

## Database identity and history

**CONFIRMED:** exact, case-insensitive and normalized searches identify one Texla record:

- `id=47999`, `title=Texla`, `tmdb_id=1642924`, created `2026-10-14T13:50:03.611634Z`.
- `original_title`, `original_language`, release/theatrical dates, status, runtime, poster/backdrop, popularity and vote fields are NULL.
- Public visibility is `FULL`; safety classification is SAFE. It is not hidden by a safety restriction.
- The stored overview is the unsupported placeholder **“Texla is upcoming to streaming platforms.”** This is not verified OTT evidence and must not be republished as a researched synopsis.
- No credits, image records, release-date records, external IDs, ratings or OTT-availability rows are attached to 47999 in the audited tables.
- No matching alternative-title record, IMDb mapping, competing TMDB identity or duplicate Texla was found. Related-title/Tamil/transliteration searches and a cast/director-connected catalogue search were checked. Fuzzy “Tesla” records 20778 and 25330 refer to different TMDB identities and are not merge candidates.
- Correct local people already include Aishwarya Rajinikanth 36377/TMDB1097386, Jai Sampath 18669/TMDB580621, Suraj Venjaramoodu 3325/TMDB930731 and Yuvan Shankar Raja 2323/TMDB223157. Texla has no links to these people.

No Texla discovery-candidate history, request, research run or matching administrator audit entry was found. Open data-health issues dated October 16 identify missing language, artwork, genre, credits, IMDb and release information. There is no Texla `TMDB_NOT_FOUND` or metadata retry-pending issue. **UNKNOWN:** which historical code, operator or import created the stub. Absence of retained history is not proof that no previous attempt occurred.

## Search audit, endpoints and results

Normal UI uses `/api/v1/search?q=...&language=...&language_region=...&page=...`, handled by `app/api/v1/public.py::global_search`. Catalogue browsing uses `/api/v1/discover`; `_apply_filters` supports year filtering there. The normal search endpoint has no year argument, and its UI request does not forward a year.

Deep Search and the “Live movie candidates” fallback use the same live service, not independent indexes:

- `/api/v1/deep-search/movies?q=Texla&page=1[&language=ta][&year=2026]`
- `/api/v1/deep-search/find?external_id=tt40240465`
- `/api/v1/deep-search/movies/1642924` for live TMDB details.
- `/api/v1/movies/47999/detail` and `/movies/47999` use **local** identity.

Frontend implementations are `frontend/src/pages/Public.jsx::Discover/MissingMovieCandidates` and `frontend/src/pages/DeepSearch.jsx`; backend route/service implementations are `app/api/v1/deep_search.py` and `app/services/deep_search.py`.

**CONFIRMED results from the current production handler code against real read-only PostgreSQL:**

- English exact `Texla`, lowercase, surrounding whitespace, prefix `Texl` and typo `Texlla`: one result, local47999.
- `Texla` with Tamil `ta`: zero. Indian-language region: zero.
- Tamil `டெக்ஸ்லா`: does not find Texla; a fuzzy result is unrelated local5452. The stored original title/aliases are absent.
- IMDb string in normal title search: zero. Normal title search is not the IMDb lookup interface; use `/deep-search/find`.
- Catalogue helper with title Texla and release year2026 or2027: zero, consistent with its unknown date.
- Deep service using genuine captured provider responses: Texla with all languages or Tamil returns TMDB1642924, `in_library=true`, `local_movie_id=47999`. IMDb lookup returns the same identity.

**CONFIRMED direct official TMDB GET results:** English exact, prefix and Tamil title return1642924; English typo `Texlla` returns zero; `query=Texla&year=2026` returns zero. These are different upstream matching semantics from local PostgreSQL fuzzy search. The service cannot manufacture a dated result that TMDB excludes.

Redis GET/TTL found no existing Deep Search cache for exact Texla or the year2026 variant at inspection (`TTL=-2`). Local filtering consults `Movie.original_language`; NULL cannot match Tamil or Indian codes. Missing original-title metadata explains the Tamil-title failure. Exact-title success rules out title ranking/indexing as the cause of the verified English-filtered failure. **UNKNOWN:** the user's exact prior filter state and any earlier browser/cache state.

### Verification limits and HTTP side effects

**Production HTTP/browser searches were deliberately not issued:** these GET routes write Redis rate counters, and Deep Search fills Redis caches. That would violate the strict read-only boundary. Instead, disposable inspection processes executed the current normal handler with only its rate limiter replaced in that child, and the live service with a no-write cache and captured official TMDB payloads. Real PostgreSQL connections enforced READ ONLY. The running API process was not patched. This verifies data/query/service behavior, **not** public HTTP transport, browser rendering or current browser cache behavior.

Retained API logs contain three `GET /api/v1/movies/1642924/detail` 404 responses: an external ID was supplied to a local-ID route. The inspected frontend local links use `local_movie_id` correctly; there is no evidence establishing which client created the incorrect URLs. Do not “fix” this by treating both ID namespaces as interchangeable. Bounded last72h/last25,000-line logs contain no established Texla enrichment failure; a worker substring match is an unrelated task, not evidence of a Texla repair. Client addresses are redacted in saved evidence. No full movie page or Dream Cast endpoint was opened.

## External identity and verified metadata

**CONFIRMED provider identity:** official TMDB `/movie/1642924`, `/search/movie` and `/find/tt40240465?external_source=imdb_id` agree. [TMDB movie record](https://www.themoviedb.org/movie/1642924) and [IMDb title](https://www.imdb.com/title/tt40240465/) identify Texla. Full TMDB JSON is saved in `tmdb-detail.json`; IDs were verified by relationships and credits, not by an image URL returning200. IMDb direct page fetch returned403; indexed IMDb results corroborate director/writer and principal cast, with that freshness/access limitation.

- **CONFIRMED:** English title Texla; original Tamil `டெக்ஸ்லா`; original language Tamil/`ta`; production country India/IN; TMDB genre Drama.
- **CONFIRMED:** director/writer Aishwarya Rajinikanth; principal cast Suraj Venjaramoodu and Jai (TMDB Jai Sampath); music Yuvan Shankar Raja; producer Kannan Ravi, co-producer Deepak Ravi; production company Kannan Ravi Groups/TMDB276260.
- TMDB lists six cast credits: Suraj, Jai, Sai Vignesh, Master Keshav, Anandaraj and George Mariyan. Fifteen crew credits, including two separate Aishwarya director/writer jobs, are captured verbatim for review. **Provider-confirmed, not independently corroborated in full:** all secondary credits. Do not assume a short external cast list is exhaustive.
- **CONFIRMED as provider state:** `In Production`, not Released. IMDbPro's indexed filming status and announcement/launch coverage support an unreleased production, but neither proves the exact current shooting stage.
- **UNKNOWN:** established theatrical date/year, runtime, full synopsis, OTT provider/date and IMDb rating. TMDB date/synopsis are blank, runtime0, vote_count0 and vote_average0. These zeros must not be published as a verified runtime or rating. “2026” is an investigation lead/announcement year, not a verified release year.
- **CONFLICTING secondary release claims:** Filmibeat's [main page](https://www.filmibeat.com/tamil/movies/texla.html) and [story page](https://www.filmibeat.com/tamil/movies/texla/story.html) have inconsistent date/month indications; they do not establish an official release. Leave dates NULL.
- **LIKELY alias worth manual approval:** working production title KRG09, supported by [announcement coverage](https://www.outlookindia.com/art-entertainment/south-cinema/texla-teaser-out-aishwarya-rajinikanth-returns-with-next-directorial-venture). TMDB currently has no alternative-title entries; do not automatically add transliterations or unrelated “Tesla” aliases.
- **CONFIRMED provider artwork associations:** poster `/wfscqKjmO2HWUSzzHg22ugOPdss.jpg`, backdrop `/gsAcqlqhXg10V2204op3jBiWbJr.jpg`; two posters and five backdrops are listed under this movie. Full source URLs use `https://image.tmdb.org/t/p/original` plus these paths. No image bytes were fetched or restored; visual artwork qualification remains a future approval item.
- **CONFIRMED announcement teaser availability from indexed research:** [U1 Records Tamil title teaser](https://www.youtube.com/watch?v=LON2-4kSMvk). Direct fetch was unavailable in the final check; do not label this a newly verified playable full trailer. TMDB currently returns no videos. Teaser association should receive separate review before insertion.

[Dinamani's March6 report](https://www.dinamani.com/cinema/cinema-news/2026/Mar/06/the-journey-of-texla-begins-aishwarya-rajinikanth-new-film-update) reproduces Kannan Ravi Groups' production announcement and Tamil spelling. [Cinema Express's February27 announcement](https://www.cinemaexpress.com/amp/story/tamil/news/2026/Feb/27/aishwarya-rajinikanths-film-titled-texla) corroborates the maker/composer and planned multilingual release; planned dubbing languages are not a reason to replace original language `ta`. No plot was invented from teaser imagery. IMDb's Family genre is additional provider information, not automatically a TMDB genre mapping.

## Discovery and enrichment root causes

**CONFIRMED current schedules:** `movies.discovery` at08:00/20:00 SGT, weekly discovery Sunday03:30; metadata enrichment every900 seconds; catalogue reconciliation every21,600 seconds. The latter's schedule key says weekly, but its actual interval is six hours. Optional missing-movie reconciliation is disabled (`MOVIE_RECONCILIATION_ENABLED=false`); historical bounded reconciliation evidence exists, which does not mean its ongoing schedule is enabled.

1. `MovieDiscoveryService.run_regular` covers current year through current+2. TMDB `discover_movies_by_language_and_date_range` always supplies `primary_release_date.gte/lte`. Undated upcoming films cannot be expected to enter these date-window pages. Tamil is enabled; its upcoming feed uses minimum votes0 and no watch-region restriction. Popularity/vote thresholds and India OTT availability do not explain Texla's exclusion from this particular feed.
2. `_upcoming_rejection_reason` explicitly permits undated Planned/In Production/Post Production titles if a candidate reaches it. The upstream date-window source, rather than that validator, is the coverage gap. Regular page sampling (configured two pages/year, head page plus rotating continuation) also limits how quickly dated titles are revisited.
3. Normal metadata enrichment selects at most20 ascending movie IDs every15 minutes, plus up to5 eligible retries. Observed cursor20461 is behind Texla47999, with27,506 catalogue rows between that cursor and Texla inclusive. At unchanged throughput this is about1,376 batches/~14.3 days, a rough capacity illustration rather than a completion forecast. Texla is not a failed retry; no evidence says that its enrichment has already succeeded.
4. Existing-title import returns `already_exists` without queuing enrichment. Repeating Add/Import is not a repair. Those admin endpoints audit/commit and must not be probed in this investigation. The general repair workflow is also broader than the narrow approved repair proposed below.
5. `_refresh_existing_upcoming` refreshes title/date/artwork changes, but missing language or original title alone does not trigger rich metadata. This is a reproducible broader weakness for stubs whose artwork is already populated. It is **not independently proven to have caused Texla's original sparse insertion**.
6. Identifier-first dedupe remains essential. Existing date-free reconciliation returns EXISTING for known TMDB IDs, so enabling it alone would not repair47999. The existing bounded date-free/export implementation can discover absent undated films, but requires separately approved qualification and controlled scheduling; do not start a broad sweep here.

Latest regular run113 completed with483 discovered,417 existing,5 imports,0 failures; Tamil43 discovered/40 existing/1 import/0 failures. This is not a global pipeline outage. Six TMDB-linked movies have NULL original language:47996 Beware Boiuna,47997 Maa Vande,47998 David Reddy,47999 Texla,48000 Chakkora Lunar Love Bird,48001 Bouma, created in a tight October14 interval. **LIKELY:** shared sparse-ingestion/enrichment exposure. **UNKNOWN:** original creator/path and whether all six identities/production statuses are correct. Do not bulk-repair them on Texla evidence.

## Proposed narrowly scoped repair: no new movie

**Approval candidate A — minimum Texla repair, not executed.** Refresh identity evidence immediately before execution; abort on changed TMDB/IMDb ownership, non-NULL conflicting fields or any unexpected row. Capture a field-level preimage. Use one explicit transaction and the existing normalization/external-ID duplicate safeguards, without task submission or generic full enrichment.

Exact expected writes under the observed baseline:

1. **One UPDATE of movies47999 only:** fill original_title=`டெக்ஸ்லா`, original_language=`ta`, status=`In Production`, the two approved TMDB artwork path references, popularity from a freshly captured official response. Keep id/TMDB ID/title unchanged. Proposed removal of the unsupported streaming placeholder sets overview=NULL in this same UPDATE; this removal must be included explicitly in approval. Leave release dates, runtime, budget, revenue, vote average/count and all safety/release-classification fields unchanged. Do not insert a made-up synopsis or assign a release year.
2. **One INSERT external_ids:** movie47999/provider`imdb`/external_id`tt40240465`, after a global ownership check and exact duplicate protection. Reuse `MovieMetadataService._upsert_external_ids` rather than weakening identity constraints.
3. **One INSERT movie_ratings:** source`IMDb`, status`pending`, rating=NULL, following that existing helper's `ensure_pending_rating` behavior. It creates lifecycle state, not a score. No provider request, Celery job or global rating refresh is part of this repair. Existing ratings must never be replaced.

Thus the minimum repair is **one existing movie UPDATE and two related INSERTs**, subject to fresh baseline checks. Zero movie INSERTs; zero OTT, user, admin, Dream Cast, request, release-date or filesystem writes. Normal title/alias search is computed from database fields, so no search-index rebuild is needed. A browser reload after any normal frontend GET cache expires should be enough; do not flush Redis broadly.

Art paths are metadata references only. Public cards map TMDB paths to remote artwork URLs; no local recovery/download is authorized. Browser/image identity and delivery testing would require subsequent authorization and a safe direct-image procedure.

**Optional candidate B — richer metadata, separately approve a precise row manifest first:** add Drama/Tamil associations,21 credit associations (six cast/fifteen crew,20 distinct people), one company/country association each and seven image metadata rows. Resolve existing people/genre/company/country IDs with SELECT first; do not update shared people records or overwrite local artwork. New shared-row counts are not yet qualified and are not included in candidate A. Do not blindly call `enrich_movie`: it commits internally, updates shared people, can download media/modify OTT by default and creates a TMDB rating AVAILABLE from numeric0 even with zero votes. TMDB's empty release/alias/video lists authorize no inserts there. KRG09 alias, teaser and additional IMDb-only credits remain separate manual review items.

## Minimal code correction proposal and local tests

No production or workspace application source change was applied. Proposal artifacts:

- `ops/texla-investigation-20261017/proposed_refresh.py`
- `ops/texla-investigation-20261017/proposed-discovery-correction.patch`
- `tests/test_texla_investigation.py`

The proposed replacement for `app/services/movie_discovery.py::_refresh_existing_upcoming` adds missing original language/title as reasons to fetch rich metadata, and rejects a rich payload whose TMDB ID differs from the existing movie. Existing language/adult/video validation, no-OTT/no-artwork-cache options and local movie identity remain intact. It does not relax year filters or pretend NULL-language movies belong to every language. It does not solve the date-window source blind spot by itself.

For broader prevention, separately qualify the existing bounded date-free sources and add a small, identifier-validated priority lane for incomplete *existing* records, with a lock, cooldown, finite request budget and per-ID journal. Keep this separate from new imports; reserve cursor capacity so repairs cannot starve normal ingestion. Do not enable the disabled reconciliation schedule or import from all languages as part of the Texla repair. The current proposal is intentionally limited to the tested refresh trigger/identity guard; the priority lane has not been implemented or tested.

**Final result:108 passed,5 deprecation warnings,9.16 seconds.** Sixteen new focused cases plus existing search/Deep Search/discovery/reconciliation coverage. Final output: `ops/texla-investigation-20261017/pytest-results.txt`.

Execution used local `.venv`, DATABASE_URL=`sqlite://`, REDIS_URL=`redis://127.0.0.1:1/15`, ENVIRONMENT=`test`, plugin autoload disabled, fake provider clients and existing Redis-isolation fixtures. The successful full run required execution outside the sandbox for in-process HTTP tests; initial sandbox attempts stalled and were stopped. An initial focused assertion incorrectly expected no rating lifecycle row and was corrected to match the existing pending-IMDb helper; no application fix was made to satisfy it.

Tested: local exact/case/space/prefix/fuzzy lookup; NULL-language exclusion; targeted scalar/IMDb repair restores English/Tamil queries without changing identity or assigning dates/ratings/OTT; Deep Search in-library matching; undated validator eligibility; date-window request parameters; present refresh-trigger gap; proposed refresh success plus complete-record/no-op, wrong-ID, wrong-language, adult and video guards. Existing suites cover alias relevance, duplicate protections, date-free discovery and ingestion behavior.

Reproduce with the above environment overrides:

```powershell
.venv/Scripts/python.exe -B -m pytest tests/test_texla_investigation.py tests/test_search_relevance.py tests/test_deep_search.py tests/test_movie_discovery.py tests/test_movie_reconciliation.py -q --tb=short
```

These are offline regression tests, not a claim of public browser qualification, production PostgreSQL write testing or a deployed correction. Proposed patch compatibility with a freshly reconciled full release remains a deployment gate.

## Approval, execution verification and rollback plan

1. Obtain separate approval for candidate A's exact fields and pending-rating insert, including removal of the unsupported overview. No new movie import is requested. Candidate B, any artwork download, teaser insertion, other five stubs, queue/schedule changes and code deployment require separate scope approval.
2. Freshly verify observed Compose/container/image/network/mount/database baseline and provenance; stop on competing changes. Take a small protected preimage of47999 and affected related keys. Require the exact observed identity, NULL target fields and zero conflicting IMDb ownership before writing.
3. Apply the approved narrowly scoped transaction; assert row counts and ID invariants before COMMIT. On a precommit failure ROLLBACK. Do not invoke the generic admin import, repair workflow or full-page Dream Cast rendering as a shortcut.
4. Verify SQL results; repeat unfiltered/Tamil/Indian/original-title search in a controlled way. Public HTTP/browser execution must explicitly permit incidental rate-counter/cache writes. Keep year2026 search empty until a release date is actually verified; keep IMDb score unavailable/pending. Test correct `/movies/47999` link namespace. Avoid full detail-page Dream Cast side effects unless separately isolated/authorized.
5. For any later code deployment, apply only the approved patch to a reconciled current-release worktree, preserve newer features, rerun these suites and qualify browser behavior; capture exact current and candidate images. Only affected services may be changed after explicit deployment approval; no migration is needed. Do not deploy older homepage images.
6. Postcommit rollback, only if authorized: compare-and-swap the exact changed47999 fields back to their preimage; delete only the journaled new external-ID and pending-rating rows if still unchanged/unreferenced. Preserve any subsequent real rating/enrichment/user action; stop for review if drift exists. Never delete47999, restore an entire database or roll back newer unrelated releases. A future code rollback uses the captured current-release images and only changed services.

Remaining limits: sparse-stub creator unknown; exact production Git provenance unknown; release date/year/runtime/synopsis/OTT unknown; uncorroborated secondary credits remain provider metadata; no public search/browser or poster-byte verification under this read-only authorization; broader priority-repair scheduling is a proposal only. **Stopped after investigation and preparation.**
