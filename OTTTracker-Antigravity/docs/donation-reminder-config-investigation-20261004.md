# Donation reminder configuration investigation — 4 October 2026

**AUTH CONFIG INVESTIGATION: PASS. No deployment or reminder retry performed.**

The earlier stop was a false-positive comparison: `docker compose config --format json` doubles dollar signs when rendering environment values. Comparing that escaped representation directly with Docker's runtime environment incorrectly reported a different ADMIN_PASSWORD_HASH. This investigation corrected that comparison and verified actual runtime behavior rather than assuming the rendering change was harmless.

## Equality and authoritative configuration

- Running API versus running worker ADMIN_PASSWORD_HASH: **MATCH**.
- Literal ADMIN_PASSWORD_HASH from the existing `.env` versus running API/worker: **MATCH**.
- Rendered Compose text versus running value: **DIFFERENT** as a serialized representation.
- Decoded Compose representation versus running value: **MATCH**.
- Actual isolated Compose-created container versus running worker: **MATCH** for every environment variable, including ADMIN_PASSWORD_HASH.
- Process-shell ADMIN_PASSWORD_HASH: **MISSING**; no competing shell value was present.

Authoritative config identified: **YES**. The established repository-root `.env`, ignored by Git, supplies the same intended authentication environment already in both running containers. It was last modified before these deployments. No competing current value or password rotation was found. Docker records the API creation with the base Compose file, and worker creation with base Compose plus the recovery image override. Both use `.env` through env_file. Base Compose has no explicit ADMIN_PASSWORD_HASH environment override; the recovery/release image overrides and recovery startup script do not replace this variable. The image patch contains code only and adds no environment instruction. This proves current source/runtime agreement; it does not invent provenance for an historical password change.

No secret values or secret fingerprints were printed, persisted in evidence, included in Dockerfiles or copied into this document. `.env` was neither edited nor copied. Values were held only in memory for comparisons.

## Runtime confirmation and other variables

A disposable separate Compose project used the tested worker candidate, existing standard env_file parsing, read-only filesystem, no network and no production volumes. Its environment was compared in memory with the current worker and emitted only variable-name classifications. The container was removed automatically. **All comparisons MATCH.** This includes database/PostgreSQL, Redis, session/signing secrets, SMTP, operator email, Discord secrets/endpoints, public URLs, environment mode and notification settings.

The initial rendered-model comparison listed image-default variables as MISSING (PATH, LANG, Python build/default variables and GPG_KEY). These are inherited from the base image, not lost at replacement. The actual runtime probe confirms they also MATCH. No additional critical mismatch exists. No NEW runtime configuration was introduced.

An experimental raw env_file override was not needed and was removed from the worker release plan. Standard parsing of the existing `.env` already preserves runtime values. No separate secret-bearing runtime file, password copying, image embedding or shell-secret override is required.

## Candidate and release scope

Worker-only release possible: **YES**. API replacement required to repair email delivery: **NO**. The API already creates the correct event; the old worker template is the failure. The dated API cooldown message can wait for a later release.

The validated worker candidate remains `otttracker-worker:reminder-20261004`, image `sha256:20a9e807a86e6293911a6eebfe0f5a18e2d22206d61ceb605f9c7966346f8f30`. It extends the immediate worker rollback image with one code layer, changing only `app/services/contact_requests.py` to the already-live API version: labels, DONATION_REMINDER event registration and voluntary email template. The preceding exact-image worker task/template/deduplication test passed with exactly one mocked email.

The unused API candidate remains `otttracker-api:reminder-20261004`, image `sha256:a036e59d06f2aaee0b03880a6f085187e166e265eb7318b917322999975c87d7`. It changes only the dated cooldown error, as recorded in its Dockerfile/source diff. Neither candidate was rebuilt during this investigation. No migration is needed.

## Current auth and unchanged production

Read-only public checks: `/login` 200, `/admin/login` 200, `/health` 200; unauthenticated admin contribution API 401. An existing normal-user browser session was recognized, and `/admin/login` redirected that non-admin session to the homepage without console errors. No existing admin session was available, so authenticated administrator access was not newly verified. No passwords or failed login attempts were used. Current auth health: **PASS for the checks performed; admin-session check remains pending**.

API, worker, frontend, beat, PostgreSQL and Redis container/image identities remain exactly those in donation-reminder-production-release-20261004.md. Production changed: **NO**.

Event **84** remains **FAILED / attempts 6 / sent_at NULL**, with the same request `REM-13fe83843617479ca4e41d958be6`. No new reminder, donation or report was created; contact-request and confirmed-donation fingerprints match the captured baseline. No email was sent or queued by this investigation. The temporary auth browser tab was closed; its existing user session was not changed.

## Prepared next release plan — NOT EXECUTED

Ready for controlled worker release: **YES, subject to a fresh preflight and separate release authorization**. The auth configuration blocker is resolved by actual runtime proof. Safe environment-preservation method: **YES**, retain the existing standard `.env` mechanism.

1. Recheck immediate service/image identities, original volume/DB, all critical runtime environment equality and event 84 (FAILED, attempts 6, no sent timestamp or SMTP acceptance). Stop on unexplained changes or any previous successful delivery.
2. Keep the immediate worker rollback tag; revalidate candidate identity and current `.env` equality in an isolated runtime probe. Do not compare escaped configuration output literally.
3. Replace **only worker** using the command below; no build, pull, API restart, migration or frontend replacement.
4. Verify worker health, matching runtime environment and DONATION_REMINDER template support. API/frontend/beat/PostgreSQL/Redis/tunnel stay unchanged.
5. Recheck event 84 before recovery. Preserve its request timestamp, recipient, audit entry and dedupe key. Recover only the existing event once through the application's ContactRequestNotificationService delivery path, not manual SMTP or a new reminder request. The Celery notification task normally auto-retries failures: do not blindly enqueue it if the required one-attempt safety cannot be guaranteed. Use a single application `deliver(84)` invocation inside the compatible worker runtime, or explicitly validated task retry control; stop on the first failure. No global recovery, attempt resets or additional events.
6. Verify SMTP acceptance and outbox SENT/sent_at, correct recipient and voluntary template/public Donate URL. Report SMTP acceptance separately from proof of recipient inbox receipt. Compare database fingerprints allowing only event-84 delivery metadata. Verify current admin access/read-only UI and core production navigation.
7. Adopt the newest override last for future startup; historical recovery files remain intact.

Prepared worker replacement command, **not executed**:

```powershell
docker compose -p indian-ott-tracker -f docker-compose.yml -f ops/recovery-20261004/images.override.yml -f tmp/reminder-release-20261004/worker-only.override.yml up -d --no-deps --no-build --pull never --wait --wait-timeout 120 worker
```

The newest override pins the corrected worker and immediate current API/frontend/beat images. It leaves standard `.env` parsing intact. Configuration validation passed. Planned future startup order, **not executed**:

```powershell
docker compose -p indian-ott-tracker -f docker-compose.yml -f ops/recovery-20261004/images.override.yml -f tmp/reminder-release-20261004/worker-only.override.yml --profile tunnel up -d --no-build --pull never --wait --wait-timeout 120 postgres redis api frontend worker beat cloudflared
```

This future full startup can recreate API if its current command differs from the recovery override's migration-free uvicorn command. It must be a separately reviewed startup operation; the upcoming release command targets worker only. Retain the override and candidate image. Calling the historical recovery script alone would restore the incompatible worker and older API/frontend images.

Worker-only rollback command, **not executed**:

```powershell
docker compose -p indian-ott-tracker -f docker-compose.yml -f ops/recovery-20261004/images.override.yml -f tmp/reminder-release-20261004/worker-only.override.yml -f tmp/reminder-release-20261004/worker-only.rollback.yml up -d --no-deps --no-build --pull never --wait --wait-timeout 120 worker
```

Rollback restores the immediate old worker; it does not undo an accepted email or DB delivery state. No rollback is currently necessary.

**Final status: configuration investigation PASS; production untouched; compatible worker release plan prepared, not deployed. Event 84 remains failed and unretried.**
