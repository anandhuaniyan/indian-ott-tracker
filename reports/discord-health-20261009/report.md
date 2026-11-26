# OTTTracker Discord daily health investigation

Investigation: 9 October 2026, approximately 00:19–00:25 Singapore time. Main database snapshot: `snapshot.json` records its exact time. Queries used explicit read-only transactions, 10–20 second statement timeouts and bounded result sets. No code, production records, configuration, schedules or services were changed. Only new local investigation artifacts were created. No containers were restarted, jobs triggered, records deleted or deployment performed. Existing working-tree changes were preserved.

The latest saved Discord delivery is notification **3426**, sent **8 October 2026 at 22:43:56 Singapore time**, with exactly the quoted **75 / 44** message. The current database independently reproduces both counts. These are accumulated record counts, not failures detected during the preceding day.

## Exact alert source and calculation

The deployed worker's `/app/app/workers/tasks.py`, task `operations.notifications`, lines 751–775, generates the message at line **768**. The repository counterpart is `app/workers/tasks.py:768`. A copy of the deployed file is attached as `deployed-app-workers-tasks.py.txt`; this avoids relying on the dirty local checkout as evidence of production behavior.

Its exact predicates are:

```sql
SELECT count(*) FROM data_quality_issues
WHERE resolved_at IS NULL AND severity IN ('high', 'critical');
SELECT count(*) FROM ott_evidence WHERE status = 'FAILED';
```

`NotificationService.notify(message, 'info', 'daily-health-summary', 1380)` fans out to Discord, Telegram and email. The 1,380-minute cooldown is 23 hours. Beat schedules `operations.notifications` every 86,400 seconds, rather than at a fixed wall-clock time. Source: `deployed-app-workers-celery_app.py.txt:95`, and `deployed-app-services-notification_service.py.txt:12` and `:34`. Discord uses the configured bot endpoint, otherwise a webhook; this investigation did not send a notification or expose credentials. Discord's saved `last_notified_at` confirms delivery, whereas a log row with a null value does not establish delivery. Recent Discord and email succeeded; Telegram delivery timestamps were null.

The summary does not deduplicate movies, distinguish rejected/superseded evidence, filter by date, check whether a retry is due, or inspect the success of the underlying research. A Celery task returning `already_running` can count as successful execution while doing no research.

## All 75 serious issues

Every issue is severity **high**; there are **zero critical** issues in this count. All 75 refer to existing movies, covering **48 distinct movies**. There are no repeated open rows with the same movie/type in this result. However, **27 movies have both conflict types**, producing 27 overlapping issue counts.

- **27 `ott_conflicting` rows:** the lifecycle check sees the movie's latest source-less queue/evidence row in `CONFLICTING` state. Their details are eligibility labels rather than a description of competing facts. The same issue type can also be maintained by reconciliation.
- **48 `ott_conflicts` rows:** the general health check finds *any* `ott_evidence` row with status `CONFLICTING` for the movie. It does not exclude `rejected_at` or `superseded_by_id`, and has no freshness condition.

Detector source: `deployed-app-services-operations.py.txt:201` and `:268`. `_issue()` deduplicates by movie/person/type and unresolved status, explaining why the two names remain separate. `ReleaseStatusService.latest_evidence()` selects source-less evidence, ordered by `updated_at` then ID; it does not mean the newest source-backed finding.

All serious issues were first inserted on **20–21 September Singapore time**. `created_at` is their first recorded detection timestamp, not a last-detected timestamp. The database has no dedicated `last_detected_at`. `updated_at` is not reliable evidence of recent scans: the model declares `server_onupdate` without demonstrating an installed database update trigger, and many changed records retain their creation timestamp. This report does not infer inactivity from `updated_at` alone.

Current movie eligibility: **39 TOO_OLD**, **4 ELIGIBLE**, **5 CONFIRMED**. The issue-row distribution is 62, 7 and 6 respectively. The 48 source-less queue statuses are 27 CONFLICTING, 16 TOO_OLD, 4 CONFIRMED and 1 POSSIBLE. Each of the 48 still has conflicting evidence stored, so most are unresolved historical source disagreements rather than new daily incidents.

**Four confirmed detector false positives:** Kenatha Kanom (6242), Ramani Kalyanam (6350), Ugly Story (6353), Hushar Pittalu (12336). Their source-less queues are CONFIRMED; every remaining `CONFLICTING` source row is already rejected. Nevertheless, `ott_conflicts` counts those rejected rows. These four issues should not represent actionable disagreement under the reconciliation policy.

The remaining **44 movies** retain at least one unrejected, unsuperseded conflicting row. That establishes unresolved stored evidence; it does not prove every competing historical date is currently valid. Verifying factual premiere dates requires a separate source review. The reconciliation code groups facts by platform and availability type, separates platform evidence from dates, and treats competing credible dates as conflict. The broad health detector also sees old conflict rows even after canonical data has become usable.

Concrete disagreements:

- Movie 121, Oru Vadakkan Velicham: ManoramaMAX evidence claims July 11 versus July 15. Another roundup date was explicitly suppressed because it was the article publication date. Canonical platform remains available with no premiere date.
- Movie 12384, Love Seasons: stored Prime Video evidence claims August 27 versus August 30. The public page displays August 30 despite continuing conflict. The owner-supplied source-less dated evidence also participates in the queue lookup, so this is not a clean separation between queue bookkeeping and factual provenance.

`all-75-issues.csv` lists every issue ID, movie ID, title, type, severity, first detection timestamp, detail, current eligibility, queue status, stored conflicts and current platforms. The complete original issue objects are in `snapshot.json`; competing evidence is in `per-movie.json` and `snapshot.json`. A human-readable list of all 75 is appended below.

## All 44 failed OTT research items

There are **44 evidence rows for 44 distinct movies**, with no duplicate movies and no overlap with the 48 serious-issue movies. Every failed row has the same recorded error:

```text
Client error '432 ' for url 'https://api.tavily.com/search'
For more information check: https://developer.mozilla.org/en-US/docs/Web/HTTP/Status/432
```

All failed rows have null `platform`, `source_url` and `research_run_id`. These failures occurred at the search-provider stage before a platform could be identified; they are not failures of 44 individual streaming platforms. Current canonical platforms are supplied separately in the CSV.

Recorded last-check/failure proxies range from **12 September 00:06 to 21 September 00:28 Singapore time**. There is no dedicated last-failure timestamp on these rows; `last_checked` is the proxy because the failure branch sets it. These are approximately 18–27-day-old failures, not 44 new failures today.

- **34 rows have attempts=1**, with no repeat attempt recorded in that counter.
- **10 rows have attempts=2**, with one repeat attempt recorded.
- Attempts is a lifetime research-attempt counter, not a Celery retry counter or a complete attempt history. The CSV's `repeat_attempts_recorded = attempts - 1` must be interpreted with that limitation.
- **34 are ELIGIBLE and overdue** for their stored `next_check`.
- **10 are COOLDOWN**, with future checks on 12–20 October Singapore time.
- All 44 remain the selected source-less FAILED queue row.
- **28 have newer POSSIBLE/CONFIRMED source-backed evidence**. The FAILED label therefore does not mean those movies have no later research at all. It remains stale queue history alongside newer findings.
- **21 have canonical platform rows; 23 have none. None of the 44 has a canonical OTT release date**, and none has an India subscription/free/ads canonical date usable by the calendar.

`all-44-failures.csv` contains each movie/evidence ID, title, language, null failed-platform field, current canonical platforms, full error, attempt/repeat counts, last-failure proxy, next check and eligibility. Full original records are in `snapshot.json`. A human-readable list of all 44 is appended below.

## Root-cause categories and integration health

For the **44 counted failures**, the confirmed category is **API quota / provider plan-limit exhaustion: 44**. Recorded network errors, HTTP 429 short-term rate limiting, missing-data failures, crawler failures, parsing failures and database errors: **zero in these 44 records**. This does not certify that those categories never occur elsewhere.

[Tavily's official error reference](https://help.tavily.com/articles/8645538886-understanding-http-errors) identifies HTTP 432 as plan-limit exhaustion and distinguishes it from HTTP 429 rate limiting. A single documented, authenticated **GET /usage** returned HTTP 200 at approximately 00:24 Singapore time, without running search or consuming research credits:

- Account plan: Researcher.
- Plan usage: **1,000 / 1,000**.
- Search usage: **1,000**; other research/extract/crawl/map usage fields: zero.
- Pay-as-you-go usage: zero; its limit was null.
- API-key usage: 1,000; its limit was null.

Evidence: `tavily-usage.json`; endpoint documentation: [Tavily Usage](https://docs.tavily.com/documentation/api-reference/endpoint/usage). This confirms credentials/network access for the usage endpoint, and current plan exhaustion. A search probe was not run.

The application's ledger says October **23 / 800**, September **285 / 800**. Local application budgeting therefore cannot guarantee account headroom. The evidence does not establish who consumed the other credits, whether the key is shared, or all historical billing-cycle boundaries.

Other integration findings, separate from the 44-row category:

- TMDB metadata requests recently returned HTTP 200 and catalogue reconciliation reported zero errors in the inspected batch.
- `tmdb_justwatch` provider health is **QUOTA_EXHAUSTED**. Its last success was 8 October at 17:46 Singapore time. Daily intelligence processed 50 movies with all 50 returning QUOTA_EXHAUSTED and zero evidence. Logs explicitly describe an exhausted configured request budget, not a provider-wide TMDB outage.
- Streaming Availability and Watchmode are DISABLED. OTTplay and the separate JustWatch refresh adapter are disabled/unconfigured; scheduled tasks return successfully without performing integration work.
- Catalogue audit is PAUSED, with its last batch stopped QUOTA_EXHAUSTED and processed zero.
- Gold-set publication gate is BLOCKED: 115 cases, zero verified, target 100, automatic publication disabled. This is a quality gate, not one of the 44 failures.

No external account settings were changed, and no paid plan change is recommended without first deciding the intended budget and ownership.

## Celery, job status and automatic retries

API, frontend, worker, beat, PostgreSQL and Redis containers reported healthy. Beat logs show the half-hourly research and 15-minute data-health tasks being dispatched; worker logs show health scans completing. Container health and Celery SUCCESS do not establish data-pipeline progress.

Read-only Celery `inspect active`, `reserved` and `scheduled`, each with a five-second timeout, found one online worker and **empty lists**. At the same time, three durable research runs retain active keys and RUNNING status:

- `ba005da9-b437-4203-a736-aab39cff2fbb`, `scheduled:ott_research`, started **2 October 00:02:38 Singapore**.
- `d8f9c2b4-c7d1-4598-8c53-29548780334f`, `scheduled:ott_research_daily`, started **2 October 03:00 Singapore**.
- `2e82d84a-d1bf-48bf-bfee-9f875a84cd41`, `scheduled:ott_research_weekly`, started **4 October 04:00 Singapore**.

They have no completion time, errors or batch details. Recent half-hourly tasks repeatedly return `skipped: already_running` for the first run, in milliseconds. Daily scheduling also encounters its retained key. `create_run()` accepts any existing active key without a lease expiry or worker-liveness check.

**Automatic retries are not currently working end to end.** The per-item policy persists `next_check`; failure delay is normally capped exponential days, overridden by theatrical age to 7, 14 or 30 days. The batch includes due FAILED source-less rows only for ELIGIBLE movies in supported Indian languages. Before selection it applies daily and monthly app budgets. However, all three entry points are blocked before this batch can run, so the 34 overdue rows are not retried.

Provider exceptions caught inside the batch are stored as FAILED and committed; they do not reach Celery's exception autoretry. Task-level exceptions have Celery backoff/max_retries=3, but an `already_running` return is a success and does not retry. The global task-success handler updates `last_success_at` and clears the operation error even for skipped results, masking this state.

There are also **11 RESEARCHING evidence rows** with old/null checks and no active Celery task observed. RESEARCHING is excluded from the batch status list and can prevent another queue row from being created. These are additional stuck-state indicators, outside the quoted 44.

Confirmed mechanism: durable active keys block scheduled research, and provider account quota is exhausted. **The event that originally stranded the three runs is not proven.** A bounded log query around the first run's start returned no retained matching entries. The task cleanup code lacks a rollback before querying the parent after an exception; a database transaction error could defeat cleanup, and process interruption could also bypass it. Those are implementation risks and hypotheses, not confirmed incident causes. The failure signal only associates run IDs for selected task names and does not recover these scheduled OTT parents. Full historical worker logs and task-ID linkage would be needed to establish the original trigger.

Evidence: `jobs.json`, `extra.json`, `worker-relevant.log`, `beat-relevant.log`, deployed task/research/Celery sources. Log inspection used bounded tails (worker up to 20,000 lines, beat up to 6,000), so absence in those samples is not proof of absence across all historical logs.

## Historical trend

Saved Discord deliveries show an earlier increase followed by a decline and a plateau. Dates below are Singapore dates; only persisted delivered records are used.

- 12 September: 0 serious / 10 failed.
- 19 September: 0 / 79, the highest failed count in the retrieved delivery history.
- 20 September: 44 / 54.
- 22 September: 92 / 58, the highest serious count in the retrieved history.
- 23 September: 86 / 56.
- 26 September: 86 / 48.
- 27 September: 82 / 47.
- 28 September: 82 / 45.
- 29 September: 82 / 44.
- 2 and 3 October, then 5–8 October: **75 / 44**.

Serious issues are down **17** from the observed 92 peak. Failures are down **35** from the observed 79 peak and flat at 44 since 29 September. Some days have no retained delivery; no missing-day count is invented. The plateau is consistent with stale/conflict persistence and blocked retries; it is not proof of recovery. `daily-history.csv` includes every retrieved historical report and delivery timestamp.

## Live website impact

All **92 affected movies** have FULL public visibility. Failure and issue tables do not themselves hide movie pages or remove title-search results.

Eight public GET checks returned HTTP 200: four movie-detail APIs, two movie HTML pages, one title-search API and its HTML route. Sampled detail responses all reported `repair_queued: false`; no repair task was triggered. The HTML responses were the SPA shell, so they establish route reachability rather than a complete visual browser test.

- **Swapnasundari (5):** public detail and search both return it; platform list and release date are empty. This is a confirmed public completeness problem, not a proven false availability statement.
- **Oru Vadakkan Velicham (121):** public detail displays ManoramaMAX with no OTT date, consistent with conflicting source dates.
- **Kenatha Kanom (6242):** public detail displays JioHotstar / 16 June 2026 despite its false-positive historical conflict alert.
- **Love Seasons (12384):** public detail displays Prime Video / 30 August 2026 despite unresolved competing date evidence. This deserves factual review; this investigation does not declare either date correct.

For all 48 serious-issue movies, canonical platform rows exist; **43 have no canonical date** and **5 have dated canonical rows**. The four rejected-only conflict movies retain confirmed dates; the fifth is Love Seasons with a live disagreement.

For the 44 failed movies, **23 lack canonical platforms** and **all 44 lack canonical dates**. Newer source findings for 28 have not necessarily produced usable public availability. These gaps can reduce OTT/platform-filter discovery and recent/upcoming OTT sections, even though title search and pages remain accessible.

Deployed calendar code uses a stored India subscription/free/ads OTT date and nonblank provider, regardless of canonical verification/confidence state; its separate evidence fallback excludes conflicting/rejected/superseded findings and requires inspection/confidence thresholds. Thus no canonical date from the 44 failed movies can contribute a calendar entry. Forty-three serious-issue movies likewise have no canonical dated contribution, although separate valid source evidence could still supply one. A missing canonical date alone does not prove complete calendar absence. The five dated serious-issue movies can qualify when their dates fall within the requested period. Love Seasons' disputed stored date is not automatically suppressed by its conflict alert.

No full browser visual pass or every movie/calendar period was tested. Incomplete stored data and sampled public behavior are confirmed; the correct real-world OTT availability for every movie remains to be established by authoritative sources.

A final bounded SELECT reproduced the deployed public evidence fallback predicate across all 92 movies (`calendar-evidence.json`). **Six FAILED movies still have a date eligible for that fallback:** Ego Raman (6), Kolahalamedu (138), Karaa (6207), Trikala: Script of God (6347), Hai Jawani Toh Ishq Hona Hai (6496), and The Great Grand Superhero: Aliens Ka Aagman (6501). Their dates range from May to August 2026. Consequently **38 of the 44 failed movies lack both a canonical date and a qualifying fallback date**; the other six can still contribute historical calendar/detail dates despite the failed queue status.

Among serious-issue movies, five additional movies with no canonical date have a qualifying fallback date: Little Miss Rawther (2759), Parannu Parannu Parannu Chellan (5184), Thamma (5781), Baaghi 4 (5829), and Housefull 5 (5909). Four of the five canonical-dated movies also have qualifying evidence. In total **38 of the 48 serious-issue movies lack both canonical and qualifying fallback dates**. All qualifying affected dates found in this audit are historical, before October 2026; they establish no current/upcoming October calendar contribution. This evaluates stored eligibility, not the factual correctness of the dates or an end-to-end calendar response. Both CSVs include fallback counts and date ranges.

## Immediate attention and permanent fixes

Priority 1: restore trustworthy research progress after planning an authorized repair. The three stale active-key locks and exhausted Tavily account currently block recovery. Treat skip/budget exhaustion as a degraded business outcome in monitoring rather than a clean successful research run. Also triage the 11 stuck RESEARCHING rows.

Priority 2: review **Love Seasons** because a disputed premiere date is publicly displayed; review currently ELIGIBLE conflict movies **121, 5781 (Thamma), 6507 (Chand Mera Dil), 6600 (Border 2)** and recent/user-requested overdue failures. Remove the four rejected-only alerts from actionable reporting through detector correction, preserving their historical evidence.

Recommended permanent changes, not implemented:

1. Add expiring run leases, heartbeat/task-ID linkage and recovery based on confirmed worker liveness. Terminalization must be idempotent, use rollback/new session after database failures, and cover scheduled OTT tasks in failure handling. Make skip/blocked outcomes visible separately from success.
2. Represent provider quota, rate limiting, auth, network and parsing failures with typed outcomes. The deployed Tavily adapter currently returns a quota sentinel as a result object; the batch should intercept it before source inspection/recording. Prevent exhausted-provider retries until a reset/headroom check; do not turn quota into missing-data or source evidence.
3. Reconcile local credits with account/key usage and define shared-key ownership. Provider credits and app reservations are different ledgers. Apply provider circuit/budget health consistently across research paths and expose exhausted optional integrations.
4. Collapse the overlapping conflict checks into one actionable movie/fact condition. Ignore rejected and superseded evidence; distinguish a current unresolved disagreement from historical provenance. Avoid source-less factual evidence being mistaken for queue state.
5. Record explicit last_detected_at, last_attempt_at, last_failed_at, structured error code and attempt history. Keep dedicated queue state separate from immutable evidence; provide an expiry/recovery path for RESEARCHING.
6. Report unique affected movies, new/resolved issues, overdue retries, stale run age, blocked providers, public data completeness and reporting gaps, in addition to raw historical counts.
7. Define a consistent publication policy for disputed dates across cards, detail and calendar. Preserve known platform availability when only the premiere date is disputed; do not invent dates. Validate manually confirmed evidence and quality gates before broad automatic publication.

## Safe recovery strategy — proposed only

1. Preserve a fresh snapshot and identify ownership/task IDs for the three runs and 11 RESEARCHING rows. Repeat active/reserved/scheduled inspection and check broker/database activity before declaring each orphaned.
2. Apply and validate lease/cleanup, quota handling and detector fixes in an isolated environment. Add tests for worker loss, failed transactions, quota sentinels, rejected conflicts, and read-only public behavior.
3. Confirm Tavily billing/reset/key headroom and intended budget without automatically buying credits. Resolve the local configured TMDB/JustWatch budget deliberately; do not blindly enable disabled providers.
4. After separate authorization, use small, auditable transactions to terminalize only verified orphan runs and release their keys; recover only verified stuck queue items. Preserve failure/evidence records, manual locks and provenance. Do not delete the 44 failures or mass-clear conflicts.
5. Once quota and code handling are ready, run a tiny bounded canary through the approved research path. Prefer a recent requested movie, enforce credit limits, and compare before/after evidence, canonical availability, public detail and calendar behavior. Avoid bulk jobs and container restarts as a recovery shortcut.
6. Let the normal schedule resume under monitored limits. Confirm actual processed items and retry attempts, not just Celery SUCCESS. Re-scan the four rejected-only false positives with the corrected detector, then review remaining conflicts individually. Require decreasing overdue/stale counts and consistent public data before declaring recovery.

No part of this strategy was executed.

## Record appendices

The following lists are generated directly from the snapshot. Timestamps include timezone offsets. CSV files retain fuller machine-readable fields and the JSON files preserve original records.

### All 75 serious issues

- Issue **471082**, movie **121**, Oru Vadakkan Velicham - A Northern Light — ott_conflicting; high; detected 2026-09-20T00:01:06.501155+08:00; eligibility ELIGIBLE; queue CONFLICTING; detail: Eligible.
- Issue **471087**, movie **12384**, Love Seasons — ott_conflicting; high; detected 2026-09-20T00:02:24.627655+08:00; eligibility CONFIRMED; queue CONFLICTING; detail: Confirmed OTT information available.
- Issue **472752**, movie **6600**, Border 2 — ott_conflicting; high; detected 2026-09-20T06:53:26.864183+08:00; eligibility ELIGIBLE; queue CONFLICTING; detail: Eligible.
- Issue **472753**, movie **6507**, Chand Mera Dil — ott_conflicting; high; detected 2026-09-20T06:53:27.005698+08:00; eligibility ELIGIBLE; queue CONFLICTING; detail: Eligible.
- Issue **472754**, movie **5184**, Parannu Parannu Parannu Chellan — ott_conflicting; high; detected 2026-09-20T06:53:35.351605+08:00; eligibility TOO_OLD; queue CONFLICTING; detail: Manual research only.
- Issue **472756**, movie **5687**, Brahma Anandam — ott_conflicting; high; detected 2026-09-20T06:53:46.091285+08:00; eligibility TOO_OLD; queue CONFLICTING; detail: Manual research only.
- Issue **472757**, movie **5587**, Kanya Kumari — ott_conflicting; high; detected 2026-09-20T06:53:46.483236+08:00; eligibility TOO_OLD; queue CONFLICTING; detail: Manual research only.
- Issue **472758**, movie **6003**, Superboys of Malegaon — ott_conflicting; high; detected 2026-09-20T06:53:50.126223+08:00; eligibility TOO_OLD; queue CONFLICTING; detail: Manual research only.
- Issue **472760**, movie **5909**, Housefull 5 — ott_conflicting; high; detected 2026-09-20T06:53:50.293970+08:00; eligibility TOO_OLD; queue CONFLICTING; detail: Manual research only.
- Issue **472766**, movie **4203**, The Boys — ott_conflicting; high; detected 2026-09-20T06:54:05.989328+08:00; eligibility TOO_OLD; queue CONFLICTING; detail: Manual research only.
- Issue **472767**, movie **4359**, Parakramam — ott_conflicting; high; detected 2026-09-20T06:54:11.804786+08:00; eligibility TOO_OLD; queue CONFLICTING; detail: Manual research only.
- Issue **472768**, movie **4434**, Mercy Killing — ott_conflicting; high; detected 2026-09-20T06:54:12.691432+08:00; eligibility TOO_OLD; queue CONFLICTING; detail: Manual research only.
- Issue **472772**, movie **4894**, Bagheera — ott_conflicting; high; detected 2026-09-20T06:54:22.271633+08:00; eligibility TOO_OLD; queue CONFLICTING; detail: Manual research only.
- Issue **472773**, movie **2814**, Valatty — ott_conflicting; high; detected 2026-09-20T06:54:29.472407+08:00; eligibility TOO_OLD; queue CONFLICTING; detail: Manual research only.
- Issue **472774**, movie **2759**, Little Miss Rawther — ott_conflicting; high; detected 2026-09-20T06:54:29.830598+08:00; eligibility TOO_OLD; queue CONFLICTING; detail: Manual research only.
- Issue **472775**, movie **2880**, Boomerang — ott_conflicting; high; detected 2026-09-20T06:54:30.389488+08:00; eligibility TOO_OLD; queue CONFLICTING; detail: Manual research only.
- Issue **472776**, movie **2841**, Anuragam — ott_conflicting; high; detected 2026-09-20T06:54:30.584004+08:00; eligibility TOO_OLD; queue CONFLICTING; detail: Manual research only.
- Issue **472780**, movie **3623**, Rosh — ott_conflicting; high; detected 2026-09-20T06:54:45.741435+08:00; eligibility TOO_OLD; queue CONFLICTING; detail: Manual research only.
- Issue **472782**, movie **1804**, Ela Veezha Poonchira — ott_conflicting; high; detected 2026-09-20T06:54:54.536086+08:00; eligibility TOO_OLD; queue CONFLICTING; detail: Manual research only.
- Issue **472783**, movie **1697**, Nalla Samayam — ott_conflicting; high; detected 2026-09-20T06:54:54.740097+08:00; eligibility TOO_OLD; queue CONFLICTING; detail: Manual research only.
- Issue **472785**, movie **2242**, F3: Fun and Frustration — ott_conflicting; high; detected 2026-09-20T06:55:06.507077+08:00; eligibility TOO_OLD; queue CONFLICTING; detail: Manual research only.
- Issue **472786**, movie **2209**, Thank You — ott_conflicting; high; detected 2026-09-20T06:55:06.955083+08:00; eligibility TOO_OLD; queue CONFLICTING; detail: Manual research only.
- Issue **472787**, movie **2167**, Crazy Fellow — ott_conflicting; high; detected 2026-09-20T06:55:07.174186+08:00; eligibility TOO_OLD; queue CONFLICTING; detail: Manual research only.
- Issue **472790**, movie **2636**, Love 360 — ott_conflicting; high; detected 2026-09-20T06:55:15.988331+08:00; eligibility TOO_OLD; queue CONFLICTING; detail: Manual research only.
- Issue **472791**, movie **838**, Djibouti — ott_conflicting; high; detected 2026-09-20T06:55:19.714499+08:00; eligibility TOO_OLD; queue CONFLICTING; detail: Manual research only.
- Issue **472792**, movie **1313**, G-Zombie — ott_conflicting; high; detected 2026-09-20T06:55:27.651337+08:00; eligibility TOO_OLD; queue CONFLICTING; detail: Manual research only.
- Issue **472793**, movie **1305**, Kapatadhaari — ott_conflicting; high; detected 2026-09-20T06:55:28.393110+08:00; eligibility TOO_OLD; queue CONFLICTING; detail: Manual research only.
- Issue **477267**, movie **121**, Oru Vadakkan Velicham - A Northern Light — ott_conflicts; high; detected 2026-09-20T20:43:31.383341+08:00; eligibility ELIGIBLE; queue CONFLICTING; detail: .
- Issue **477522**, movie **838**, Djibouti — ott_conflicts; high; detected 2026-09-20T21:28:31.381879+08:00; eligibility TOO_OLD; queue CONFLICTING; detail: .
- Issue **477578**, movie **1305**, Kapatadhaari — ott_conflicts; high; detected 2026-09-20T21:58:31.381904+08:00; eligibility TOO_OLD; queue CONFLICTING; detail: .
- Issue **477580**, movie **1313**, G-Zombie — ott_conflicts; high; detected 2026-09-20T21:58:31.381904+08:00; eligibility TOO_OLD; queue CONFLICTING; detail: .
- Issue **477614**, movie **1697**, Nalla Samayam — ott_conflicts; high; detected 2026-09-20T22:13:31.381904+08:00; eligibility TOO_OLD; queue CONFLICTING; detail: .
- Issue **477801**, movie **1804**, Ela Veezha Poonchira — ott_conflicts; high; detected 2026-09-20T22:28:31.385621+08:00; eligibility TOO_OLD; queue CONFLICTING; detail: .
- Issue **477839**, movie **2167**, Crazy Fellow — ott_conflicts; high; detected 2026-09-20T22:43:31.381896+08:00; eligibility TOO_OLD; queue CONFLICTING; detail: .
- Issue **477842**, movie **2171**, GodFather — ott_conflicts; high; detected 2026-09-20T22:43:31.381896+08:00; eligibility TOO_OLD; queue TOO_OLD; detail: .
- Issue **477866**, movie **2209**, Thank You — ott_conflicts; high; detected 2026-09-20T22:43:31.381896+08:00; eligibility TOO_OLD; queue CONFLICTING; detail: .
- Issue **477882**, movie **2242**, F3: Fun and Frustration — ott_conflicts; high; detected 2026-09-20T22:43:31.381896+08:00; eligibility TOO_OLD; queue CONFLICTING; detail: .
- Issue **477908**, movie **2327**, Bhediya — ott_conflicts; high; detected 2026-09-20T22:58:31.382248+08:00; eligibility TOO_OLD; queue TOO_OLD; detail: .
- Issue **477928**, movie **2524**, Runway 34 — ott_conflicts; high; detected 2026-09-20T23:13:31.382075+08:00; eligibility TOO_OLD; queue TOO_OLD; detail: .
- Issue **477939**, movie **2636**, Love 360 — ott_conflicts; high; detected 2026-09-20T23:13:31.382075+08:00; eligibility TOO_OLD; queue CONFLICTING; detail: .
- Issue **477991**, movie **2759**, Little Miss Rawther — ott_conflicts; high; detected 2026-09-20T23:28:31.382409+08:00; eligibility TOO_OLD; queue CONFLICTING; detail: .
- Issue **478011**, movie **2814**, Valatty — ott_conflicts; high; detected 2026-09-20T23:28:31.382409+08:00; eligibility TOO_OLD; queue CONFLICTING; detail: .
- Issue **478025**, movie **2841**, Anuragam — ott_conflicts; high; detected 2026-09-20T23:28:31.382409+08:00; eligibility TOO_OLD; queue CONFLICTING; detail: .
- Issue **478045**, movie **2880**, Boomerang — ott_conflicts; high; detected 2026-09-20T23:28:31.382409+08:00; eligibility TOO_OLD; queue CONFLICTING; detail: .
- Issue **478297**, movie **3399**, Sam Bahadur — ott_conflicts; high; detected 2026-09-20T23:58:31.381914+08:00; eligibility TOO_OLD; queue TOO_OLD; detail: .
- Issue **478299**, movie **3403**, Farrey — ott_conflicts; high; detected 2026-09-20T23:58:31.381914+08:00; eligibility TOO_OLD; queue TOO_OLD; detail: .
- Issue **478312**, movie **3497**, Fukrey 3 — ott_conflicts; high; detected 2026-09-20T23:58:31.381914+08:00; eligibility TOO_OLD; queue TOO_OLD; detail: .
- Issue **478319**, movie **3529**, Gadar 2 — ott_conflicts; high; detected 2026-09-21T00:13:31.382703+08:00; eligibility TOO_OLD; queue TOO_OLD; detail: .
- Issue **478332**, movie **3623**, Rosh — ott_conflicts; high; detected 2026-09-21T00:13:31.382703+08:00; eligibility TOO_OLD; queue CONFLICTING; detail: .
- Issue **478643**, movie **3928**, Swakaryam Sambhava Bahulam — ott_conflicts; high; detected 2026-09-21T00:28:31.382020+08:00; eligibility TOO_OLD; queue TOO_OLD; detail: .
- Issue **478658**, movie **4203**, The Boys — ott_conflicts; high; detected 2026-09-21T00:43:31.382153+08:00; eligibility TOO_OLD; queue CONFLICTING; detail: .
- Issue **478697**, movie **4359**, Parakramam — ott_conflicts; high; detected 2026-09-21T00:58:31.382480+08:00; eligibility TOO_OLD; queue CONFLICTING; detail: .
- Issue **478731**, movie **4434**, Mercy Killing — ott_conflicts; high; detected 2026-09-21T00:58:31.382480+08:00; eligibility TOO_OLD; queue CONFLICTING; detail: .
- Issue **478766**, movie **4655**, Stree 2 — ott_conflicts; high; detected 2026-09-21T01:32:10.651283+08:00; eligibility TOO_OLD; queue TOO_OLD; detail: .
- Issue **478768**, movie **4851**, Teri Baaton Mein Aisa Uljha Jiya — ott_conflicts; high; detected 2026-09-21T01:47:10.650403+08:00; eligibility TOO_OLD; queue TOO_OLD; detail: .
- Issue **478770**, movie **4856**, Zehan — ott_conflicts; high; detected 2026-09-21T01:47:10.650403+08:00; eligibility TOO_OLD; queue TOO_OLD; detail: .
- Issue **478773**, movie **4894**, Bagheera — ott_conflicts; high; detected 2026-09-21T01:47:10.650403+08:00; eligibility TOO_OLD; queue CONFLICTING; detail: .
- Issue **478777**, movie **5184**, Parannu Parannu Parannu Chellan — ott_conflicts; high; detected 2026-09-21T02:02:10.648509+08:00; eligibility TOO_OLD; queue CONFLICTING; detail: .
- Issue **478981**, movie **5587**, Kanya Kumari — ott_conflicts; high; detected 2026-09-21T02:32:10.647449+08:00; eligibility TOO_OLD; queue CONFLICTING; detail: .
- Issue **478984**, movie **5590**, Paradha — ott_conflicts; high; detected 2026-09-21T02:32:10.647449+08:00; eligibility TOO_OLD; queue TOO_OLD; detail: .
- Issue **479010**, movie **5687**, Brahma Anandam — ott_conflicts; high; detected 2026-09-21T02:32:10.647449+08:00; eligibility TOO_OLD; queue CONFLICTING; detail: .
- Issue **479027**, movie **5781**, Thamma — ott_conflicts; high; detected 2026-09-21T02:47:10.648606+08:00; eligibility ELIGIBLE; queue POSSIBLE; detail: .
- Issue **479031**, movie **5803**, Nishaanchi — ott_conflicts; high; detected 2026-09-21T02:47:10.648606+08:00; eligibility TOO_OLD; queue TOO_OLD; detail: .
- Issue **479035**, movie **5829**, Baaghi 4 — ott_conflicts; high; detected 2026-09-21T02:47:10.648606+08:00; eligibility TOO_OLD; queue TOO_OLD; detail: .
- Issue **479043**, movie **5909**, Housefull 5 — ott_conflicts; high; detected 2026-09-21T02:47:10.648606+08:00; eligibility TOO_OLD; queue CONFLICTING; detail: .
- Issue **479047**, movie **5999**, Crazxy — ott_conflicts; high; detected 2026-09-21T02:47:10.648606+08:00; eligibility TOO_OLD; queue TOO_OLD; detail: .
- Issue **479049**, movie **6003**, Superboys of Malegaon — ott_conflicts; high; detected 2026-09-21T03:02:10.647378+08:00; eligibility TOO_OLD; queue CONFLICTING; detail: .
- Issue **479052**, movie **6030**, Sky Force — ott_conflicts; high; detected 2026-09-21T03:02:10.647378+08:00; eligibility TOO_OLD; queue TOO_OLD; detail: .
- Issue **479074**, movie **6242**, Kenatha Kanom — ott_conflicts; high; detected 2026-09-21T03:02:10.647378+08:00; eligibility CONFIRMED; queue CONFIRMED; detail: .
- Issue **479204**, movie **6350**, Ramani Kalyanam — ott_conflicts; high; detected 2026-09-21T03:17:10.648823+08:00; eligibility CONFIRMED; queue CONFIRMED; detail: .
- Issue **479206**, movie **6353**, Ugly Story — ott_conflicts; high; detected 2026-09-21T03:17:10.648823+08:00; eligibility CONFIRMED; queue CONFIRMED; detail: .
- Issue **479321**, movie **6507**, Chand Mera Dil — ott_conflicts; high; detected 2026-09-21T03:32:10.647454+08:00; eligibility ELIGIBLE; queue CONFLICTING; detail: .
- Issue **479330**, movie **6600**, Border 2 — ott_conflicts; high; detected 2026-09-21T03:32:10.647454+08:00; eligibility ELIGIBLE; queue CONFLICTING; detail: .
- Issue **480748**, movie **12336**, Hushar Pittalu — ott_conflicts; high; detected 2026-09-21T13:43:36.398866+08:00; eligibility CONFIRMED; queue CONFIRMED; detail: .
- Issue **480767**, movie **12384**, Love Seasons — ott_conflicts; high; detected 2026-09-21T13:43:36.398866+08:00; eligibility CONFIRMED; queue CONFLICTING; detail: .

### All 44 failures

Each item below has failed-platform NULL and the full identical HTTP 432 error reproduced above. Attempts are research attempts; repeat count is attempts minus one, not Celery retries. Last failure is the last_checked proxy. Platforms shown are current canonical platforms, not the failed item's null platform.

- Evidence **5**, movie **5**, Swapnasundari — platforms: none stored; attempts 2 (repeat 1); last failure 2026-09-20T00:28:26.924768+08:00; next check 2026-09-27T00:28:29.498066+08:00; eligibility ELIGIBLE; overdue True.
- Evidence **6**, movie **6**, Ego Raman — platforms: none stored; attempts 1 (repeat 0); last failure 2026-09-18T00:28:26.060360+08:00; next check 2026-10-02T00:28:30.599958+08:00; eligibility ELIGIBLE; overdue True.
- Evidence **15**, movie **13**, The India Story — platforms: JioHotstar; ZEE5; attempts 2 (repeat 1); last failure 2026-09-21T00:28:26.076456+08:00; next check 2026-09-28T00:28:29.963671+08:00; eligibility ELIGIBLE; overdue True.
- Evidence **20**, movie **18**, Katukutu Buro — platforms: Hoichoi; attempts 2 (repeat 1); last failure 2026-09-20T00:28:26.924768+08:00; next check 2026-09-27T00:28:28.751110+08:00; eligibility ELIGIBLE; overdue True.
- Evidence **41**, movie **39**, Dastaar — platforms: none stored; attempts 2 (repeat 1); last failure 2026-09-20T00:28:26.924768+08:00; next check 2026-10-04T00:28:30.243883+08:00; eligibility ELIGIBLE; overdue True.
- Evidence **59**, movie **57**, Sarpanch — platforms: Chaupal Amazon Channel; attempts 1 (repeat 0); last failure 2026-09-12T00:06:40.102941+08:00; next check 2026-09-26T00:06:43.111375+08:00; eligibility ELIGIBLE; overdue True.
- Evidence **63**, movie **61**, Pinjar — platforms: none stored; attempts 1 (repeat 0); last failure 2026-09-12T00:06:40.102941+08:00; next check 2026-09-26T00:06:44.581868+08:00; eligibility ELIGIBLE; overdue True.
- Evidence **64**, movie **62**, Aajo Ardhangini — platforms: Hoichoi; attempts 1 (repeat 0); last failure 2026-09-12T00:06:40.102941+08:00; next check 2026-09-26T00:06:43.842009+08:00; eligibility ELIGIBLE; overdue True.
- Evidence **86**, movie **85**, Nevermind — platforms: none stored; attempts 1 (repeat 0); last failure 2026-09-12T00:06:40.102941+08:00; next check 2026-09-26T00:06:45.346159+08:00; eligibility ELIGIBLE; overdue True.
- Evidence **96**, movie **95**, Nagabandham: The Secret Treasure — platforms: Amazon Prime Video with Ads; Amazon Video; Prime Video; attempts 1 (repeat 0); last failure 2026-09-14T00:06:50.925531+08:00; next check 2026-09-28T00:06:57.307154+08:00; eligibility ELIGIBLE; overdue True.
- Evidence **132**, movie **131**, Normal — platforms: ManoramaMAX; attempts 1 (repeat 0); last failure 2026-09-14T00:06:50.925531+08:00; next check 2026-09-28T00:06:59.011183+08:00; eligibility ELIGIBLE; overdue True.
- Evidence **139**, movie **138**, Kolahalamedu — platforms: none stored; attempts 1 (repeat 0); last failure 2026-09-12T00:06:40.102941+08:00; next check 2026-09-26T00:06:46.079632+08:00; eligibility ELIGIBLE; overdue True.
- Evidence **153**, movie **152**, Aval — platforms: ManoramaMAX; attempts 1 (repeat 0); last failure 2026-09-16T00:02:17.849174+08:00; next check 2026-10-16T00:02:24.702350+08:00; eligibility COOLDOWN; overdue False.
- Evidence **156**, movie **155**, Kidilam Paru — platforms: ManoramaMAX; attempts 1 (repeat 0); last failure 2026-09-16T00:02:17.849174+08:00; next check 2026-10-16T00:02:25.450422+08:00; eligibility COOLDOWN; overdue False.
- Evidence **163**, movie **162**, Kalyanamaram — platforms: ManoramaMAX; attempts 1 (repeat 0); last failure 2026-09-17T00:28:26.060204+08:00; next check 2026-10-17T00:28:34.073706+08:00; eligibility COOLDOWN; overdue False.
- Evidence **6179**, movie **6178**, Karathey Babu — platforms: ZEE5; attempts 2 (repeat 1); last failure 2026-09-21T00:28:26.076456+08:00; next check 2026-09-28T00:28:28.428883+08:00; eligibility ELIGIBLE; overdue True.
- Evidence **6185**, movie **6184**, Hi :) — platforms: ZEE5; attempts 2 (repeat 1); last failure 2026-09-21T00:28:26.076456+08:00; next check 2026-09-28T00:28:27.688025+08:00; eligibility ELIGIBLE; overdue True.
- Evidence **6196**, movie **6195**, Nizhal — platforms: ZEE5; attempts 1 (repeat 0); last failure 2026-09-13T00:06:44.570023+08:00; next check 2026-09-27T00:06:51.609620+08:00; eligibility ELIGIBLE; overdue True.
- Evidence **6208**, movie **6207**, Karaa — platforms: none stored; attempts 1 (repeat 0); last failure 2026-09-13T00:06:44.570023+08:00; next check 2026-10-13T00:06:52.365718+08:00; eligibility COOLDOWN; overdue False.
- Evidence **6216**, movie **6215**, Breakfast: Accept the Reality — platforms: Amazon Prime Video with Ads; AP International South Cinema Amazon Channel; Prime Video; attempts 1 (repeat 0); last failure 2026-09-18T00:28:26.060360+08:00; next check 2026-10-18T00:28:33.576525+08:00; eligibility COOLDOWN; overdue False.
- Evidence **6228**, movie **6227**, Neelira — platforms: Amazon Prime Video with Ads; Prime Video; attempts 1 (repeat 0); last failure 2026-09-20T00:28:26.924768+08:00; next check 2026-10-20T00:28:31.757811+08:00; eligibility COOLDOWN; overdue False.
- Evidence **6338**, movie **6337**, Maa Inti Bangaram — platforms: JioHotstar; attempts 1 (repeat 0); last failure 2026-09-15T00:02:17.573020+08:00; next check 2026-09-29T00:02:22.938873+08:00; eligibility ELIGIBLE; overdue True.
- Evidence **6340**, movie **6339**, Kotha Malupu — platforms: Amazon Prime Video with Ads; Prime Video; attempts 1 (repeat 0); last failure 2026-09-20T00:28:26.924768+08:00; next check 2026-10-04T00:28:32.506303+08:00; eligibility ELIGIBLE; overdue True.
- Evidence **6348**, movie **6347**, Trikala: Script of God — platforms: none stored; attempts 1 (repeat 0); last failure 2026-09-20T00:28:26.924768+08:00; next check 2026-10-04T00:28:33.269563+08:00; eligibility ELIGIBLE; overdue True.
- Evidence **6349**, movie **6348**, Bheemseri — platforms: Amazon Video; attempts 1 (repeat 0); last failure 2026-09-20T00:28:26.924768+08:00; next check 2026-10-04T00:28:34.010896+08:00; eligibility ELIGIBLE; overdue True.
- Evidence **6364**, movie **6363**, Vikalpa — platforms: none stored; attempts 2 (repeat 1); last failure 2026-09-20T00:28:26.924768+08:00; next check 2026-10-20T00:28:34.750676+08:00; eligibility COOLDOWN; overdue False.
- Evidence **6378**, movie **6377**, G.O.A.T — platforms: none stored; attempts 1 (repeat 0); last failure 2026-09-12T00:06:40.102941+08:00; next check 2026-10-12T00:06:46.825327+08:00; eligibility COOLDOWN; overdue False.
- Evidence **6462**, movie **6461**, Awarapan 2 — platforms: Prime Video; attempts 2 (repeat 1); last failure 2026-09-21T00:28:26.076456+08:00; next check 2026-09-28T00:28:29.204590+08:00; eligibility ELIGIBLE; overdue True.
- Evidence **6480**, movie **6479**, Naina — platforms: none stored; attempts 2 (repeat 1); last failure 2026-09-21T00:28:26.076456+08:00; next check 2026-10-05T00:28:31.469436+08:00; eligibility ELIGIBLE; overdue True.
- Evidence **6488**, movie **6487**, Bharat Bhhagya Viddhaata — platforms: none stored; attempts 1 (repeat 0); last failure 2026-09-21T00:28:26.076456+08:00; next check 2026-10-05T00:28:32.219024+08:00; eligibility ELIGIBLE; overdue True.
- Evidence **6497**, movie **6496**, Hai Jawani Toh Ishq Hona Hai — platforms: none stored; attempts 1 (repeat 0); last failure 2026-09-21T00:28:26.076456+08:00; next check 2026-10-05T00:28:32.993182+08:00; eligibility ELIGIBLE; overdue True.
- Evidence **6502**, movie **6501**, The Great Grand Superhero: Aliens Ka Aagman — platforms: none stored; attempts 1 (repeat 0); last failure 2026-09-21T00:28:26.076456+08:00; next check 2026-10-05T00:28:33.766238+08:00; eligibility ELIGIBLE; overdue True.
- Evidence **6522**, movie **6521**, Krishnavataram Part 1: The Heart (Hridayam) — platforms: none stored; attempts 1 (repeat 0); last failure 2026-09-12T00:06:40.102941+08:00; next check 2026-10-12T00:06:47.549949+08:00; eligibility COOLDOWN; overdue False.
- Evidence **6635**, movie **6635**, Toxic — platforms: ZEE5; attempts 2 (repeat 1); last failure 2026-09-21T00:28:26.076456+08:00; next check 2026-09-28T00:28:30.708360+08:00; eligibility ELIGIBLE; overdue True.
- Evidence **13123**, movie **12396**, Paithallattam — platforms: Sun NXT; attempts 1 (repeat 0); last failure 2026-09-16T00:02:17.849174+08:00; next check 2026-09-30T00:02:19.368705+08:00; eligibility ELIGIBLE; overdue True.
- Evidence **13124**, movie **12397**, Dr. Bennat — platforms: ManoramaMAX; attempts 1 (repeat 0); last failure 2026-09-16T00:02:17.849174+08:00; next check 2026-10-16T00:02:23.171332+08:00; eligibility COOLDOWN; overdue False.
- Evidence **13152**, movie **12430**, Dial 1975 — platforms: none stored; attempts 1 (repeat 0); last failure 2026-09-15T00:02:17.573020+08:00; next check 2026-09-29T00:02:25.205462+08:00; eligibility ELIGIBLE; overdue True.
- Evidence **18753**, movie **12329**, Donga Naa Koduku — platforms: none stored; attempts 1 (repeat 0); last failure 2026-09-19T00:28:26.479902+08:00; next check 2026-09-26T00:28:30.829444+08:00; eligibility ELIGIBLE; overdue True.
- Evidence **18754**, movie **12330**, Sahaa - Life of Sanju — platforms: none stored; attempts 1 (repeat 0); last failure 2026-09-19T00:28:26.479902+08:00; next check 2026-09-26T00:28:30.085320+08:00; eligibility ELIGIBLE; overdue True.
- Evidence **18762**, movie **12355**, Last Man in Tower — platforms: none stored; attempts 1 (repeat 0); last failure 2026-09-19T00:28:26.479902+08:00; next check 2026-09-26T00:28:31.578162+08:00; eligibility ELIGIBLE; overdue True.
- Evidence **18763**, movie **12356**, Herland — platforms: none stored; attempts 1 (repeat 0); last failure 2026-09-19T00:28:26.479902+08:00; next check 2026-09-26T00:28:32.376102+08:00; eligibility ELIGIBLE; overdue True.
- Evidence **18765**, movie **12378**, America America 2 — platforms: none stored; attempts 1 (repeat 0); last failure 2026-09-19T00:28:26.479902+08:00; next check 2026-09-26T00:28:33.910698+08:00; eligibility ELIGIBLE; overdue True.
- Evidence **18766**, movie **12379**, Video — platforms: none stored; attempts 1 (repeat 0); last failure 2026-09-19T00:28:26.479902+08:00; next check 2026-09-26T00:28:34.674028+08:00; eligibility ELIGIBLE; overdue True.
- Evidence **18776**, movie **12467**, Mahaprabhu Jagannath — platforms: none stored; attempts 1 (repeat 0); last failure 2026-09-19T00:28:26.479902+08:00; next check 2026-09-26T00:28:33.141342+08:00; eligibility ELIGIBLE; overdue True.
