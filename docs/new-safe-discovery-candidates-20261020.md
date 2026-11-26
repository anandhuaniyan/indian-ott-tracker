# Safe discovery pilot candidate research — October 20, 2026

**One independently corroborated candidate is ready for separate, tightly scoped approval. Two additional technical passes remain HELD; an ownership conflict is REJECTED. No production task, write, consumer, activation or schedule was created.**

Report clock: `2026-10-20T10:08:53.792283+08:00`. Evidence directory: `ops/new-safe-pilot-20261020/`.

## Decision and bounded research scope

The user explicitly permits fewer than three candidates when evidence is insufficient. This report does not manufacture a three-movie write batch: **GO to request approval for Garividi Lakshmi49219 only**. Ekadesham12469 and Cabaret Boys44348 pass the deployed service’s TMDB crosswalk checks, but are conservatively held until their exact IMDb identifiers receive independent corroboration. No unresolved or poorly evidenced identity is proposed for production.

Read-only sampling screened **66 existing movies** across Tamil, Malayalam, Hindi, Telugu, Kannada, Bengali and English; **70 bounded official TMDB GETs**, including four IMDb-source reverse lookups, were made. Each research phase had a64-attempt cap,0.3second spacing,15-second request timeout and no retries. 62 records supplied no usable IMDb ID; four passed title/language/runtime/type/IMDb-reverse screening before global ownership and independent-source review. No catalogue-wide eligibility claim is made from this sample.

The inspected missing-language/original-title population outside the excluded records remains unmapped, non-Tamil/conflicting, or short-film research territory. No straightforward new original-title/language fill was substantiated. We therefore researched missing external identity rows rather than guessing metadata. Previous cases83,4147,4148,5414,47996 and the externally missing short1794156 retain their prior decisions. IDs47997/47998 were excluded from repair selection.

## Verified write-eligible candidate: Garividi Lakshmi — local49219

Existing record:

- `id`: `49219`.
- `tmdb_id`: `1555847`.
- `title`: `Garividi Lakshmi`.
- `original_title`: `గరివిడి లక్ష్మి`.
- `original_language`: `te`.
- `release_date`: `2026-10-17`.
- `runtime_minutes`: `141`.
- `poster_path`: `/media/posters/tmdb/movie-49219.jpg`.

Before: **no IMDb external-ID row** (indeed no external-ID rows for this target). Proposed exact metadata operation:

- INSERT one `external_ids` row: `movie_id=49219`, `provider='imdb'`, `external_id='tt37645628'`.
- No Movie UPDATE. Preserve the local ID/TMDB mapping, original title గరివిడి లక్ష్మి, language te, release date, runtime and all other movie fields exactly. No ratings, artwork, cast/credits or OTT update.

Evidence:

- Fresh official [TMDB1555847](https://www.themoviedb.org/movie/1555847) details and appended external_ids both return tt37645628. The official `/find/tt37645628?external_source=imdb_id` response returns exactly movie1555847.
- The [IMDb title page](https://www.imdb.com/title/tt37645628/) independently identifies Garividi Lakshmi as a Telugu film directed by Gowri Naidu Jammu, starring Kayal Anandhi/Anandhi. These match the provider identity and existing title/language.
- The stored Telugu original title exactly equals the fresh TMDB original title; the director/cast corroboration links the English title to that identity. No original-title change is needed.
- A50,000-movie and89,516-alias normalized title/alternative-title scan found no other matching identity among these proposed names. Exact TMDB ownership is sole49219. Full case/whitespace-normalized IMDb ownership checks found no owner of tt37645628.

**Confidence: HIGH for this bounded external-ID addition.** Identity/type/runtime checks pass (movie, non-adult/non-video,141minutes); title and language agree; no IMDb owner conflict exists. This is an existing-record repair, not an import or language inference. The existing service must receive explicit language scope `te`; do not reuse the original Tamil-only scope.

Preserved current relationships:19 credits,3 image-metadata rows,1 rating row and1 release-date row. No OTT availability/evidence row exists for49219 at the snapshot; none is invented. The existing primary poster reference is retained, without downloading or restoring a file.

## Held technical passes — not approved pilot targets

**Ekadesham12469 / TMDB1764113 / proposed IMDb tt49212865.** Fresh TMDB title Ekadesham, original ഏകദേശം, Malayalam ml,121minutes and director Don Palathara agree with the record; both detail IMDb fields and the reverse lookup agree. The primary [Filmfest Aachen programme](https://filmfestaachen.de/programm-2026/the-uncertainty-principle/) identifies The Uncertainty Principle/Ekadesham as a Malayalam121-minute Don Palathara feature. This corroborates the movie, not the exact IMDb identifier. Direct IMDb title retrieval was unavailable and no independent exact-ID association was obtained. **HELD: do not insert tt49212865 yet.** Its existing OTT evidence row,32 credits,5 image rows, rating, dates and aliases are preserved.

**Cabaret Boys44348 / TMDB1769248 / proposed IMDb tt47949612.** Stored title/original title Cabaret Boys and English en agree with TMDB, runtime89, director Michael M. Bilandic and cast. The primary [Roxy Cinema programme](https://www.roxycinemanewyork.com/screenings/the-downtown-festival-cabaret-boys/) corroborates title, director, runtime and cast. TMDB detail/external fields and its IMDb-source reverse mapping agree on tt47949612. IMDb filmmaker/actor credits corroborate the movie, but the fetched material did not independently establish that exact title ID; its direct IMDb title page was unavailable. **HELD: do not insert tt47949612 yet.** This is an evidence-completeness hold, not a claim that the mapping is wrong.

Both held candidates have no competing local IMDb/title owner and are technically write-eligible under the existing service checks. Their isolated tests are retained for possible later review, but **neither belongs to the currently recommended production allowlist**. No change is proposed until the independent identity gap is resolved. A provider HTTP200 or internally consistent reverse lookup alone is not being used to force the requested candidate count.

## Rejected conflict: Thella Kaagitham

Local42739/TMDB1456196 otherwise passed provider screening and returned IMDb tt43407940. The existing `external_ids` row71072 already assigns that ID to **local40454, Thella Kagitham, TMDB1776947**. The similar titles have different spelling, TMDB IDs and stored release dates. This is an unresolved duplicate/mapping conflict; **42739 is excluded**. No IMDb transfer, record merge, title normalization, deletion or repair of either record is proposed. The conflicting owner record is preserved.

## Offline validation in the exact deployed image

Image pinned to `sha256:80a60d48ec71610c4ee2bfa266b9759638a3a4efaff4309dc5968a4af979ca96`. Disposable containers used `--network none --read-only`, a read-only captured-evidence mount, in-memory SQLite and overridden dummy database/Redis endpoints. No production volume, live provider request, broker access or production task was available. Existing service code and worker image were not changed. All commits described below occurred **only in isolated in-memory clones**.

- Each of12469,44348 and49219 was previewed separately; a separate three-record simulation also ran. Initial `dry_run=True` previews returned exact expected missing-IMDb decisions with no movie-field changes. A SELECT/PRAGMA-only SQL guard proved previews issued no mutating SQL.
- Local commit simulations added exactly the intended IMDb row(s) and one run audit record. Only external_ids and operation_states changed; all other85 of87 cloned tables, including movies, ratings, posters/image metadata, credits, dates, OTT evidence/availability and aliases, retained their hashes.
- An unrelated operation-state sentinel and the pre-existing external-ID owner71072/40454 were checked explicitly and stayed unchanged.
- Replaying the same local UUID returned **ALREADY_RECORDED** without writes. Using a new local UUID against already-filled identities returned **NOOP**, with no extra audit row or provider call.
- Adding rejected42739 to a fresh simulated write batch caused **STOPPED**; all simulated IMDb inserts rolled back, including the earlier successful row. Only one HELD audit record survived, as designed. No partial identity correction survived.
- Complete case validation passed twice, with stronger sentinel assertions in the final run. Existing **24 manual-pilot regression tests passed** again in the immutable image. Prior8 real isolated PostgreSQL lock/concurrency checks were passed for this same image during deployment qualification; these current case simulations use SQLite and do not independently reprove PostgreSQL locking.
- One initial offline harness attempt exposed a local helper named select.py shadowing the standard library. It failed before any service preview. The helper was renamed shortlist-audit.py, retained failure evidence was kept, and validation then passed without changing app code or assertions.

The passing three-record simulation demonstrates mechanics only; it does not upgrade the two held candidates to independently verified production targets. Its scratch UUIDs and inserted primary keys cannot be reused as a production authorization, run ID or expected production key.

## Exact proposed production scope — not executed

Research recommendation: `movie_ids=[49219]`, `languages=['te']`, scope hash `dcc0f0db42dcb4236240c54a87d49d68bfa5026a070f3396344cab1ca160be30`.

If separately authorized and all fresh checks pass:

- `external_ids`: **INSERT1**, exactly `(49219, imdb, tt37645628)`; runtime assigns its primary key/timestamps.
- `operation_states`: **INSERT1** in `movies.manual_pilot:<fresh approved UUID>` for a new successful run, status COMPLETE, cursor49219, processed_count1, scope/IDs/language and exact before/after identity decision. A conflict can instead produce a HELD audit row after identity rollback; that possible audit write also requires approval.
- `movies` and every other application table: **UPDATE0 / INSERT0 / DELETE0**. No existing external-ID row is updated or reassigned. No dates, ratings, poster bytes, availability, user/admin records or credits are changed.
- Recommended successful total: **2 INSERTs** (1 identity +1 audit), **0 UPDATEs, 0 DELETEs**. No production UUID, consumer or task message has been created.

Before execution, obtain separate approval for the exact target, language, IMDb value and audit writes; take/verify an appropriate recoverable backup and current target snapshot. Confirm no target or IMDb owner drift inside the protected transaction. Maintain normal scheduled queues and disabled automatic discovery. Any dedicated one-shot consumer/flag activation and task dispatch need explicit separate authorization; this research does not authorize them. Do not route a manual job through the normal worker or beat.

Stop on title/language/IMDb mismatch, provider uncertainty, ownership conflict, target drift, lock contention, unrelated changes or task/routing uncertainty. No retries or allowlist expansion without review. A future corrective inverse transaction requires separate approval, must target only the journaled inserted IMDb key if still unchanged/unreferenced, and must preserve audit history; never restore the whole live database or overwrite newer data automatically. No backup, restoration or rollback was executed here.

## Production preservation and final decision

All SQL inspections enforced READ ONLY with rollback and statement timeouts; provider calls were credential-sanitized GETs only. Closing comparisons confirmed all four provisional movie rows and related hashes unchanged, including rejected42739. The five prior local movie rows83/4147/4148/5414/47996 and their eight relationship-table hashes match their previous report exactly. Their prior NO-GO/no-op/hold decisions remain preserved; the absent short1794156 was not imported.

All eight production container fingerprints match the deployed baseline. Worker remains healthy; task registry/schedule match, both new discovery paths remain disabled and no manual consumer exists. Both indefinite production holds remain active, with their standing confirmations preserved; neither was released. Normal scheduled production jobs remained operational. No production write, task dispatch, discovery activation, migration, rebuild, restart/replacement, new schedule or qualified-image modification occurred.

**GO to request approval for a one-record Garividi Lakshmi pilot only. NO-GO for either held IMDb addition, the Thella conflict or a three-record production batch.** Fresh source/ownership/preservation checks and separately authorized operational controls are required before any write. The bounded sample is not proof that no other safe candidates exist elsewhere in the catalogue.
