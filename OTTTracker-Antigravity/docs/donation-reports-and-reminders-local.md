# Donation reports and voluntary reminders — local implementation

Signed-in users can select **I have donated**, optionally add a note and PNG/JPEG/WEBP screenshot (maximum 5 MB), and submit a private report. Identity comes from the authenticated account. A report never creates a contribution or changes donation totals.

Reports use the existing private contact inbox and durable notification outbox. Discord receives a notification and authenticated admin review link; screenshots are attached to the operator email and available through the authenticated admin screenshot endpoint, not uploaded to Discord. Existing SMTP, operator-email and Discord settings are reused. The existing worker is required for delivery; no new database migration is needed.

Admin Donations lists reports separately from confirmed donations. **Review report** opens the private inbox; **Add donation for this user** preselects the account while leaving the amount for manual entry after payment verification.

**Remind donation** lets an administrator select one registered user and explicitly confirm a voluntary email reminder. The account must be active with verified email. Reminders state that donating is optional and does not grant special access. A persisted seven-day cooldown per recipient, an administrator rate limit and an audit entry apply. There are no automatic or bulk reminders.

Report retries reuse a submission UUID to avoid duplicate notifications. Reports require login and same-origin requests, validate image contents, restrict screenshot access to administrators and limit submissions to three per hour per user.

## Verification

- Full frontend suite: 30 files, 369 tests passed.
- Production frontend build passed; existing React Router directive warnings remain.
- Related backend tests: 54 passed, one migration test deselected; all 10 new report/reminder tests passed again after adding mocked Discord delivery and deduplication coverage.
- Local browser: authenticated user report, separate admin report list, private inbox review, selected-user reminder confirmation and queued result verified with synthetic accounts. Email and Discord transports were mocked; no live messages were sent.
- User report and admin controls checked at 320, 375, 390, 430 and 1280 px: no horizontal overflow. No browser console errors observed.
- Existing local notification configuration is present; actual live delivery has not been tested.
- Changes remain local. No deployment, production database changes, QR changes, commits or pushes performed. Existing movie collection improvements and unrelated working-tree changes are preserved.

## Files in this change

- app/api/v1/donation_reports.py
- app/api/v1/support.py (router registration)
- app/services/contact_requests.py (labels and reminder email event)
- app/services/request_discord.py (donation report notification)
- frontend/src/components/DonationReport.jsx
- frontend/src/components/DonationReport.test.jsx
- frontend/src/pages/Donate.jsx
- frontend/src/pages/Donate.test.jsx
- frontend/src/styles.css (scoped donation report/reminder styles)
- tests/test_donation_reports.py
- this document

Ignored local browser evidence: tmp/donation-report-qa/responsive.json and admin-reminder.png.
