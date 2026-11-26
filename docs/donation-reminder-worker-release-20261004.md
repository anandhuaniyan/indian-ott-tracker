# Controlled donation reminder worker-only release — 4 October 2026

## FINAL EXECUTED WORKER REPAIR

**PRODUCTION RELEASE: PASS for worker deployment and targeted reminder delivery. FINAL STATUS: NEEDS ATTENTION for an unexplained movie-table audit fingerprint difference.** This section supersedes the earlier stopped attempts below. The latest user policy allowed API image changes after narrow compatibility checks and required a worker-specific override with no API pins.

### Deployment and isolation

- WORKER DEPLOYED: YES; no rebuild.
- PRE_WORKER_CONTAINER: `6b16414aa6b6ea14650199ff2ec12ea5e4804ea6ecf0446b448778cf5035dae3`.
- PRE_WORKER_IMAGE: `sha256:10c027fe626eff18bda91935ed87f29949c2ae2788813b486d7c97e9b424e4dc`.
- POST_WORKER_CONTAINER: `074440e698f6ad3b4cca61a9ce278f16c7407f58f49bb016a56b4e832aa29b53`.
- POST_WORKER_IMAGE: `sha256:20a9e807a86e6293911a6eebfe0f5a18e2d22206d61ceb605f9c7966346f8f30`.
- EXPECTED WORKER IMAGE: MATCH.
- API REPLACED/RESTARTED BY THIS TASK: NO.
- API ID BEFORE / AFTER deployment: unchanged `81a19b5900f76589e17233292cc5513387fb33f3f46b1850a1648d50c772eecb`; image `sha256:dff6bb8afa13752ea3cb29b8337f23a58d77874d2a711183ff8ab8322a4b9edc`.
- API external change during this execution: NO observed. The API was already the newer image when execution began, which was allowed by the revised policy.
- Frontend/beat/PostgreSQL/Redis/Cloudflared IDs unchanged: YES for every service.
- ENVIRONMENT PRESERVED / AUTH CONFIG UNCHANGED: YES. Corrected decoded comparisons found no differences before and after replacement. `.env` was not edited or copied.
- Worker health PASS; Celery connected to the production Redis broker and exposed queue `celery`. Production DB reachable. DONATION_REMINDER registry/template PASS. No reminder KeyError observed in the replacement worker.

The live API contract passed before replacement and again immediately before recovery: endpoint, EMAIL event/template identifiers, delivery-ID task argument, dedupe format and required DB columns. Persisted event-84 fields passed candidate template/recipient checks without processing during preflight. No migration, API/frontend/beat deployment, Git reconciliation or Cloudflare/DNS/tunnel change occurred.

The dry-run and executed Compose operation targeted only worker with --no-deps, --no-build and --pull never. Other containers were listed Running, not recreated. Actual identity comparisons confirm isolation.

### Exactly one recovery

REMINDER: `REM-13fe83843617479ca4e41d958be6`; EVENT: **84**; type CONTACT_EMAIL_DONATION_REMINDER.

- PRE: FAILED / attempt_count 6 / sent_at NULL; original template error. Still unchanged after worker startup and immediately before recovery.
- EVENT 84 RETRIED: YES.
- AUTHORIZED DELIVERY ATTEMPTS USED: **1 of maximum 1**.
- POST: **SENT / attempt_count 7 / sent_at 4 October 2026, 13:23:17 SGT**.
- SMTP INVOCATIONS: **1**.
- SMTP ACCEPTED: **YES**; normal `SMTP.send_message` returned no refused recipients.
- APPLICATION DELIVERY: **YES**, the existing durable event was marked SENT with sent_at and cleared error.
- NEW REMINDER / NEW OUTBOX REMINDER EVENT: **NO**. Both counts remain exactly one.
- DUPLICATE DELIVERY EVIDENCE: **NO** for this recovery: one application call, one observed SMTP invocation, one additional attempt, one existing event.
- COOLDOWN PRESERVED: YES; original request and timestamp remain intact.

The application's normal `ContactRequestNotificationService.deliver(84)` was invoked once inside the compatible worker runtime. No automatically retrying Celery task was enqueued. A process-local observer counted and forwarded the existing SMTP method without bypassing it or printing message/recipient values. Template assertions checked the intended account, voluntary/no-obligation wording, free access/no special privileges and `https://otttracker.in/donate`. No second delivery call was made. Transport acceptance does not independently prove receipt in the user's inbox.

### Data safety and unresolved audit warning

Before/after aggregate fingerprints match for confirmed contributions (one genuine row), support/audit records, users, game tables, schema revision and unrelated notification events. Reminder/report/contact request count remains 24 overall; reminder count remains one; donation count unchanged. No new donation/report/reminder was created.

Contact-request fingerprint changed: expected directly associated bookkeeping sets the original reminder's `outcome_email_status` to SENT through the service's existing `_sync_status` path; its request timestamp/cooldown remains unchanged.

**MOVIE DATA UNCHANGED: NOT PROVEN.** The movie-table aggregate fingerprint differs, while count remains 44,365. No rows were found with updated_at after the before-snapshot file timestamp; the latest movie updated_at read was 05:16:35 UTC, before deployment. Replacement worker logs did not show a movie task execution during the inspected interval. These observations do not establish the cause or actor of the fingerprint difference. No movie-writing command was issued by this task, and no speculative rollback/data correction was attempted. Treat the aggregate difference as unresolved, rather than claiming every unrelated row is unchanged.

Evidence: `tmp/reminder-release-20261004/worker-repair-data-before.json`, `worker-repair-data-after.json`, `event-84-one-recovery-result.json`, `worker-only-executed-before.txt`, `worker-only-executed-after.txt`, `worker-only-final-services.txt` and `live-smoke.json`. These contain no credentials or decoded PayNow payload. The single-attempt recovery script remains for audit and MUST NOT be rerun; its FAILED/six-attempt precondition now fails.

### Live checks

Homepage, /login, /admin/login, /donate, QR asset, Games, Request Movie, Search and /health all returned HTTP 200. Browser confirmed signed-in Donate with I have donated, private history and QR, rendered Games catalogue, Request Movie form and Search filters. No forms were submitted. Existing normal-user session redirected from /admin/login to homepage without console errors. No admin session was available, so **ADMIN BUTTON FEEDBACK: NOT CHECKED interactively**; current API's dated cooldown source and frontend alert handling were previously validated. No reminder button was pressed.

CORE SMOKE TEST: PASS. ADMIN LOGIN/PAYNOW PRESERVED: YES for observed behavior. QR local asset retains SHA256 `9fc9e8e1b7241b153bbc9af1f2fc8add6b1e70cf2b76ab55dbf0247d3805b0ba` and live asset returns 200. Infrastructure services healthy; Cloudflared running. Prior exact candidate worker testing and 56 backend/373 frontend passing checks remain applicable; no candidate or frontend was rebuilt.

### Durable worker startup and rollback

WORKER-ONLY DURABILITY: **YES**, finalized `ops/donation-reminder-20261004/worker.override.yml` pins only the corrected worker image. API PINNED BY WORKER OVERRIDE: **NO**. Standard `.env` mechanism retained. Resolved Compose configuration validates. Historical recovery files remain untouched.

Exact future **worker-only** startup command (no full-stack restart was executed):

```powershell
docker compose -p indian-ott-tracker -f docker-compose.yml -f ops/recovery-20261004/images.override.yml -f ops/donation-reminder-20261004/worker.override.yml up -d --no-deps --no-build --pull never --wait --wait-timeout 120 worker
```

Equivalent wrapper: `ops/donation-reminder-20261004/start-worker.ps1`. This sends no email. Add the worker override LAST to any independently reviewed future production startup/deployment file sequence that includes worker. Do not run the historical full-stack recovery script alone: it pins older independently managed API/frontend images as well as the old worker. This repair does not authorize that full-stack operation or add API pins to force a version.

ROLLBACK READY: **YES**. Immediate pre-release worker tag verified `otttracker-worker:rollback-reminder-20261004`. Exact worker-only rollback command, NOT executed:

```powershell
docker compose -p indian-ott-tracker -f docker-compose.yml -f ops/recovery-20261004/images.override.yml -f ops/donation-reminder-20261004/worker.override.yml -f ops/donation-reminder-20261004/rollback.override.yml up -d --no-deps --no-build --pull never --wait --wait-timeout 120 worker
```

Rollback restores only the immediate old worker and its known reminder incompatibility; it does not undo the accepted email or event delivery record. No rollback is warranted by worker startup/delivery, both successful.

**FINAL STATUS: worker repair and original reminder delivery successful; infrastructure healthy. NEEDS ATTENTION remains solely for the unresolved movie aggregate audit difference and the unperformed authenticated admin UI feedback check. No further delivery attempt is permitted or needed.**

## Latest authorized deployment attempt: STOPPED at final preflight

The task following the compatibility review explicitly authorized worker-only replacement and exactly one event-84 retry, with an absolute rule to stop if the accepted production baseline changed again. Fresh preflight detected another external API replacement. No deployment or retry was performed.

Accepted API baseline from the immediately preceding review was container `f3c0708a8167de8fe7625fd0d6dab2070074983471ce222d53dfb0d31af6ea5f`, image `sha256:2e46fab4d2fe7cb0a0a286bf2f92aa19942d058f0a84f5c1cbad00ca41ea5007`. The new API identity is recorded in `tmp/reminder-release-20261004/final-release-services-before.txt`. It differs in both container and image. No inference is made about the actor, authorization or compatibility of this latest external image. The previously reviewed current-baseline override is consequently stale for future full startup and must not be executed as a full-stack durability configuration.

New API container: `81a19b5900f76589e17233292cc5513387fb33f3f46b1850a1648d50c772eecb`. New API image: `sha256:dff6bb8afa13752ea3cb29b8337f23a58d77874d2a711183ff8ab8322a4b9edc`.

PRODUCTION RELEASE: **STOPPED**. RELEASE TYPE: worker-only requested, not executed.

- PRE_WORKER_CONTAINER / POST_WORKER_CONTAINER: unchanged `6b16414aa6b6ea14650199ff2ec12ea5e4804ea6ecf0446b448778cf5035dae3`.
- PRE_WORKER_IMAGE / POST_WORKER_IMAGE: unchanged `sha256:10c027fe626eff18bda91935ed87f29949c2ae2788813b486d7c97e9b424e4dc`.
- CANDIDATE IMAGE EXACT MATCH: YES, `sha256:20a9e807a86e6293911a6eebfe0f5a18e2d22206d61ceb605f9c7966346f8f30`. No rebuild.
- ROLLBACK READY: immediate old-worker tag identity remains correct; no rollback necessary.
- API unchanged versus accepted review: NO, externally replaced before inspection. API changed by this task: NO.
- Frontend/worker/beat/PostgreSQL/Redis/Cloudflared unchanged versus accepted review: YES.
- Service health: API/frontend/worker/beat/PostgreSQL/Redis HEALTHY; Cloudflared RUNNING.
- Event 84: same request `REM-13fe83843617479ca4e41d958be6`, same CONTACT_EMAIL_DONATION_REMINDER event, FAILED / attempts 6 / sent_at NULL. Original timestamp unchanged, active verified recipient still matches account. Previous sanitized error remains `'DONATION_REMINDER'`.
- RETRY PERFORMED: NO. AUTHORIZED RETRIES USED: 0 of 1 maximum.
- NEW REMINDER CREATED: NO. SMTP INVOCATIONS DURING RETRY: 0. SMTP ACCEPTED / APPLICATION DELIVERY CONFIRMED during this task: NO.
- DUPLICATE DELIVERY introduced by this task: NO.
- Cooldown, auth configuration, `.env`, confirmed donations, reports, movies, games and schema were not modified by this task. Fresh read-only snapshot saved in `tmp/reminder-release-20261004/final-release-db-before.json`.
- Environment/new API compatibility, admin UI, core smoke, before/after data comparison and durability finalization: NOT COMPLETED, stop gate reached before deployment.
- FUTURE STARTUP DURABLE: NO for this unexecuted repair. The last reviewed override preserves an API image that has now been superseded externally. No new full-stack startup command is represented as safe until this latest baseline is reviewed.

No production container was replaced/restarted by this task. No new email, reminder, report or contribution was created. Existing historical rollback artifacts remain intact. **FINAL STATUS: NEEDS ATTENTION — worker repair stopped under the explicit baseline-change rule, event 84 remains failed and unretried.**

**PRODUCTION RELEASE: STOPPED during fresh read-only preflight. No deployment or retry performed.**

The user's explicit non-negotiable stop gate applies: the API baseline changed unexpectedly since the completed configuration investigation. The new API was already running when this task first inspected production; this task did not replace it. The prepared worker-only override still pins the prior API image for future full startup, so it must not be used as a durable full-stack configuration until the new baseline is reviewed.

## Unexpected baseline change

Previously verified API container: `ef37023893e2782e57d47e801ca6dd9f3c4293e67bfa244dc254f9424696bf56`.

Previously verified API image: `sha256:e3e58cda0e9577a24c7da2bd8bfa1a54489b41de9dd67fca448b9feaf0d9cb06`.

Current API container found at preflight: `f3c0708a8167de8fe7625fd0d6dab2070074983471ce222d53dfb0d31af6ea5f`.

Current API image: `sha256:2e46fab4d2fe7cb0a0a286bf2f92aa19942d058f0a84f5c1cbad00ca41ea5007`.

No attempt was made to reconcile, overwrite or deploy API. The cause/authorization/content of this external replacement was not inferred.

## Worker and existing event

- Release type requested: WORKER ONLY.
- Pre-worker container: `6b16414aa6b6ea14650199ff2ec12ea5e4804ea6ecf0446b448778cf5035dae3`.
- Pre-worker image: `sha256:10c027fe626eff18bda91935ed87f29949c2ae2788813b486d7c97e9b424e4dc`.
- Post-worker container/image: unchanged; replacement NOT PERFORMED.
- Candidate identity MATCH: YES, `otttracker-worker:reminder-20261004` remains `sha256:20a9e807a86e6293911a6eebfe0f5a18e2d22206d61ceb605f9c7966346f8f30`.
- Immediate worker rollback tag MATCH: YES, `otttracker-worker:rollback-reminder-20261004` points to the current worker image above.
- No candidate rebuild performed.
- Original request: `REM-13fe83843617479ca4e41d958be6`.
- Event: 84; type CONTACT_EMAIL_DONATION_REMINDER.
- Pre-retry/current state: FAILED / attempts 6 / sent_at NULL; sanitized error `'DONATION_REMINDER'`.
- Original requested timestamp remains 4 October 2026 at 02:21:45 SGT; recipient matches the active verified account.
- New reminder created: NO.
- Retry performed: NO. Authorized processing retries used: ZERO of maximum one.
- SMTP acceptance/email delivered by this task: NO.
- Duplicate delivery introduced by this task: NO.
- Cooldown preserved: YES; request was not modified.

## Production preservation and health

API, frontend, worker, beat, PostgreSQL and Redis were HEALTHY; Cloudflared RUNNING at preflight. The API read-only snapshot reports the original `ott_tracker` database and unchanged PostgreSQL container identity. Frontend, worker, beat, PostgreSQL, Redis and Cloudflared identities match the preceding investigation. API differs from that earlier baseline but was not changed by this task.

Services changed by this task: NONE. API/frontend/beat/PostgreSQL/Redis/Cloudflared and worker were not restarted or recreated. Authentication, `.env`, schema, QR, donations and all other production data were not modified. Read-only fingerprint evidence from the current API is saved in `tmp/reminder-release-20261004/worker-release-before.json`.

The prior configuration investigation proved actual runtime equality and resolved the escaped-dollar comparison error. A fresh environment runtime probe was not performed after the new API baseline was discovered, because the explicit stop gate was already reached. Environment preserved by this task: YES, no changes. New-baseline compatibility/auth equality: not newly verified.

DONATION_REMINDER support: candidate previously PASS; running old worker still incompatible. Core live/auth/UI regression: NOT PERFORMED after the stop gate. Current live UI feedback was not tested, and the dated API improvement was not deployed by this task.

## Rollback and durability

Immediate worker rollback image is available and verified. Rollback is unnecessary because no replacement occurred. The reviewed worker-only rollback invocation is:

```powershell
docker compose -p indian-ott-tracker -f docker-compose.yml -f ops/recovery-20261004/images.override.yml -f tmp/reminder-release-20261004/worker-only.override.yml -f tmp/reminder-release-20261004/worker-only.rollback.yml up -d --no-deps --no-build --pull never --wait --wait-timeout 120 worker
```

It was NOT executed. No full-stack command should be executed using the current draft worker-only override: its API pin is stale relative to the newly observed API image. Future startup durable: **NO, release not executed and new baseline requires review**. An exact safe future startup command cannot be finalized until current API provenance/configuration is verified and the newest override preserves it. Historical artifacts and prepared overrides were not overwritten during this stopped task.

Next required work is read-only reconciliation of the new API identity/content/configuration with the last verified baseline, followed by a reviewed override that preserves the actual current API/frontend/beat. Resume worker release only with fresh safety gates; event 84 remains eligible for at most one separately executed recovery after worker compatibility is established and no prior acceptance is reconfirmed.

**FINAL STATUS: NEEDS ATTENTION. Infrastructure healthy; worker repair STOPPED on the required unexpected-baseline gate. Original reminder still failed and unretried.**

## CURRENT BASELINE REVIEW — read-only follow-up

**READY FOR WORKER-ONLY RELEASE: YES. No deployment or retry executed.** The current API is compatible with the existing tested worker candidate. It now supersedes the previous API baseline for the proposed worker-only release. The historical stopped release above remains accurate; this section resolves its compatibility/durability blocker.

CURRENT_API_CONTAINER: `f3c0708a8167de8fe7625fd0d6dab2070074983471ce222d53dfb0d31af6ea5f`.

CURRENT_API_IMAGE: `sha256:2e46fab4d2fe7cb0a0a286bf2f92aa19942d058f0a84f5c1cbad00ca41ea5007`.

PREVIOUS_API_IMAGE: `sha256:e3e58cda0e9577a24c7da2bd8bfa1a54489b41de9dd67fca448b9feaf0d9cb06`.

All current worker/frontend/beat/PostgreSQL/Redis/Cloudflared identities are unchanged from the immediately preceding preflight and listed above. API/frontend/worker/beat/PostgreSQL/Redis are healthy; Cloudflared running. Full identity evidence is `tmp/reminder-release-20261004/current-baseline-services.txt`.

### Exact API change classification

API_CHANGE_CLASSIFICATION: a newer application image containing the tested dated donation-cooldown improvement plus additive Instagram publishing models/migration. This is a source change, not merely a rebuild of identical source. Its actor/authorization cannot be inferred from these image/source comparisons. It does not contain a new Games/MovieCollection/authentication/outbox/task change relative to the previous API baseline.

API_CHANGED_FILES (non-secret runtime manifest comparison of old image and current container):

- `app/api/v1/donation_reports.py`: exactly the tested dated cooldown message and ZoneInfo import; no reminder creation/payload change.
- `app/models/__init__.py`: registers Instagram models.
- `app/models/instagram.py`: new Instagram post/OAuth model definitions.
- `alembic/versions/d06ccd035314_add_instagram_publishing_models.py`: additive Instagram tables/indexes only.
- `docs/donation-reminder-debug-20261004.md` and `docs/donation-reminder-production-release-20261004.md`: bundled documentation.
- `frontend/src/pages/Donate.test.jsx` and `tests/test_donation_reports.py`: bundled tests.

Application source files otherwise match the previous captured API tree, excluding bytecode/cache files. Runtime source comparison explicitly confirms support router, contact/email and Discord services, operations models, worker task definitions, session/user authorization, DB connection and settings are unchanged. `services/contact_requests.py` also matches the file installed in the tested worker candidate.

### Reminder/event contract

CURRENT_API_REMINDER_ENDPOINT: **PRESENT**, POST `/api/v1/admin/support/users/{user_id}/donation-reminder`.

The current source retains admin/same-origin authorization, active-account and verified-email requirements, seven-day persisted cooldown, rate limits, durable outbox creation and audit entry. The newer dated Singapore-time cooldown error is now present in current production API source. No production reminder button was clicked.

CURRENT_API_EVENT_TYPE: **CONTACT_EMAIL_DONATION_REMINDER**, internal template **DONATION_REMINDER**.

CURRENT_API_PAYLOAD_COMPATIBLE: **YES**. The task receives the persisted delivery ID; there is no new separate JSON payload schema. The worker loads RequestNotificationDelivery and ContactRequest. Event request_kind CONTACT_REQUEST, provider EMAIL, notification_type, request_id and dedupe key format remain unchanged. Recipient comes from the persisted request email. Current models/outbox columns match the worker's required contract.

EVENT_84_COMPATIBLE_WITH_CANDIDATE: **YES**. The real persisted event/request fields were read in a read-only DB transaction, held in memory and passed to a network-disabled, read-only disposable instance of the existing candidate. Only `_event` and `_message` were invoked; no deliver/enqueue/task method, SMTP transport or DB write was called. All checks passed: expected request/event ID/type/provider/kind, registered template, dedupe key, account identity, recipient selection, voluntary/no-special-access wording and correct `https://otttracker.in/donate` URL. Private recipient values and email body were not printed or saved. This validated actual persisted data without processing event 84.

### Environment and schema

CURRENT_API_ENVIRONMENT: **PASS**. All critical current API/worker runtime variables MATCH, including admin hash, DB/PostgreSQL, Redis, SMTP/operator email, Discord, session/signing secrets, environment mode and public base URL. The new draft Compose model was validated using decoded serialized values (not the earlier naive dollar-escaped comparison); API/worker mismatches: NONE. Existing `.env` remains unchanged and authoritative. The previous isolated actual-runtime probe remains applicable to the unchanged worker image/env_file mechanism.

SCHEMA_COMPATIBILITY: **PASS**. Current database revision is **d06ccd035314**, following **69b3c3a29ba6**. The externally applied new revision creates Instagram tables/indexes and a foreign key to movies; it does not alter existing outbox/contact/user/support/game/movie columns. The candidate does not need Instagram models to process donation reminders. Required persisted request/outbox columns were verified present. No migration or downgrade was performed during this investigation.

MIGRATION_REQUIRED for worker repair: **NO**.

WORKER_CANDIDATE_REBUILD_REQUIRED: **NO**. Candidate image still exactly `sha256:20a9e807a86e6293911a6eebfe0f5a18e2d22206d61ceb605f9c7966346f8f30`; no rebuild performed.

CURRENT_API_COMPATIBLE_WITH_WORKER_CANDIDATE: **YES** for the reviewed reminder/outbox contract. API_REPLACEMENT_REQUIRED: **NO**.

### New draft durability and worker-only rollback

NEW_DURABILITY_OVERRIDE: `tmp/reminder-release-20261004/current-baseline-worker-release.override.yml`.

PRESERVES_CURRENT_API: **YES**. It pins the current API image above, immediate current frontend `sha256:8e2f368d7e2c815456059562d0adeaef54e984aad72d7617a7bbbf5f0d9e03f9`, current beat `sha256:422ce5a2df9e00dbf0e5e5ad4608ebf402d90ec2e47ef08dbb4dd0ec7ae3a404`, and tested worker candidate by immutable ID. Existing recovery overrides continue to select original PostgreSQL/Redis images, network and volumes. No secret/environment override is added. Historical override files were not overwritten. **Do not use the older worker-only durability override that pins the previous API.**

Validated future worker-only release command, NOT EXECUTED:

```powershell
docker compose -p indian-ott-tracker -f docker-compose.yml -f ops/recovery-20261004/images.override.yml -f tmp/reminder-release-20261004/current-baseline-worker-release.override.yml up -d --no-deps --no-build --pull never --wait --wait-timeout 120 worker
```

For a separately reviewed future full-stack startup, use the same file order with the newest current-baseline override last. No full-stack startup is authorized/executed in this investigation. The established recovery override selects a migration-free API command; this command difference should be considered during any future full-stack restart rather than unexpectedly recreating API during the worker release.

WORKER_ROLLBACK_READY: **YES**. Existing immediate worker rollback tag remains correct. Exact worker-only rollback command, NOT EXECUTED:

```powershell
docker compose -p indian-ott-tracker -f docker-compose.yml -f ops/recovery-20261004/images.override.yml -f tmp/reminder-release-20261004/current-baseline-worker-release.override.yml -f tmp/reminder-release-20261004/worker-only.rollback.yml up -d --no-deps --no-build --pull never --wait --wait-timeout 120 worker
```

Both targeted commands select only worker and --no-deps; they cannot request recreation of API/frontend/beat through Compose dependencies. A later authorized release must still verify actual identities before and after execution.

### Unchanged data and authorization gate

EVENT_84_UNCHANGED: **YES**, FAILED / attempts 6 / sent_at NULL, same reminder request and original requested timestamp. Current baseline core fingerprints match the prior read-only snapshot from this same API baseline, including schema revision, users, movies, games, contributions, reports/contact requests, audit entries and unrelated notifications. Service identities match the beginning of this investigation. No new reminder/donation/report, no email sent, no production container or config/schema changed by this investigation.

PRODUCTION_CHANGED: **NO**.

All requested compatibility gates pass. **READY FOR WORKER-ONLY RELEASE: YES. NEXT STEP:** separately authorize the controlled worker-only release using the new current-baseline override, repeat fresh environment/event/identity gates, replace only worker, verify compatibility/health, then recover only existing event 84 at most once. Do not use an automatically retrying Celery invocation without ensuring the one-processing-attempt limit; the application's single-attempt delivery path can be used inside the compatible worker runtime. No release or retry is executed by this review.
