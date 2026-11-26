# Controlled discovery correction pilot readiness — 17 October 2026

**NO-GO for execution with the currently deployed Tamil task. Preparation completed; executable movie-ID allowlist is empty.** No task, including dry-run, was invoked. No flag/schedule activation, database modification, deployment, restart or import occurred. The ten-record audit is the complete current incomplete-record population, not ten approved repairs.

## Production baseline and inspection

Worker image `sha256:13cf410886a3c8a2eb4a253aec699e0f3abd8c7ebfafd29704090bc0ee2d97d7`, container `31f35fcc3b2440a57ff64bce7000342dc0fc713c1cac4bae7ccca1583dcb49eb`. Project `indian-ott-tracker`, database `ott_tracker`, migration revision `c13a2026dream`. All eight inspected production containers retain deployed IDs, images and configuration fingerprints. Worker source SHA-256 matches the qualified overlay: identity_repair.py `4c043908179c423310ac786b455065e5ca8a575a36f173b62c5e11e45a016c2e`; tasks.py `e0ea465bd68f257a2ce4aa4f24750007a2cede1c07ae53d5548653fdf957198f`. Historical production Git provenance remains unknown.

`OTT_IDENTITY_REPAIR_ENABLED` is absent; writes disabled. Broader reconciliation flag remains false. New task has no beat entry. Routes are unset and the default queue is `celery`. Normal metadata enrichment remains scheduled every900 seconds; its current recorded cursor was20561. No identity-repair state exists. Process-local registration inspection did not dispatch a broker request.

## Catalogue audit and identity evidence

SELECT-only repeatable-read snapshot at2026-10-17 07:29:29UTC:48,951 movies;10 incomplete in at least one requested field;7 missing original language;5 missing original title;10 missing release date. These groups overlap. Of the10, languages are unknown7, Tamil1, Telugu1 and Malayalam1. Blank/whitespace was included in the audit; task selection only handles NULL/empty strings. Five unknown-language records have TMDB IDs; two do not.

Bounded provider investigation made8 official movie GETs and6 IMDb reverse-lookup GETs, with minimum0.3-second delay, no retries, no asset download and no provider search/import. Eight stored TMDB identities each have exactly one local owner. All six supplied IMDb identities reverse-resolve through TMDB to their expected movie. Existing IMDb rows for Texla, Raaka and Odiyan have the matching sole local owner; the other supplied IMDb IDs have no local owner. A reverse lookup is corroboration within TMDB, not an independent IMDb-page verification. Missing IMDb values were not invented; unrelated or uncertain mappings are held.

- **47999 — Texla**. [TMDB 1642924](https://www.themoviedb.org/movie/1642924); provider language `ta`, original title `டெக்ஸ்லா`, release date `unknown`. Identity already complete; repaired Texla is excluded. Provider date remains empty. IMDb [tt40240465](https://www.imdb.com/title/tt40240465/), official TMDB reverse lookup HTTP 200 maps only to [1642924].

- **12465 — Raaka**. [TMDB 1411614](https://www.themoviedb.org/movie/1411614); provider language `te`, original title `రాకా`, release date `unknown`. Telugu identity complete; provider date empty; date-only records excluded by task. IMDb [tt32012903](https://www.imdb.com/title/tt32012903/), official TMDB reverse lookup HTTP 200 maps only to [1411614].

- **46958 — Odiyan**. [TMDB 1541720](https://www.themoviedb.org/movie/1541720); provider language `ml`, original title `ഒടിയൻ`, release date `unknown`. Malayalam identity complete; provider date empty; date-only records excluded by task. IMDb [tt43588013](https://www.imdb.com/title/tt43588013/), official TMDB reverse lookup HTTP 200 maps only to [1541720].

- **44446 — #Love**. No verified TMDB identity; provider language `unverified`, original title `unverified`, release date `unknown`. No stored TMDB mapping; identity unresolved; manual review, no proposed writes. No provider IMDb identity available.

- **44447 — Mahendragiri Varahi**. No verified TMDB identity; provider language `unverified`, original title `unverified`, release date `unknown`. No stored TMDB mapping; identity unresolved; manual review, no proposed writes. No provider IMDb identity available.

- **47996 — Beware Boiuna**. [TMDB 1244523](https://www.themoviedb.org/movie/1244523); provider language `en`, original title `Beware Boiúna`, release date `2026-10-01`. English, outside Tamil scope; strict title mismatch (Boiuna versus Boiúna); hold, no proposed writes. IMDb [tt10377864](https://www.imdb.com/title/tt10377864/), official TMDB reverse lookup HTTP 200 maps only to [1244523].

- **47997 — Maa Vande**. [TMDB 1547694](https://www.themoviedb.org/movie/1547694); provider language `hi`, original title `Maa Vande`, release date `unknown`. Hindi, outside Tamil scope; conditional two-field preview only, no IMDb supplied. No provider IMDb identity available.

- **47998 — David Reddy**. [TMDB 1598736](https://www.themoviedb.org/movie/1598736); provider language `te`, original title `డేవిడ్ రెడ్డి`, release date `unknown`. Telugu, outside Tamil scope; conditional two-field preview only, no IMDb supplied. No provider IMDb identity available.

- **48000 — Chakkora Lunar Love Bird**. [TMDB 1790535](https://www.themoviedb.org/movie/1790535); provider language `te`, original title `Chakkora: Lunar Love Bird`, release date `unknown`. Telugu, outside Tamil scope; strict title mismatch (missing colon); hold, no proposed writes. IMDb [tt44934534](https://www.imdb.com/title/tt44934534/), official TMDB reverse lookup HTTP 200 maps only to [1790535].

- **48001 — Bouma**. [TMDB 695821](https://www.themoviedb.org/movie/695821); provider language `en`, original title `Bouma`, release date `2019-02-08`. English, outside Tamil scope; runtime 14 minutes fails feature-film gate; hold. IMDb [tt9743140](https://www.imdb.com/title/tt9743140/), official TMDB reverse lookup HTTP 200 maps only to [695821].

## Exact scope and database-operation preview

**Recommended current Tamil pilot IDs: none. Proposed executable INSERT0 / UPDATE0 / DELETE0.** Texla47999 is the only known Tamil undated record and needs no identity correction. Its unknown date must stay NULL; this correction never writes dates. Do not repeat its repair.

Actual first/default batch, even when requesting maximum10 (clamped to5), is **47996,47997,47998,48000,48001**. It orders by local ID after checkpoint cursor0, includes unknown languages, and does not accept explicit IDs or prioritize undated Tamil records. First provider result47996 is English and would fail the Tamil language gate before any identity updates. A write-enabled attempt would still insert/update `operation_states` with HELD, cursor0, reason IdentityConflict, these five IDs and six-hour cooldown. It must not be run merely to demonstrate this known failure.

Two potential future non-Tamil sparse repairs are documented ONLY as conditional previews, not approved/executable scope:

-47997 Maa Vande: `movies.original_language` NULL → `hi`; `movies.original_title` NULL → `Maa Vande`. Provider TMDB1547694 supplies no IMDb ID; director Kranthi Kumar C.H, TMDB person5693810 corroborates its record. No ExternalId insert, no release-date change.
-47998 David Reddy: `movies.original_language` NULL → `te`; `movies.original_title` NULL → `డేవిడ్ రెడ్డి`. Provider TMDB1598736 supplies no IMDb ID; director Hanuma Reddy Yakkanti, TMDB person5878736 corroborates its record. No ExternalId insert, no release-date change.

These would total two movie-row UPDATEs/four field assignments, zero movie/external-ID INSERTs, zero DELETEs, plus checkpoint INSERT/UPDATE if eventually performed by the service. Their language scopes differ and require separate qualified explicit-ID handling/approval; broadening languages on the existing selector still encounters47996 title mismatch and48001 short-film exclusion. No runnable SQL is supplied for bypassing those gates. Exact machine-readable before/after values: `ops/discovery-pilot-preparation-20261017/proposed-operations.json`.

## Activation, write boundaries and safeguards

Registered task `movies.identity_repair` wraps `repair_missing_movie_identity(dry_run=True, maximum=5, languages=None)`. A writing invocation requires `dry_run=False` and environment `OTT_IDENTITY_REPAIR_ENABLED` exactly`true` in the running worker. Default languages are Tamil. Changing the host or an exec child environment does not change that running process; normal enablement would require a separately approved worker configuration/recreation. No such change is authorized or made. Do not bypass the wrapper by directly calling the service. Any future method of temporary activation requires explicit scope, qualification and authorization; no automatic scheduling is needed or recommended.

The service can update ONLY previously empty original_language/original_title on existing Movie rows; insert a verified missing IMDb ExternalId; and insert/update its OperationState checkpoint, including on a failed writing attempt. It never inserts movies, writes release dates, ratings, credits, artwork, OTT availability, users or verified nonempty identity fields, nor deletes records. Foreign identity ownership, conflicting local IMDb IDs, provider type/title/language, shorts and reverse IMDb mismatches are rejected. Fresh identity snapshots are compared under NOWAIT row locks; external_ids receives a short NOWAIT table lock protecting ownership checks against other writers. Provider HTTP happens outside row/table transactions. All identity changes roll back together on conflict; a HELD state may then commit separately. Maximum5 records/run, up to10 provider requests/run, minimum0.25-second request delay and six-hour checkpoint cooldown. Sequence advancement after a rolled-back insert is possible and not data corruption.

## Isolation limits and readiness blockers

There is logical task separation and no automatic identity schedule, but **no dedicated queue isolation**: both new task and scheduled enrichment use default celery. The reconciliation advisory lock protects the new task against the date-free reconciler; normal scheduled metadata enrichment does not participate. Thus target records could be changed concurrently by preserved existing schedules. Snapshot checks detect relevant identity-field drift but do not freeze every metadata/OTT relationship. A checkpoint cooldown does not supply an explicit-ID allowlist or isolate the task from normal enrichment.

Before any execution authorization, choose a genuine eligible Tamil record or explicitly approve a different language scope; qualify an exact-ID, bounded execution mechanism that rejects any IDs outside the reviewed list, preserves the disabled default and does not advance unrelated cursor scope. Test it in isolation against language/title/short-film/IMDb ownership conflicts, concurrent writers, rollback and checkpoint failure cases. Establish an approved concurrency window or target-specific coordination with scheduled enrichment without silently disabling existing workflows. Re-audit the exact targets and fresh provider responses immediately before execution. Do not weaken title checks to auto-accept punctuation/diacritic differences or treat missing dates as permission to invent metadata. No implementation of these changes was made during preparation.

## Audit and rollback procedure for a future approved pilot

Before execution, create and verify a recoverable production backup under separate authorization, record exact selected full movie rows, IMDb ownership rows, checkpoint and relationship fingerprints, and journal approved provider evidence and old/new field values. Current preparation does not create/claim a new backup. Record run UUID, worker image, exact IDs, transaction outcome, inserted ExternalId primary keys and checkpoint before/after, with no credentials. Require the transaction to verify the reviewed snapshot and bounded count immediately before writes.

After a successful future run, compare target fields and read-only queries, retained OTT/user/verified metadata and all relevant relationship fingerprints. Existing production automation may independently write; do not assert global data freeze. If verification fails, stop dispatching, preserve evidence and seek approval for any corrective data operation. A conditional inverse transaction may restore ONLY fields still equal to that pilot's recorded after-values, and delete ONLY its journaled inserted IMDb rows if still unchanged/unreferenced; restore checkpoint only if it has not advanced since. Any intervening changes require manual review. Never restore the whole live database automatically or overwrite newer metadata. A code rollback alone does not undo committed metadata; previous worker image `sha256:34261293c09a0d3c3fc0377843928e1399b3d053fae668b769c314600d80c5f0` is the documented deployment rollback, requiring separate approval for use here. No rollback was performed.

## Closing preservation and limitations

Closing SELECT-only comparisons confirmed all10 complete movie rows, their external identities and counts/content hashes of OTT availability, credits, images, ratings and release-date relationships unchanged from this investigation's initial identity snapshot. Identity-state rows remain absent. All8 container runtime snapshots unchanged; API/frontend/worker/beat/PostgreSQL/Redis healthy, cloudflared/Discord running without configured health checks; all restart counts0. Initial global counts: external IDs77,587; OTT37,252; users10; administrator logs100. No private user data inspected. No browser/movie detail/search route was opened, avoiding Dream Cast and request-limiter writes. This audit used read-only SQL and official provider GETs only; existing scheduled automation remained free to operate.

Previous deployment passed352 regression tests and8 PostgreSQL safety checks; they were not rerun against production and no task tests were executed in this preparation. No source changes or release candidate builds occurred. Provider mappings without an IMDb ID have only TMDB/director corroboration, not independent IMDb confirmation. #Love44446 and Mahendragiri Varahi44447 require manual identity research before any mapping or import. Current task cannot fill a date-only gap, and there is no eligible current Tamil identity repair to demonstrate.

Evidence directory: `ops/discovery-pilot-preparation-20261017/` (`audit.json`, `identity-evidence.json`, `worker-inspection.json`, runtime comparisons, `closing-database.json`, `closing-comparison.json`, `proposed-operations.json`). Scripts are inspection-only and never invoke the task. **Stopped after preparation. Wait for explicit approval before any execution, activation, implementation or deployment.**
