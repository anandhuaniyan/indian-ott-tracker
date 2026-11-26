# Post-deployment discovery pilot preparation — October 20, 2026

**READ-ONLY PREPARATION COMPLETE. NO-GO for a production write pilot with these candidates. Proposed production movie/identity changes: INSERT 0 / UPDATE 0 / DELETE 0. No discovery activation, production task, consumer, approval or execution run was created.**

Report time: `2026-10-20T09:44:53.129178+08:00`. Evidence: `ops/post-deployment-pilot-20261020/`.

## Production verification

Worker remains on `sha256:80a60d48ec71610c4ee2bfa266b9759638a3a4efaff4309dc5968a4af979ca96`. All eight current container IDs/images/start times/restart counts/configuration-mount-network fingerprints match the successful deployment closing baseline. Worker/API/frontend/beat/PostgreSQL/Redis are healthy; tunnel and Discord run without configured Docker health checks. Restart counts remain zero. Closing inspection reconfirmed equality.

Task registry and Beat schedule match the deployed baseline (schedule SHA `3d4fab1097816242c06da011cfe6f28f0f557a8b7db5013da7fe6791a7a94aaf`). Both NEW discovery paths remain disabled: manualFlagEnabled=false, dedicatedWriteFlagEnabled=false; manual task is not registered on the normal worker; identity task is not scheduled; reconciliationEnabled=false. Live Celery inspection and PID-preserving Docker process checks verify no manual queue consumer. Normal scheduled tasks remain untouched; legacy movies.discovery schedule is distinct and unchanged.

Games/frontend reconfirmed HOLD CONFIRMED (turn `01a156f4-656c-77e2-aff8-ec172e1dc331`); September OTT reconfirmed HOLD CONFIRMED (turn `01a156f4-6daf-79d1-a1d4-02df46403e28`). Both indefinite holds remain active. Pending Games work, Enna Vilai and Medical Miracle evidence/approvals remain parked. No hold release or new operational approval was requested.

## Five representative cases

These are five research cases, not five write-eligible movies. The duplicate case contains two existing records, so five local IDs and one absent external identity are involved. Research-only local IDs: **83, 4147, 4148, 5414, 47996**. None is an approved production execution allowlist.

### 1. Potentially missing: Nizhalilirundhu Velicham — TMDB 1794156, no local ID

Fresh official [TMDB record](https://www.themoviedb.org/movie/1794156) supplies Tamil ta, original title நிழலிலிருந்து வெளிச்சம், runtime **23 minutes**, director Manoj Sivakumar/TMDB6540676 and no IMDb ID. TMDB reports a future date, which is source data rather than independently confirmed release evidence. A bounded one-page provider Discover query found it. SELECT-only checks found no TMDB owner, corresponding TMDB external-ID row, or exact normalized English/original-title/alias match across **50,000 movies and 89,515 alternative-title rows**. This is not an exhaustive fuzzy or independent producer identity check. No IMDb reverse match is possible without an IMDb identifier.

Exact-image offline `MovieReconciliationService.decide` returned **FILTERED: Short runtime excluded by existing feature-film policy**. The manual pilot requires existing local IDs and cannot import it. Expected result: no movie, identity, poster, date, rating, credit or OTT insert. Do not relax feature policy merely to obtain an import candidate.

### 2. Missing original language: Beware Boiuna — local 47996 / TMDB 1244523

Stored original_language and original_title are NULL. Fresh [TMDB](https://www.themoviedb.org/movie/1244523) identifies **Beware Boiúna**, original language **en**, runtime104, director Mike P. Nelson and IMDb **tt10377864**; official TMDB IMDb reverse lookup returns exactly1244523. No local competing IMDb owner was found. This validates TMDB cross-mapping, not an independently retrieved IMDb page.

Exact-image manual dry run for Tamil returned **STOPPED/IdentityConflict** because the provider language is English. An auxiliary English-scope simulation also stopped: stored title Boiuna differs from provider Boiúna under the preserved exact-title check. Expected result: no language/original-title/IMDb change. Do not guess Tamil from the requested scope or normalize away the discrepancy to bypass identity verification. A separately approved English identity/title review is needed before any future repair. Movies47997/47998 were not repaired.

### 3. Missing IMDb ID: Find Me — local83 / TMDB1724890

Stored title/original title Find Me and language ta are already present. The database has no IMDb identity for it. Fresh [TMDB](https://www.themoviedb.org/movie/1724890) agrees on title/Tamil, reports runtime160 and director Krithick Krishnan/TMDB6322422, but supplies **no IMDb ID**. This does not prove IMDb has no page; no independent verified IMDb candidate is available.

Exact-image manual dry run returned **NOOP**, with no metadata or audit row written. Expected result: leave IMDb absent rather than inventing an ID, rating or replacement title. This is a valid no-op case, not an eligible IMDb repair.

### 4. Suspected duplicate: Rail — local4147/TMDB1305576 and local4148/TMDB418283

Both local/provider entries use Rail, Tamil and 2024-06-21. [TMDB1305576](https://www.themoviedb.org/movie/1305576) identifies original ரயில், runtime127, director Bhaskar Sakthi/TMDB544901, cast and IMDb **tt28020734**; reverse IMDb lookup returns1305576. [TMDB418283](https://www.themoviedb.org/movie/418283) is sparse: original Rail, runtime115, no IMDb, cast or director in its response. A shared title/date is insufficient to establish that both represent the same film. Both IDs already exist, so reconciliation classifies each as **EXISTING by TMDB ID**, preventing another import; it does not automatically flag or merge existing cross-ID duplicates.

The manual pair dry run returned **STOPPED/IdentityConflict** because the incomplete4148 identity lacks IMDb/director corroboration. The service exposes a safe generic error; the specific cause is established by the captured payload and inspected guard. Both records, all relationships and4147’s verified IMDb remain preserved. A third title/alias match, Thodari9312/TMDB376446 with stored year2016, demonstrates why title-only merging is unsafe. No automatic merge, deletion, reparenting, TMDB remap or enrichment is proposed.

### 5. Protected OTT evidence: Tourist Family — local5414 / TMDB1398359

Fresh [TMDB](https://www.themoviedb.org/movie/1398359), IMDb association **tt34915705** and its reverse mapping agree on identity. The [IMDb title page](https://www.imdb.com/title/tt34915705/) independently corroborates the title, lead cast and Abishan Jeevinth. IMDb displays a 2025-05-01 India release while TMDB/local release is2025-04-30; runtime/credit details also differ. These are preserved as conflicting external observations, not instructions to overwrite dates/credits.

Protected existing OTT row **5522**, evidence **12294**: JioHotstar/IN/subscription, OTT date **2025-06-02**, verification CONFIRMED, manually_verified=true, locked_by_admin=true, original-premiere=true; stored evidence is manually verified/trusted. Its recorded [Reliance investor presentation](https://www.ril.com/sites/default/files/2025-07/InvestorPresentation.pdf) URL timed out in fresh web retrieval. The release fact is therefore described as existing admin-verified evidence, not freshly independently reverified document content. Inability to refetch it does not permit overwriting the lock or date.

Exact-image manual dry run returned **NOOP without provider calls**, because title/language/IMDb fields are complete. The offline prefetch/research was separate. Full OTT row, verification flags, evidence linkage, release state, existing movie original title, ratings, poster references and credits were unchanged.

## Read-only preview method and results

Official provider research made **10 bounded GET requests**, all HTTP200, with a 16-request hard cap, at least0.3seconds spacing, one attempt per request and20-second request timeouts. Credentials were used only in memory from existing configuration and never printed or mounted into the offline preview. One Discover page was inspected; no broad import/export or catalogue enrichment was launched. Captured provider responses are retained with timestamp and credential-free endpoint parameters. No poster bytes were downloaded.

The exact immutable deployed image was run in a disposable **--network none --read-only** container. Production database/broker URLs were overridden with isolated in-memory SQLite and an unreachable localhost Redis URL; no production volume was attached. A read-only bind supplied captured public movie data and provider JSON; all writes during clone setup were confined to memory. After setup, an SQL hook rejected any preview statement other than SELECT/PRAGMA. Service calls were direct local dry_run=True calls, never Celery task dispatches or production task invocations. No production advisory lock, consumer or discovery checkpoint was acquired by the preview.

Five manual previews (four existing-record cases plus the auxiliary English-scope check), six pure reconciliation decisions and two explicitly labelled synthetic conflict injections completed. Wrong IMDb reverse mapping stopped. A conflicting IMDb ownership claim also stopped even when deliberately inconsistent reverse evidence was supplied in the isolated fake client. Captured source payloads were never modified; fault injections used deep copies and are not asserted as real provider data.

**All87 cloned tables retained their content hashes after every preview and conflict test; 0 mutating SQL statements during preview and0 audit-state rows.** The existing **24 manual-pilot regression tests also passed** in the exact image with no network/production database access. These SQLite previews do not replace PostgreSQL lock/concurrency validation: the exact image’s8 isolated PostgreSQL checks passed during deployment qualification; no new production write test was attempted.

Closing READ ONLY comparisons confirmed exact equality of all five movie rows, captured external identities, full OTT rows/evidence projections and per-target full content hashes/counts for external IDs, OTT availability/evidence, cast/credits, image metadata, ratings, release dates and alternate titles. No production public search/movie-detail/Dream Cast path was opened, avoiding their known write-side effects. Normal background jobs continued, so whole-catalogue immutability is not claimed.

## Proposed change set and approval boundaries

**Recommended production changes: none. Eligible write list: empty. INSERT0 / UPDATE0 / DELETE0, including no approved audit/checkpoint writes.** Do not execute this batch merely to reproduce a STOPPED outcome.

Important counterfactual: the manual service with dry_run=False may create a HELD operation-state audit row after rolling back an identity conflict. Thus “no movie changes expected” is not proof that a production task is read-only. A future authorization must explicitly cover its audit-state writes, exact IDs, new run UUID, language scope, before/after metadata and any verified IMDb insertion. Current previews use dry_run=True offline and create no production state.

Manual service can only fill genuinely missing original_language/original_title and add a verified missing IMDb external identity. It never inserts movies or repairs dates, ratings, artwork, cast/credits or OTT evidence. Missing movie import and duplicate merge require different, separately reviewed/approved operations. Any future activation of OTT_MANUAL_DISCOVERY_PILOT_ENABLED, provisioning of a dedicated consumer, production task dispatch or write run needs separate authorization; keep normal worker/beat unchanged and both paths disabled now.

## Backup, restoration and monitoring procedure — not executed

For a future genuinely eligible target, first obtain explicit backup/execution authorization and create a consistent PostgreSQL custom-format backup plus exact target movie/external-ID/operation-state snapshots and relationship/evidence hashes. Record DB revision, image and backup SHA. Verify pg_restore listing, restore into an isolated internal-only PostgreSQL instance matching production, and validate schema/constraints/target rows and relationship counts. Do not attach production volumes or point a restore at production. No new backup or restore was created by this preparation.

Approval must name exact allowlisted IDs/languages, a fresh run UUID and a reviewed field-level diff. Use only the separately approved manual queue path with a bounded one-shot consumer and no schedules. Preserve existing normal queues and jobs; coordinate target concurrency without cancelling scheduled work. Existing code uses shared advisory exclusion, NOWAIT locks, snapshot revalidation, external-ID ownership checks, at most10 IDs/20 requests and330/360-second task limits. Current five cases should not be dispatched.

Monitor before/after target fields and all related hashes, external-ID ownership, audit-state/run UUID, task/error logs, queue routing, consumer isolation and disabled automatic flags. Stop on unapproved IDs, language/title/IMDb conflict, provider ambiguity, duplicate ownership, target drift, lock contention, network uncertainty or any protected OTT/media/credit change. No automatic retry or scope expansion.

A code/image rollback does not undo committed data. A future separately approved inverse transaction may restore only journaled fields still equal to the pilot’s recorded after-values and remove only its exact inserted external-ID primary keys if unchanged/unreferenced. Keep audit evidence; do not erase HELD history automatically. Intervening writes require manual review, never a whole-live-database restore. No rollback is needed or performed now.

## Diagnostic limits and final recommendation

An initial read-only inspection helper accidentally repeated an alias-normalization scan. Only that uniquely matched diagnostic Python process was terminated; no API server/Celery task/service was signalled. The helper was corrected to a single-pass set computation and completed; closing fingerprints/health stayed unchanged. The first isolated harness attempt lacked PYTHONPATH and failed before any preview; setting PYTHONPATH=/app corrected the local harness. No deployed source, safety assertion, image or production configuration was changed.

**GO for completed read-only preparation and negative/no-op qualification. NO-GO for a controlled production write pilot using these cases.** A verified positive repair candidate is still required; provider-only/incomplete identities, unknown IMDb IDs and unresolved duplicates must remain held. Existing admin OTT locks take precedence over conflicting generic external data. Both production holds remain active; wait for separate explicit approval before any activation, consumer, task, import, metadata write or hold release.
