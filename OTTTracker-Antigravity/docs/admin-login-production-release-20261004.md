# Admin login surgical production release — 4 October 2026

Deployed: **YES**, frontend only. Normal-user authorization gate passed before deployment. Production Git history was not reconciled; no commit/push was made. Production commit provenance remains unavailable. Local HEAD remains `aa13a7c57ac6a12cb4c4b8bb0d9ea2c782cbc6c1`; this is not represented as the production commit.

## Authorization and preservation

NORMAL USER ROLE CONFIRMED: YES. Admin donation list/create/edit/delete all returned HTTP 403: PASS. Own history returned HTTP 200. The other-user route returned 404, and supplying another user's ID did not change own history: isolation PASS. Credentials and session tokens were neither printed nor saved. Sanitized evidence: `tmp/donation-production-authorization-results.json`.

The genuine S$5 donation is preserved: YES. Temporary donations remaining: NO. Read-only fingerprints before/after are identical: one contribution, one SGD5 row, zero marked test rows. Whole-record aggregate SHA256: `45a214fad4d9e2d113af859f8395463afff7e9c5e14c95fbe46d7140331a9f51`.

## Exact scope and validation

Functional source change: `frontend/src/pages/Admin.jsx` adds `Navigate` to the existing React Router import. Regression: `frontend/src/pages/AdminLogin.test.jsx`. A staging-only `.dockerignore` excludes Windows `node_modules` junction and generated `dist`. All other captured frontend source hashes, including Games, match the actual immutable API image source. No backend source, database schema, QR or production configuration file was modified.

The captured production source reproduced all 37 served generated files byte for byte before patching. Focused/relevant tests: 15 PASS; additional Admin/Auth/Games tests: 25 PASS. Production Vite build: PASS. Its artifact was served in a temporary localhost container; `/admin/login` redirected to `/login?returnTo=/admin`, without console errors. Temporary preview container was stopped and removed.

The deployment packages this verified artifact on the exact former production Nginx image. All 37 generated files match deployed bytes; complete filename/hash/source manifests: `tmp/admin-login-release-20261004/release-evidence.json`. Generated JavaScript chunk names changed through normal bundler references. Former assets remain available in the base image for cached clients. The regression test is source validation, not a runtime asset.

An initial isolated Docker source build failed on the Windows junction. Excluding it resolved packaging. That source build used different cached dependency output, so it was not deployed. A first artifact build incorrectly treated a raw image ID as a registry name; tagging the exact retained local image resolved it. These failures occurred before production mutation. Only the verified artifact image below was deployed. Vite emitted existing React Router `use client` bundling warnings; tests/build passed.

## Exact frontend identities

Before image: `sha256:df7305dc54e10cc4512e4542d38de982c8d716d4c3cfde45d3f6949cd38f2a97`

After image: `sha256:b62de613d0888feca83d3150fb6a7377ff5cd16d084649a9d1b21894f42c9d5b`

Before container: `235de507d754b57466ca7d015ef7cf61f4f01e8717fbd9aeea8b0d4aff8f8620`

After container: `3962a6cac038251c848cd5b01873903d024a5a107f707a043ccf47dcbb0c2760`

API/PostgreSQL/Redis/worker/beat retained their exact original container/image IDs and are healthy. Existing cloudflared is running. No Cloudflare/DNS configuration, roles, accounts, migrations or genuine records changed.

## Live checks

Homepage, `/login`, `/admin/login`, `/donate`, QR asset, Games, Request Movie and Search: HTTP 200. Live `/admin/login` displays account login after redirect; no Navigate error or other error logs in that new tab. Donate navigation remains present. Logged-out Donate displays the QR and account-history explanation. QR loads square, 365x365 intrinsic / 320x320 desktop rendered, with SHA256 `9fc9e8e1b7241b153bbc9af1f2fc8add6b1e70cf2b76ab55dbf0247d3805b0ba`. No phone number is displayed in the Donate content. Expiry remains 31 December 2026.

Games catalogue renders 19 games. Request Movie form loads without submitting a request. Search for Drishyam returns six movies and three people. No console error logs observed in these checks. Prior authenticated/mobile Donation verification remains applicable; CSS and Donation source are unchanged. A new viewport override did not apply to the in-app browser (reported widths remained desktop); no new mobile check is claimed.

Post-release authenticated admin dashboard/Donations confirmation: **pending owner sign-in**. Prior admin workflow verification passed, including marked test creation, form inspection and deletion, and normal-user UI denial. Final classifications await this last live check.

## Rollback and future startup

Retained exact rollback tag: `otttracker-frontend:rollback-20261004`. Archive: `tmp/admin-login-release-20261004/frontend-before.tar`, SHA256 `f98d84f801409377cd4317c51c8946c02902076e2d1cba061f1c794d9a7b48c8`.

Run from this repository to roll back only frontend:

```powershell
docker compose -p indian-ott-tracker -f docker-compose.yml -f ops/recovery-20261004/images.override.yml -f tmp/admin-login-release-20261004/rollback.override.yml up -d --no-deps --no-build --pull never --wait --wait-timeout 120 frontend
```

To keep the fix on a future startup, include `tmp/admin-login-release-20261004/release.override.yml` AFTER the existing recovery override. The recovery startup script alone pins the old frontend image and would restore the old login defect. No existing recovery file was overwritten. Retain release/rollback overrides and image archive until superseded by a coordinated release. Rollback restores the old frontend including its known legacy-login defect; it does not alter other services or donation data.

Current infrastructure: HEALTHY. Donation authorization/workflow: PASS. Admin login fix: deployed and live redirect PASS; final authenticated dashboard check pending.

Final report at this checkpoint: DONATION SYSTEM **NEEDS ATTENTION** only for the pending post-release authenticated admin confirmation; ADMIN LOGIN **FIXED**; FINAL PRODUCTION STATUS **NEEDS ATTENTION** for incomplete verification, although all inspected production services are HEALTHY. The existing Administrator login is left open for owner authentication. No additional production actions are needed before that read-only check.
