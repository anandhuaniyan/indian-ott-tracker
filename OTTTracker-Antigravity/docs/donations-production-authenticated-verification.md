# Authenticated Donation production verification

3 October 2026, Asia/Singapore. No deployment, push, commit, image rebuild, production restart, migration, production source edit, role/account change, or Cloudflare/DNS change was performed.

## Results

- **ADMIN LOGIN: PASS** through the existing ADMIN account on `/login`. The owner entered credentials directly on the site. **Legacy `/admin/login`: FAIL**, with `ReferenceError: Navigate is not defined` and a blank page.
- **ADMIN DONATIONS PAGE: PASS.** Authenticated dashboard and Donations management loaded. Existing record, search, totals, Add Donation, Edit and Delete controls were verified. No runtime/console errors were observed on the Donations page.
- **ADD DONATION: PASS.** A clearly marked temporary S$0.01 SGD / PayNow / CONFIRMED transaction was recorded for the signed-in Administrator account, explicitly selected by the owner. Date: 3 October 2026. Note: `PRODUCTION DONATION WORKFLOW TEST - DELETE AFTER VERIFICATION`. No money was sent. Its ID was saved privately under ignored `tmp/`, not included in this report.
- **USER DONATION HISTORY: PASS.** Administrator's `/donate` history showed one S$0.01 record, PayNow, total S$0.01 and count 1. After cleanup, it returned to total S$0.00, count 0, no records. The existing normal Anandhu Aniyan account separately showed only its own S$5.00 donation and count 1.
- **PRIVACY: PASS for observed pages.** Administrator's user-facing history did not expose the private test note, payment reference, audit information, another donor's name/email, or internal IDs. Normal-user history did not expose the Administrator account email or test details. Raw authenticated API response fields were not independently captured; current production-source isolated privacy tests remain additional evidence, not a substitute for a live response inspection.
- **NORMAL USER AUTHORIZATION: PARTIALLY VERIFIED / NOT TESTED for the complete requested API matrix.** The existing normal user was denied `/admin/donations`, receiving “Administrator access required”; no rows or Add/Edit controls rendered. The browser page's admin listing request was rejected. Direct authenticated POST/PATCH/DELETE and alternate-user-history API probes were not executed. Browser tools provide read-only page evaluation and block direct private API URL navigation; no token forging, credential extraction or browser restriction bypass was attempted.
- **EDIT FUNCTION: NOT TESTED for persistence.** The temporary record's Edit form loaded with correct amount and exact private note, then was cancelled. No PATCH was saved because the request permits only creation and deletion as production writes. Genuine records were never opened for modification.
- **DELETE/CLEANUP: PASS.** The confirmation dialog identified Administrator / S$0.01 / current date. Only the uniquely marked test row was deleted. A transaction in explicit PostgreSQL READ ONLY mode confirmed zero matching test contribution records remain. Automatic private audit records from the workflow are intentionally retained; none were manually removed.
- **PAYNOW QR: PASS.** Live PNG loaded at native 365×365 dimensions, stayed square, and was not modified/regenerated/re-encoded. Voluntary/free-site wording, desired-amount instructions and explicit manual recording remained present. No personal/masked phone text, fixed PayNow amount, or automatic payment-verification claim was observed. No decoded QR payload was logged.
- **MOBILE: PASS for authenticated `/donate` at 375px**, with no horizontal overflow and loaded square QR; previous public seven-width checks remain separate evidence. The authenticated admin form did not receive a complete new mobile breakpoint matrix in this task.
- **PRODUCTION SERVICES: HEALTHY** at read-only inspection: API, frontend, PostgreSQL, Redis, worker and scheduler running/healthy, zero restarts; pinned application IDs match the reconciliation snapshot. Internal API `/health` returned healthy. Public homepage, `/donate` and QR returned HTTP 200. No warning/error console entries were observed on the authenticated Donate/Donations pages. The legacy admin-login error is separate and remains live.

**TEST DONATION REMAINING IN DATABASE: NO.** No cleanup of the temporary contribution is required.

## Exact totals and preservation

An S$5.00 genuine donation for Anandhu Aniyan appeared through concurrent owner/browser activity before this task's temporary test. It was not created, edited or deleted by this task and was explicitly preserved.

Baseline immediately before the S$0.01 test: admin confirmed SGD total S$5.00, transaction count 1, donor count 1; Administrator own total S$0.00, count 0. With the temporary record: admin total S$5.01, transactions 2, donors 2; Administrator total S$0.01, count 1. After deletion: admin total S$5.00, transactions 1, donors 1; Administrator total S$0.00, count 0. The S$5.00 original row remained present and unchanged.

Browser interaction occasionally returned selector timeouts after the page changed. Current form/record state was inspected before proceeding; the save was not repeated after the record was already present. Exactly one marked test transaction was confirmed in the database before cleanup, and zero afterward.

## Actual defect and local-only fix

`frontend/src/pages/Admin.jsx` renders `<Navigate>` for its legacy login redirect without importing `Navigate`. Production's `Admin-BSRVk6Jn.js` raised the corresponding ReferenceError. The local fix adds only that import, preserving the file's unrelated existing changes. `frontend/src/pages/AdminLogin.test.jsx` adds a focused redirect regression test: **1 passed**. Neither file was committed, pushed or deployed. Production `/admin/login` remains defective until a separately authorized release. Regular account login successfully reached the admin dashboard during this verification.

## Remaining manual API verification

The scoped helper `scripts/donations_production_authorization_verify.ps1` is prepared but **not executed**. Its PowerShell syntax check passed. In PowerShell 7, run:

```powershell
pwsh -File ./scripts/donations_production_authorization_verify.ps1
```

It prompts locally for the existing normal user's email and masked password, signs in only to `https://otttracker.in`, confirms role USER, and checks admin listing/create/edit/delete rejection and history isolation. No passwords, cookies or tokens are printed/saved. Edit/delete probes target only the already deleted test ID. The create probe targets only the explicitly authorized Administrator account with the marked S$0.01 fixture; HTTP 403 is required. If creation unexpectedly succeeds, it stops and saves the new record privately under `tmp/` for admin cleanup. That outcome would require deleting only the new marked S$0.01 record and reassessing production readiness. Do not use an ADMIN account for these probes or alter roles/create accounts to make the test run.

This helper does not touch source, Git, services, migrations, Cloudflare or DNS. Until these live API probes complete, normal-user API authorization is not fully signed off.

**DONATION SYSTEM FINAL PRODUCTION STATUS: NEEDS ATTENTION.** The observed authenticated donation creation/history/privacy/cleanup workflow passed and no test contribution remains, but the live legacy admin-login redirect defect and incomplete direct normal-user API verification prevent “FULLY VERIFIED.” Infrastructure remains healthy.
