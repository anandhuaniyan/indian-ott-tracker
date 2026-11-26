# Poster identity investigation and recovery readiness — 17 October 2026

## Decision and scope

**Read-only investigation complete. No poster published or restored.** Movie 47242's “Arya Forty” image is valid historical working-title artwork for **Hello Kadhal**, not evidence of a wrong-movie mapping. Eight staged assets pass identity review; two remain held for mapping/catalogue investigation. All eight still require a **new explicit publication approval**, fresh safety checks and exact-hash binding. Nothing in this report approves execution.

Reviewed: `docs/poster-recovery-first-batch-20261016.md`, `docs/chuck-poster-pilot-20261016-stopped.md`, the batch CSV/JSONL manifest, selected/staged records, existing staged files and STOPPED evidence. No replacement posters were fetched; image inspection used existing files only. Official TMDB requests retrieved JSON metadata, not artwork bytes. PostgreSQL queries ran inside an explicitly repeatable-read READ ONLY transaction with timeout and rollback. No detail-page, Dream Cast listing or application import/repair request was made.

No database metadata, artwork/source bytes, production files, configuration, containers, images, networks or volumes were changed. No build/restart/deployment or Cloudflare change occurred. The stopped batch and its publication block remain intact.

## Movie 47242 — confirmed identity

Fresh actual PostgreSQL records:

- Stored title: **Hello Kadhal**.
- Original title: **ஹலோ காதல்**.
- Alternate title: **Arya 40**, country IN, explicitly classified **working title**.
- TMDB: **1596658**; stored IMDb external ID: **tt39164868**.
- Release year/date: **2026 / 2026-12-04** in both release fields.
- Original language: Tamil (`ta`).
- Current primary reference: `/media/posters/tmdb/movie-47242.jpg`; still absent in the fresh filesystem check.
- Exact artwork row: **975014**, TMDB source ID `/erACe9GEJV96PbPXy69BOnrA2DR.jpg`.
- Recorded original URL: `https://image.tmdb.org/t/p/original/erACe9GEJV96PbPXy69BOnrA2DR.jpg`.

The authenticated official TMDB movie-details response for 1596658 independently returned the same title, original title, release date and IMDb ID, and the same “Arya 40” working-title classification. Its poster gallery contains **that exact source path**, with the stored 2000×3000 dimensions. TMDB credits name director **Nikhil Muraly**, with **Arya, Nikhila Vimal and Vaishnavi Chaitanya** among the cast. The stored IMDb ID agrees with TMDB; IMDb's public page itself could not be independently retrieved (403).

Title history is independently corroborated by [Cinema Express's 12 October report](https://www.cinemaexpress.com/tamil/news/2026/Oct/12/arya-40-titled-hello-kadhal): Arya's fortieth lead film was announced as Hello Kadhal, directed by Nikhil Muraly, with the same leading cast and December 4 release. This supports a working-title transition, not an unrelated movie.

Visual inspection of the preserved staged file shows the words **Arya Forty** on a heart/playing-card design, with 40 in its corners. Combined with the explicit title history and exact official poster association, this is **identity-correct historical promotional artwork**. It is not the newly titled final-release design. Current TMDB primary artwork is `/ufqNEYT11OwcQDwS4FvM5zZruCm.jpg`; the staged image remains in its gallery. No alternate artwork was downloaded or selected.

Staged SHA-256 remains `f428ab0a411df85a2b08b7489e36470c296cb8134b9324699bc33cbee66e73cd`, 237,140 bytes, valid JPEG 2000×3000, complete decode passed again. The earlier identity gate was a reasonable stop on an unexplained title discrepancy, now resolved by consulting alternate-title history. It does **not** establish a metadata error. Choosing a newer final-title image would be a separate editorial change, not byte restoration of the recorded source.

Primary metadata evidence is retained in `ops/poster-identity-investigation-20261017/database.json` and `official-tmdb.json`; human-facing official record: [TMDB movie 1596658](https://www.themoviedb.org/movie/1596658). The TMDB website was unavailable through the web reader; the official authenticated API was successfully checked instead. A further official videos request returned no entries, so no maker-hosted teaser was independently claimed from that endpoint.

## Other nine staged posters

Each file was visually reviewed through the retained contact sheet, with enlarged inspection where title/credits warranted it. All ten existing staged SHA-256 values match the original staging receipt; all ten image verification/full decodes passed. Current database movie IDs, primary paths, TMDB IDs and exact artwork-row URLs still match the stopped selection. All ten destinations remain absent at the fresh observation.

### Identity eligible, pending fresh publication approval

- **23909 — Avengers: Endgame**, TMDB **299534**, IMDb **tt4154796**. Staged artwork belongs to the official TMDB poster gallery; title, year and Russo directors match. The ensemble design is consistent with the film; [Marvel's official film page](https://www.marvel.com/movies/avengers-untitled) independently confirms the film identity. Current TMDB primary image differs, which does not invalidate a retained gallery design.
- **45960 — Wreath**, TMDB **1706748**. Malayalam original **റീത്ത്**, director **Angiruz Unnikrishnan**, 51-minute work; no IMDb ID returned. Visible Malayalam title and Story Wrestler branding align with the record and official gallery. The [festival organizer's selection listing](https://vtemovies.com/village-talkies-international-film-festival-vtiff-official-selections/) corroborates its title, director and production banner. Its short/featurette status should not be confused with a different film sharing an English title.
- **45961 — Crazy Kalyanam**, TMDB **1610188**, IMDb **tt39309264**. Visible Telugu title and 16 October release banner match the movie and current TMDB primary/gallery source. Director **Badrappa Gajula**, cast including Anupama Parameswaran and Tharun Bhascker, align with the [producer Arrow Cinemas' official teaser credits](https://www.youtube.com/watch?v=6zXuUZov-es).
- **46561 — Almari**, TMDB **1715215**, IMDb **tt34678039**. The poster visibly credits **Nilay Shah** and Myriad Perspectives; TMDB identifies the same film. [Film Bazaar's official catalogue](https://films.wavesbazaar.com/media/3662/e-catalogue-viewing-room_lrs.pdf), page 76, links Almari / The Cupboard to Nilay Shah and the magical-cupboard story. Catalogue completion dates and TMDB's 2026 release date differ in meaning and should not be treated as a different movie. The staged image's exact path is the current TMDB primary and in its gallery.
- **48185 — Aroma**, TMDB **1786551**, no IMDb ID returned. Visible AROMA title, exact TMDB primary/gallery path, director **Ma Xue** and credited cast align with the [official PÖFF programme](https://poff.ee/en/film/aroma/). **Metadata concern:** PostgreSQL/TMDB classify original language as Korean, whereas the festival specifies Chinese; country of production is not necessarily dialogue language. This merits separate language-metadata review, but does not identify a wrong-film poster.
- **46681 — Ha-Chan, Shake Your Booty!**, TMDB **1596249**, IMDb **tt39149197**. Visible title and exact current TMDB primary/gallery source agree. Director Josef Kubota Wladyka and cast agree with the [Sony Pictures Classics official release site](https://hachanshakeyourbooty.com/).
- **46582 — All About Corinne**, TMDB **1429592**, IMDb **tt37799310**. Staged image says **Illustre inconnue**; PostgreSQL and TMDB explicitly record that as its working title, with current original title **Ni vue, ni connue**. Director Marc Fitoussi and cast match. The [official Indie Sales catalogue](https://www.indiesales.eu/assets/download/indiesales_unifrance_2026-1767779784.pdf), PDF page 4, pairs the English and former French titles with the same production/cast; the [American French Film Festival](https://theamericanfrenchfilmfestival.org/all-about-corinne/) confirms the current French title. This is a second **valid working-title design**, not a wrong-movie poster. Its exact path remains in TMDB's gallery although it is no longer the current primary.

Together with **47242**, these are eight identity-eligible staged assets. For both working-title designs, any future approval should explicitly bind the existing historical artwork rather than silently substitute a current-title design.

### Held — do not publish

- **18641 — Spark**, stored TMDB **1758319**, IMDb **tt44125271**. The Kannada title and retained cast/director identify the Niranjan Sudhindra / Mahantesh Handral film; [IMDb's film entry](https://www.imdb.com/title/tt44125271/) and the [ticketing distributor's listing](https://www.district.in/movies/spark-movie-tickets-in-magadi-MV231831) corroborate that identity. However, the exact stored TMDB movie ID returns **404** and an official TMDB IMDb-ID lookup returns no movie result. Current poster-gallery association cannot be certified. Stored release date **2026-08-25** also differs from the independently listed **2026-09-25**. Hold for mapping/date reconciliation; do not infer a merge, deletion cause or replacement TMDB ID without evidence. The poster is not proven wrong, but the mapping is unverified.
- **16766 — 太阳之子 / Children of the Sun**, stored TMDB **1665471**, no stored IMDb ID. Visible text explicitly identifies **Jay Chou / 周杰倫**, consistent with the sole retained cast credit. The [artist's official JVR announcement](https://www.jvrmusic.com.tw/artist/news/detail/2037136475426000896?lang=en_US) describes a nearly seven-minute **music video** and related album, including cinema premiere screenings. This is strong evidence of a music-video asset rather than an ordinary feature-film release. The stored TMDB ID returns **404**, so its current official gallery association is unavailable. Hold for catalogue-type and mapping review; theatrical music-video screenings do not by themselves establish feature-film identity. Do not delete or relabel the record under this authorization.

HTTP 200 from an image CDN only establishes retrievable bytes. The two held cases demonstrate why it cannot establish the continuing validity or type of the parent movie record. No replacement ID/source has been selected for either.

## Why 9,490 became 9,190

This was independently recalculated from both complete historical manifests, not inferred from their headline counts:

- Old missing `(movie ID, exact local path)` set: **9,490**.
- Batch missing set: **9,190**.
- Removed old missing references: **300**; newly missing references: **0**.
- Old missing references becoming **present at the same primary path** in the batch snapshot: **0**.
- All 300 removed IDs are the contiguous range **18776–19075**; none were deleted from PostgreSQL.
- All 300 now select TMDB-relative primary paths such as `/z4Ev32pLmWQBauQOAhImkTFeVAs.jpg`, rather than `/media/posters/tmdb/movie-18776.jpg`.
- All 300 old local files are still absent at the fresh check.

The frontend `imageUrl` function turns non-`/media/`, non-`/storage/` relative paths into `https://image.tmdb.org/t/p/{size}{path}`. Therefore the 300 entries left the **missing local primary** denominator through reference changes. They were **not demonstrated restored**. Gallery-local artwork can remain missing even while the selected primary points remotely.

Available sync implementations (`app/services/tmdb/incremental_sync.py`, `sync_movies.py`, and `bulk_importer.py`) can assign upstream TMDB poster paths to existing records. This is a plausible mechanism, **not attribution**: no retained per-row audit/SQL trace identifies the actual actor, command or exact change time for these 300. Their `updated_at` values do not provide a reliable timestamp for this transition. Do not claim a particular Celery job or manual operator caused it.

At **17 October 10:53:29 Singapore**, the fresh read-only observation counted **8,070** missing local primary posters. This is another point-in-time count, not a claim that the later 1,120 decrease represents restoration. The requested 9,490→9,190 interval is fully reconciled above; later changes were not separately attributed. Nothing in this investigation restored any file.

Evidence: `count-reconciliation.json`, `historical-300-reference-changes.csv`, `database.json`; the original snapshots/manifests are preserved. The older 9,647 observation lacked a full comparable missing-primary ID/path set, so its exact transition remains unreconstructable from that evidence alone.

## Chuck blocker and revised safe verification method

The Chuck pilot stopped because the **ordinary movie-detail page** automatically mounts Dream Cast, whose no-cursor listing handler deletes expired snapshots, creates a snapshot and commits. Even an empty listing can write. This is independent of poster validity, storage permissions or urllib/Cloudflare 403. The stop was before staging or publication; its physical-source and concurrency checks still need repeating in a future authorized attempt.

**Direct-image verification avoids that write path.** Use only:

`https://otttracker.in/media/posters/tmdb/movie-21450.jpg`

Do not open `/movies/21450`, discover/listing routes, or Dream Cast endpoints. A direct `/media/...jpg` request is served as image bytes by StaticFiles through nginx; it does not load the React app or mount Dream Cast. Before restoration a 404 is expected from origin absence; it is not a reason to substitute sources or weaken edge controls.

A legitimate browser control demonstration was completed on the **already restored public logo** at `https://otttracker.in/media/logos/movie-29556-763974.png`: document Content-Type image/png, image complete, natural dimensions **3250×954**, **zero scripts**, no Dream Cast UI. Curl HEAD also returned 200 image/png. Chuck's direct poster URL returned **404 application/json**; no restoration was attempted. This confirms the revised verification path is usable without opening the movie application. It is not proof of a restored Chuck image.

Proposed per-file verification after a future approved publication:

1. Read the exact movie/artwork mapping in a PostgreSQL READ ONLY transaction; bind ID/title/TMDB identity, destination and staged hash. This provides the identity link separately from the image viewer.
2. Verify the published filesystem bytes, inode, size, mode and SHA-256 against the source/staging receipt. Preserve existing source and fail on a changed mapping or destination collision.
3. Request the **fixed direct media path** from FastAPI and nginx; require HTTP 200, image Content-Type and exact bytes/hash. Do not call the application detail/listing endpoints for verification.
4. Use ordinary curl on the same normal public URL; verify response type, size and SHA-256. An HTML challenge or JSON/404 is not image success. Do not cache-bust, purge or change security settings without authorization.
5. Open that exact public media URL in a clean legitimate browser tab. Require an image document, no app scripts, loaded natural dimensions matching the approved source, and visual correspondence to the staged artwork. Record a screenshot and metadata. Never navigate from it to the movie page.
6. Confirm runtime/reference identity and unrelated-media preservation against fresh pre-publication evidence. Treat urllib Cloudflare 1010 separately; do not use client spoofing or weaken Cloudflare controls. Stop on any unapproved mismatch.

This method scales to exact-path batches and leaves database/application configuration untouched. It certifies **asset delivery and identity linkage**, not the live detail-page layout. If detail-page layout certification remains mandatory, it still requires a separately approved method that prevents the snapshot-producing request or an explicit narrow write exception. No such exception is assumed.

## Recommended next scope — exact IDs, no execution approval

After the user explicitly approves the revised asset-only verification scope, recommend resuming **Chuck 21450 alone first**, under a fresh one-file approval and complete preflight. Its known surviving-copy hash/path are recorded in the stopped-pilot report; they were not re-certified as publication-ready here.

After that pilot succeeds and a separate batch approval is granted, the recommended staged batch is exactly:

**23909, 45960, 47242, 45961, 46561, 48185, 46681, 46582**.

Keep **18641 and 16766 held**. Preserve all ten staged files and existing STOPPED marker; do not use this report as visual-approval.json or bypass the stopped publisher. Exact stage/source/destination/artwork IDs, immutable hashes and eligibility flags are in `ops/poster-identity-investigation-20261017/identity-results.json`. A machine-readable proposed list is in `proposed-next-scope.json`, explicitly `authorized: false`.

Manual decisions remaining: acceptance of historical working-title artwork for 47242/46582; Spark's stale TMDB mapping/date; music-video catalogue scope and missing TMDB mapping for 16766; Aroma's language discrepancy; and the unknown writer of historical primary-path changes. Do not perform metadata fixes, image substitutions or wider recovery implicitly.

## Preservation and evidence

All ten staged hashes match their original receipts and complete decodes passed. Hashes of all existing files in the stopped batch evidence directory were preserved and checked unchanged at final inspection. No STOPPED marker was removed or overwritten.

All eight observed production containers remained unchanged during collection and final checks: IDs, image IDs, start times, restart counts, health/state and configuration/host/mount/network fingerprints. Database `ott_tracker`, revision `c13a2026dream`, remained readable. This is not a global database/media freeze; normal services continued independently.

Evidence directory: `ops/poster-identity-investigation-20261017/`. Important files: official TMDB responses (credential-free), read-only database evidence, identity results, count reconciliation, per-ID reference-change CSV, staged-evidence hashes, direct-image browser observation and final preservation results. All writes were local report/evidence files.

**Investigation complete; await explicit approval before publishing or restoring any poster.**
