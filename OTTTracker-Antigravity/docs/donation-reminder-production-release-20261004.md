# Donation reminder production repair — 4 October 2026

**PRODUCTION RELEASE: STOPPED before container replacement.**

**Follow-up correction:** the configuration investigation in `donation-reminder-config-investigation-20261004.md` proved that the apparent ADMIN_PASSWORD_HASH difference below was Compose's dollar escaping in rendered output, not a real runtime mismatch. An isolated Compose container matches all current worker environment values. The historical stop and absence of deployment/retry remain accurate; its configuration-risk diagnosis is superseded by that investigation and the worker-only plan.

The release preflight found an unexpected authentication configuration difference: the resolved Compose environment would replace `ADMIN_PASSWORD_HASH` in both API and worker with a value different from their current runtime environment. Neither value was printed or saved in the release evidence. The user explicitly required stopping on unexpected baseline differences. No authentication configuration was changed, no production container replaced and no reminder retried.

## Root cause and original reminder

Production API/frontend recognize DONATION_REMINDER; the running worker lacks the template and raises `KeyError: 'DONATION_REMINDER'`. The original reminder is `REM-13fe83843617479ca4e41d958be6`, requested 4 October 2026 at 02:21:45 SGT. Its existing delivery event is **84**, type CONTACT_EMAIL_DONATION_REMINDER, status FAILED, attempt count 6, sent_at null, sanitized error `'DONATION_REMINDER'`. Recipient user 7 is active and verified; the persisted recipient matches that account. No successful-delivery evidence exists. Template generation failed before SMTP transport in the prior observed attempts.

The record and legitimate cooldown are preserved. Retry performed: **NO**. New reminder created: **NO**. Retry result: **NOT ATTEMPTED**. Email actually accepted during this task: **NO**. Duplicate email introduced by this task: **NO**.

## Reviewed surgical candidates

The worker candidate extends the immediate current worker image and changes only `app/services/contact_requests.py`, using the already-live API version of that file. Its complete difference consists of donation report/reminder labels, the DONATION_REMINDER event registration and the voluntary email template. No new dependencies, migration, task or outbox schema is required.

The API candidate extends the immediate current API image and changes only `app/api/v1/donation_reports.py`, adding the previously tested dated cooldown message. The frontend already displays backend errors and distinguishes queued from sent responses; it does not require replacement. Beat does not need replacement for this targeted delivery: worker task handling and service/template recognition were tested directly. No local backend/frontend directory was blindly copied into a runtime image.

Candidates built but **not deployed**:

- API: `otttracker-api:reminder-20261004`, image `sha256:a036e59d06f2aaee0b03880a6f085187e166e265eb7318b917322999975c87d7`.
- Worker: `otttracker-worker:reminder-20261004`, image `sha256:20a9e807a86e6293911a6eebfe0f5a18e2d22206d61ceb605f9c7966346f8f30`.

## Immediate pre-release state, unchanged after stopping

- API container `ef37023893e2782e57d47e801ca6dd9f3c4293e67bfa244dc254f9424696bf56`; image `sha256:e3e58cda0e9577a24c7da2bd8bfa1a54489b41de9dd67fca448b9feaf0d9cb06`.
- Worker container `6b16414aa6b6ea14650199ff2ec12ea5e4804ea6ecf0446b448778cf5035dae3`; image `sha256:10c027fe626eff18bda91935ed87f29949c2ae2788813b486d7c97e9b424e4dc`.
- Frontend container `295bdefc27ca27d2a3ecc74705927473e10ab3d16bd7e84b3b71d4769b06c2dc`; image `sha256:8e2f368d7e2c815456059562d0adeaef54e984aad72d7617a7bbbf5f0d9e03f9`.
- Beat container `477025df727a004f32b04f020d9ad50a928c7ce9c442f7a7e3d287bdd60f0b32`; image `sha256:422ce5a2df9e00dbf0e5e5ad4608ebf402d90ec2e47ef08dbb4dd0ec7ae3a404`.
- PostgreSQL container `17c094c473afd30231d451d877614051636ec16921e6bda5e97550e25fdede86`; image `sha256:33f923b05f64ca54ac4401c01126a6b92afe839a0aa0a52bc5aeb5cc958e5f20`.
- Redis container `a13d5aefee92463d261949a0b15081dde3ea783ff199b0e1f36267fd08d47947`; image `sha256:e7723ff73d963f5cc6d9c4643ea3d989527a402a319239054e9472a7fb9219a2`.
- Cloudflared container `4f7cea3fb0cb32d41a728cae018521df8594380a7c6cbf1ffb80a2664ad6b1ea`; image `sha256:51c9cefcb4569df44e1ad403ab1d3d8065aa8e84339bcfc6aee75502e1140339`.

API, frontend, worker, beat, PostgreSQL and Redis were HEALTHY; Cloudflared RUNNING at final read-only inspection. No service was changed. Frontend/API/worker/beat changed: **NO/NO/NO/NO**. Post-release image IDs equal the pre-release IDs above.

## Database safety

The API remains connected to `ott_tracker` on the existing production PostgreSQL container/volume. The existing original volume is `indian-ott-tracker_ott_postgres_data`; no volume or database was created/swapped. Before and pre-replacement read-only fingerprints match for users, movie tables, game tables, support tables, contact requests, schema revision and unrelated notification deliveries. The sole excluded row for the planned targeted retry, delivery 84, was separately inspected and remains FAILED with six attempts and null sent_at.

Confirmed contributions remain one unchanged row. Genuine donations, movie data, game data, users, reports, reminder requests and audit records are unchanged. Admin login and PayNow are preserved because neither frontend nor authentication settings nor QR asset was changed. No Git reconciliation, migration, DNS/tunnel edit or production data mutation occurred.

## Candidate validation

- Exact API candidate image, network disabled and isolated SQLite: **56 backend tests passed**, one migration test deselected. Coverage includes reports/screenshots, notifications/outbox, authorization, eligibility, cooldown and worker task behavior.
- Exact patched worker image, network disabled and in-memory SQLite: actual worker task recognized the event, produced the correct voluntary template and Donate URL, sent exactly one mocked message to the synthetic recipient, and deduplicated a second processing attempt. **PASS**.
- Local frontend suite/build from the preceding investigation: **373 tests passed; build passed**. Frontend was not changed or rebuilt for deployment in this stopped release.
- No real email was used in candidate tests. Initial standalone worker-check imports were corrected to `app.database.base`; final candidate test passed.

Production worker support remains **FAIL**, because deployment stopped. Authenticated production button/cooldown regression and live post-release core smoke tests were **NOT PERFORMED** after the stop gate. No production button was clicked and no additional reminder was requested.

## Rollback and future startup

Immediate-image rollback tags preserved:

- `otttracker-api:rollback-reminder-20261004` → exact immediate pre-release API image.
- `otttracker-worker:rollback-reminder-20261004` → exact immediate pre-release worker image.

Candidate Dockerfiles, source snapshots, fingerprint evidence and draft image overrides are in `tmp/reminder-release-20261004/`. Historical recovery/rollback files were not overwritten.

Rollback is unnecessary because running images never changed. **Executable rollback/startup commands are not approved or presented as safe:** the proposed Compose invocation failed the environment-preservation gate. Draft release/rollback overrides do not themselves preserve the differing live authentication environment. Running them before resolving that discrepancy could change authentication configuration. Image rollback points exist; a validated configuration-preserving rollback command is not yet ready.

Future startup durable: **NO**. Existing recovery overrides still pin older API/frontend/worker images. The draft newest release override pins the candidates and current frontend/beat, but must not be used until the environment mismatch is understood and the immediate runtime configuration is preserved. A resumed release must recheck service identities, DB fingerprints and event 84 before replacing API/worker, then retry only that event once through the normal delivery mechanism after reconfirming no prior acceptance.

**FINAL STATUS: NEEDS ATTENTION. Infrastructure healthy; reminder delivery still failed. Repair candidate tested, release stopped at the required unexpected-configuration gate.**
