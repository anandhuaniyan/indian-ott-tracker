# Admin Donation reminder feedback fix — 4 October 2026

## Latest authorized release attempt — STOPPED before replacement

PRODUCTION RELEASE: **STOPPED**. RELEASE TYPE: **FRONTEND ONLY**. DEPLOYED: **NO**.

The user authorized the frontend release. Fresh inspection confirmed the frontend baseline still matches the prepared original served tree (44 retained files; all 43 generated baseline files previously reproduced exactly). The candidate patch and all 28 unaffected generated JavaScript chunks were rechecked; relevant tests passed **24/24**, final full suite **385/385**, and the production build passed. The known unrelated randomized CineGuess Apple TV test failed on the first fresh full run and passed on the subsequent run; no game code was changed.

**Stop reason:** independent production changes occurred during preflight. Worker/beat were replaced outside this task and became healthy. Subsequently the API was independently replaced and was **restarting/unhealthy** at the final gate and final inspection. An unrelated API image change alone was not treated as a stop condition: the preceding healthy API contract was compatible and verified read-only. The new crash-looping API prevents the required healthy-services and current-live-contract verification. No frontend replacement command was executed; only Compose `--dry-run` was used. No speculative API/worker repair was attempted.

### Exact identities and required report

- ROOT CAUSE: feedback outside the visible viewport plus stretched confirmation checkbox.
- PRE_FRONTEND_CONTAINER: `295bdefc27ca27d2a3ecc74705927473e10ab3d16bd7e84b3b71d4769b06c2dc`.
- PRE_FRONTEND_IMAGE: `sha256:8e2f368d7e2c815456059562d0adeaef54e984aad72d7617a7bbbf5f0d9e03f9`.
- POST_FRONTEND_CONTAINER: same as PRE; not replaced.
- POST_FRONTEND_IMAGE: same as PRE; healthy.
- CURRENT PRODUCTION BASELINE PRESERVED: **YES**; no deployment and exact original/current served bytes match.
- API UNCHANGED BY RELEASE: **YES**; this task issued no API mutation/restart/deployment. Its identity changed independently during preflight.
- WORKER UNCHANGED BY THIS RELEASE: **YES**; independent replacement observed, no task mutation.
- BEAT UNCHANGED BY THIS RELEASE: **YES**; independent replacement observed, no task mutation.
- POSTGRES / REDIS / CLOUDFLARED UNCHANGED BY THIS RELEASE: **YES / YES / YES**.
- FRONTEND TESTS: **24 relevant PASS; 385 full PASS**.
- PRODUCTION BUILD: **PASS**; unchanged prepared candidate reproduced by the fresh build.
- ADMIN REMINDER BUTTON / LOADING FEEDBACK / CHECKBOX: **PASS in candidate tests and prior browser QA**, not deployed to live frontend.
- COOLDOWN FEEDBACK VISIBLE: **NOT SAFELY TESTED in production**; candidate mocked browser PASS. No production reminder POST was sent.
- MOBILE: **PASS in candidate QA** at 320/375/390/430; post-deployment check not applicable because stopped.
- EVENT 84: **SENT / attempts 7**, sent_at `2026-10-04 05:23:17.730715+00:00` on final read-only verification through the healthy worker runtime.
- EVENT 84 CHANGED: **NO**.
- NEW REMINDER / NEW EMAIL: **NO / NO**; one original reminder and matching delivery event remain. No delivery/send/retry method called.
- ADMIN LOGIN / DONATE-PAYNOW / GAMES / SEARCH / REQUEST MOVIE: **NOT POST-RELEASE VERIFIED**; no release occurred and current API is unhealthy. Previous HTTP/browser results below are historical candidate/preparation evidence, not current end-to-end health claims.
- FUTURE STARTUP DURABLE: **YES, explicit frontend-only override prepared**, not yet applied.
- ROLLBACK READY: **YES**, immediate current frontend retained as `otttracker-frontend:rollback-reminder-ui-20261004` at PRE_FRONTEND_IMAGE; rollback not executed.
- FINAL STATUS: **NEEDS ATTENTION — release stopped for independently unhealthy API; verified frontend candidate remains ready.**

Final observed independently managed service identities:

- API container `bea3e94ea02b905600ed0aa0691775569a9c8a3b701eb0f843d581ba7f328cfd`, image `sha256:6d580980a5ef6da43ba5d5dc53bd05df012091504ccd9399a4570ccde299c4d8`, restarting/unhealthy. Earlier preflight API was container `7362fea70713293a6c9c1cbf8faf8a41df30df7a5f979d1da7691b797ecbef3c`, image `sha256:dff6bb8afa13752ea3cb29b8337f23a58d77874d2a711183ff8ab8322a4b9edc`, healthy.
- Worker container `5361191405c886ae9215532fbe3aa4241fda411efec00bfd86c670c87b6074dc`, image `sha256:7b6e55850cbc0579aa7a701633780ad9621b8f4cdd985736bf54f112e7e2aba6`, healthy.
- Beat container `6ba688bd9423269efc0c1a6a1bc70ce1577d3704ad40d13e71a2440f1d5f58f7`, image `sha256:fdd7a302e335d09a19ac484dff7d3fd568715e1b155004e66067f58b9256ee03`, healthy.
- PostgreSQL container `b354b8449e76bf33729127b416aa84d19b846d1d585b4871d3104883dc0be440`, image `sha256:33f923b05f64ca54ac4401c01126a6b92afe839a0aa0a52bc5aeb5cc958e5f20`, healthy.
- Redis container `be1376c7080966851786f1552980c442251e2190ed0e44a7b489ef0bd2272750`, image `sha256:e7723ff73d963f5cc6d9c4643ea3d989527a402a319239054e9472a7fb9219a2`, healthy.
- Cloudflared container `4f7cea3fb0cb32d41a728cae018521df8594380a7c6cbf1ffb80a2664ad6b1ea`, image `sha256:51c9cefcb4569df44e1ad403ab1d3d8065aa8e84339bcfc6aee75502e1140339`, running.

Fresh evidence is in `tmp/reminder-ui-release-20261004/services-before.json`, `stopped-services.json`, `current-served/` and `production-api.py`. The failed healthy-services gate produced no `immediate-before.json` authorizing replacement. This audit's read-only DB checks and dry runs did not cause the observed external service changes.

### Exact future frontend-only commands

Run only after production health/current API compatibility and the unchanged frontend baseline are freshly verified. Release authorization already exists; no additional authorization is needed to resume the same approved frontend-only scope after the blocker is resolved.

```powershell
docker compose -p indian-ott-tracker -f docker-compose.yml -f ops/reminder-ui-20261004/frontend.override.yml up -d --no-deps --no-build --pull never --wait --wait-timeout 120 frontend
```

Immediate frontend-only rollback (not executed):

```powershell
docker compose -p indian-ott-tracker -f docker-compose.yml -f ops/reminder-ui-20261004/rollback.override.yml up -d --no-deps --no-build --pull never --wait --wait-timeout 120 frontend
```

These durable overrides specify only the frontend image and existing external network mapping. They introduce no stale API/worker/beat/PostgreSQL/Redis/Cloudflared image pins. Dry runs proposed recreating only frontend; all other services were shown as already running. The candidate image is `sha256:d15584f11e697595c38b4a99d5c12ff1eb42622a01ad5405ee0ecf8b72456642`.

The runtime patch remains Donate.jsx plus the two narrowly scoped checkbox selectors. Tests, documentation, Docker packaging/exclusion files, hash manifests, scripts, screenshots and override files are validation/release material, not additional frontend features. Unrelated dirty work was not copied, staged, discarded or reconciled.

## Historical preparation result

The following sections document the completed candidate preparation before this authorized release attempt. Their pending-authorization and healthy-service statements describe that earlier checkpoint; the STOPPED report above is current.

## Root cause and reproduction

The current frontend is container `295bdefc27ca27d2a3ecc74705927473e10ab3d16bd7e84b3b71d4769b06c2dc`, image `sha256:8e2f368d7e2c815456059562d0adeaef54e984aad72d7617a7bbbf5f0d9e03f9`. Do not substitute identities from older release reports.

Its actual served artifacts were copied read-only. The API-packaged frontend source initially differed from the served frontend in two confirmation CSS selectors. Reconstructing those selectors and using the exact public build arguments reproduced **all 43 current production files byte for byte**. This verified reconstruction is the release baseline; the dirty local frontend was not deployed.

The served button has an onClick handler and opens recipient selection. Sending requires selecting a user and confirming a checkbox. The form handler makes the expected POST. FastAPI `detail` parsing already works; this was not a message-versus-detail mismatch.

Reproduction used the **exact served production assets** against a local mock API, never a production reminder submission. The mock returned HTTP 429 with a dated cooldown detail. The request fired, loading appeared, and the detail was parsed, but the global error was rendered above the controls: measured error top **−338px**, while Send reminder was visible at **338px** in a 720px viewport. This explains why it can appear that nothing happened.

The live CSS `.donation-reminder-confirm input` also loses to the more specific `.donation-form input` width rule. The confirmation checkbox measured **1071.625px wide** inside a 1078.625px label. The scoped selector correction restores a **13px** checkbox. It does not bypass confirmation.

## Focused changes

- `frontend/src/pages/Donate.jsx`: feedback within the reminder section immediately after Send/Cancel; opening/confirmation guidance; recipient loading, empty/error states; safe response parsing supporting detail/message/error; HTTP-aware feedback; synchronous in-flight guard; 20-second abort with uncertain-delivery guidance; invalid submission guidance; stale recipient selection cleared on search; queued versus confirmed-delivery wording.
- `frontend/src/pages/Donate.test.jsx`: existing rejection mocks now supply realistic HTTP status.
- `frontend/src/pages/DonationReminderFeedback.test.jsx`: new interaction/error regression coverage.
- Production candidate CSS: change only the two existing checkbox selectors to `.donation-form .donation-reminder-confirm` and `.donation-form .donation-reminder-confirm input`. The existing local styles.css already contained these scoped selectors and was **not edited by this task**.

All 28 non-Donate generated JavaScript chunks match production after normalizing generated import filenames. Public assets and PayNow QR remain unchanged. The candidate inherits the exact current Nginx image/configuration and overlays only the verified generated artifact. No new dependency is introduced.

The current overview response does not provide authoritative last-reminder/delivery/next-eligibility state. No speculative proactive cooldown display or new API contract was added.

## Required results

- BUTTON CLICK HANDLER: **PASS**, exact served-artifact mock reproduction and patched regressions.
- REQUEST SENT: **YES to local mocks**, expected POST path and selected ID verified. **NO production reminder POST during this task**.
- PRODUCTION API RESPONSE: authenticated live POST **not yet verified**. The current API file was captured read-only and confirms HTTP 429 dated `detail` during cooldown, before rate-limit calls, reminder/audit INSERT or outbox scheduling. The available browser session is a normal user; production Admin Donations GETs display administrator access required. An Administrator sign-in request is pending. No roles or accounts changed.
- FRONTEND ERROR PARSING: **PASS**. Safe 4xx detail/message/error retained; 401/403 and internal 5xx/network details replaced with appropriate public explanations.
- COOLDOWN FEEDBACK: **PASS mocked**; actual backend-style dated detail visible beside controls.
- SUCCESS FEEDBACK: **PASS mocked**; PENDING is described as queued, not sent. SENT is described as delivery confirmed.
- LOADING STATE: **PASS**; immediate Queuing reminder text and disabled controls.
- DOUBLE-CLICK PROTECTION: **PASS**; click plus repeated form submission creates one mocked POST.
- BACKEND CHANGE REQUIRED: **NO**.
- WORKER CHANGED: **NO**.
- EVENT 84 CHANGED: **NO**.
- NEW REMINDER CREATED DURING FIX: **NO**.
- FRONTEND TESTS: relevant suite **24/24 PASS**; final full captured-production suite **385/385 PASS**, 31 files.
- PRODUCTION BUILD: **PASS**; all 43 packaged candidate files match built artifacts.
- DEPLOYED: **NO**, authorization pending.

One intermediate full run failed an unrelated randomized CineGuess test looking for an Apple TV answer button. A subsequent full run passed all 385 tests. No game code/test was changed. Existing React Router `use client` bundling warnings remain. An initial sandboxed build/network check was blocked by host permissions; authorized read-only/build reruns succeeded.

## Browser and production health checks

Candidate browser checks used only synthetic local accounts and an isolated mock server. Desktop loading/cooldown and confirmation were inspected with no console errors. Mobile widths **320, 375, 390, 430** had no horizontal overflow; checkbox width remained 13px. At 375px, the final cooldown message occupied y=444–528 in an 812px viewport, beside the visible action controls. Screenshots: `tmp/reminder-ui-20261004/desktop.jpg`, `mobile.jpg`; geometry: `browser-geometry.json`.

Live homepage, /admin/login, /donate, /donations/paynow-qr.png, /games, /search and /request-movie returned HTTP **200**. These are pre-release HTTP checks, not authenticated post-deployment workflow claims. Existing frontend/API/worker/beat/PostgreSQL/Redis were healthy. Cloudflared was running.

Read-only production DB verification: event **84 SENT**, attempts **7**, sent_at `2026-10-04 05:23:17.730715+00`; exactly one original reminder and one matching delivery event. No retry, resend, cooldown bypass, SMTP/config/.env change, migration or movie/OTT data mutation occurred.

## Reviewable release and rollback

Prepared image: `otttracker-frontend:reminder-feedback-20261004` → **`sha256:d15584f11e697595c38b4a99d5c12ff1eb42622a01ad5405ee0ecf8b72456642`**.

Immediate rollback image: **`sha256:8e2f368d7e2c815456059562d0adeaef54e984aad72d7617a7bbbf5f0d9e03f9`**, retained as `otttracker-frontend:reminder-ui-baseline-20261004`.

Candidate and rollback frontend-only overrides are in `tmp/reminder-ui-20261004/release.override.yml` and `rollback.override.yml`. Evidence/manifests, original served files, reconstructed source, candidate artifact and read-only API snapshot are under the same directory. Source provenance was established by reproducible assets; no production commit SHA is claimed. No commit, push or Git history reconciliation occurred.

After approval: recheck current frontend identity/configuration and source/artifact manifests; stop if baseline changed. Use the existing Compose procedure scoped to **frontend only**, `--no-deps --no-build --pull never`, with the reviewed immutable-image override. Verify packaged live bytes and all unaffected service identities afterward. Do not run worker/API/beat deployment commands. The recovery override must not overwrite newer unrelated service images on later startup.

Authenticated verification may submit only for the existing cooldown account after confirming the current guard and original reminder still exist. Expect HTTP 429, no new reminder/event/email, and visible feedback. If either condition is uncertain, use mocks only. No production success-path reminder is authorized by this fix.

Unrelated local backend, frontend, Games, movie collections, Instagram/Pinterest, migration, deployment and evidence work remains untouched. No reset/clean/discard/stage operation was used.
