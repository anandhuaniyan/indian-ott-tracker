# Donation reminder investigation — 4 October 2026

## Confirmed production failure

Read-only production API logs show repeated POST requests to `https://otttracker.in/api/v1/admin/support/users/7/donation-reminder` returning HTTP 429. A persisted reminder for Anandhu Aniyan was created on **4 October 2026 at 02:21:45 SGT**. The account is active and email-verified. Its outbox event `CONTACT_EMAIL_DONATION_REMINDER` is FAILED after six attempts with sanitized error `'DONATION_REMINDER'`.

Worker logs confirm `KeyError: 'DONATION_REMINDER'` while constructing the email template. The running API includes the router, reminder endpoint and new template. The served frontend asset contains **Remind donation**. The running worker lacks the new template/event and donation_reports module. This is a partial production release: API/frontend were updated outside this investigation while worker/beat retain older images. No deployment was performed by this investigation.

SMTP/from-address and operator-email configuration are present in API and worker. The failed delivery did not reach SMTP: template construction failed first. The event was persisted and queued successfully, and the worker consumed it, but delivery failed. Subsequent clicks hit the persisted seven-day cooldown rather than creating additional reminders.

The original successful POST response/body is unavailable because the API container was replaced; successful persistence and worker consumption establish that the request reached the outbox. Current API source returns 200 with PENDING for an accepted reminder and 429 with the seven-day message for subsequent requests. These are source-confirmed behaviors, not a newly issued production POST. Historical browser console/network capture was unavailable; the only currently accessible browser tab was the production homepage. No reminder button was clicked in production during this investigation. The owner was asked for their page URL/user/error; no answer was available at report time.

## Local scope and tests

Local API cooldown text now includes the previous request date in Asia/Singapore and directs administrators to inspect delivery state. It deliberately says **requested**, because a queued or failed email is not a sent email. Existing frontend handling already displays backend rejection messages with role=alert and distinct pending/sent notices.

Changed files in this investigation:

- app/api/v1/donation_reports.py: dated cooldown message only.
- tests/test_donation_reports.py: inactive-user, dated cooldown, worker event/template/transport failure and recovery, and rate-limit coverage.
- frontend/src/pages/Donate.test.jsx: visible rejection messages for verification, cooldown, rate limit and missing email configuration.
- this document.

Synthetic active verified accounts and isolated SQLite were used; all email transports mocked. The actual Celery task's run method consumed the local persisted outbox event, constructed the correct voluntary reminder, targeted the intended synthetic email, and marked SENT after mocked transport recovery. Existing tests cover administrator authorization, normal-user denial, same-origin protection, audit creation and no contribution mutations. Frontend tests exercise selection, confirmation, successful queuing and visible failures. Prior local browser end-to-end selection/confirmation/queue checks remain recorded in donation-reports-and-reminders-local.md; no new live reminder was submitted.

Results: **56 backend tests passed, 1 migration test deselected; 373 frontend tests passed; production frontend build passed; git diff --check passed.** Existing deprecation/directive and Windows line-ending warnings remain. Initial backend run encountered sandbox temporary-directory permissions; rerunning with an isolated workspace basetemp passed.

## Status and release implications

- Tested environment: production read-only diagnosis; local mocked reproduction/regression.
- Feature present in production: PARTIAL.
- Selected user eligible: YES.
- Cooldown active: YES, based on the persisted request, even though email failed.
- Email configuration: CONFIGURED; actual SMTP delivery untested.
- Outbox: event creation WORKING, delivery FAILED.
- Worker: FAILED for this event due to stale code.
- Application-code regression causing production failure: NO; deployment version mismatch confirmed.
- Local UX improvement applied: YES.
- Deployment required: YES, coordinated compatible API/worker/beat release.
- Ready to deploy: NO. Production currently has mixed versions; a focused release and rollback plan must be reviewed before execution. This investigation explicitly does not authorize deployment or retry.

The legitimate failed event and cooldown were preserved. After a separately authorized coordinated release, review the existing failed event for a single deliberate retry rather than clicking repeatedly or bypassing cooldown. No production notifications were sent, deleted, retried or modified by this task. No database/schema, QR, DNS, roles or production services changed. Games, MovieCollection, admin-login, Donation Reports and unrelated working-tree work are preserved.
