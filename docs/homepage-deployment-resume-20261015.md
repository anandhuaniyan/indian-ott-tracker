# Homepage deployment resume — STOPPED at browser preflight

> CLOSED / OBSOLETE — 2026-10-16: historical attempt only. All homepage candidates and deployment/rollback instructions in this report are obsolete for current production. See [incident closure and poster recovery plan](homepage-closure-poster-recovery-20261016.md). Do not resume this attempt.

The resumed attempt honored the instruction to stop without deployment if any preflight check fails. **Nothing was deployed.**

Fresh preflight confirmed the mapped table is `public.ott_availability` and it exists with 37,167 rows. The schema remains `c13a2026dream`; PostgreSQL is healthy. At the read-only snapshot there were 48,300 movies and 86,224 source rating rows. Twelve protected user/admin/community-rating/game/support/Dream-Cast tables were fingerprinted without reading their private values into reports. No database writes or migrations ran.

The production Git base remains `aa13a7c57ac6a12cb4c4b8bb0d9ea2c782cbc6c1`. The exact seven production service identities, project `indian-ott-tracker`, network ID, mounts and environments match the prior attempt. No approved source or production deployment drift was found. The process conflict search found no separate deployment process; its only match was the current inspection shell.

The complete image qualification was rerun: only `app/api/v1/public.py` changes in the API, with 340 other files and the c13 read-only launcher preserved. All 257 original non-index frontend assets and nginx configuration are retained. Candidate source hashes match the previously approved four-file scope. Actual isolated Compose inspection verified all 79 API and six frontend environment values semantically unchanged. Rollback images remain available.

All **35 backend** tests passed again against the production-derived candidate, and all **49 frontend** tests passed. The corrected read-only data checker passed for **17 language selections** (All plus every currently enabled homepage language with catalogue entries), verified Popular/View More equality and found all eight NULL-popularity records at the end of the ordered catalogue.

## Exact stopping issue

During browser preflight against the exact extracted candidate image, the local preview server failed serving its captured `/api/v1/home` fixture. `preview.py` used `Path.read_text()` without an encoding for `read-check-before.json`. Windows selected CP1252; the multilingual UTF-8 JSON contains byte 0x8d at position 32774, causing `UnicodeDecodeError`. Browser inspection showed the application's `Failed to fetch` alert rather than a usable homepage. Static JS/CSS requests had returned 200. The rendering, viewport and keyboard checks therefore did not pass and were not bypassed.

The fixture reader now explicitly uses UTF-8. Two local-only unit tests covering multilingual UTF-8 and the exact fixture that failed passed. The first restricted test invocation encountered a sandbox temporary-directory permission error; that log is retained, and the same tests passed with normal local temporary-directory access. No candidate image or production source was changed by this tooling correction. The deployment gate was not rerun after the failure, and no deployment or rollback command executed.

## Production and candidate identities

- Production API remains `sha256:2ed572318ced7da1d6677bdc9a2b1dc7511f7fb5cb7f02e3465b473c831e1f26`, container `7f06fc95b97aadf27e8eaa1c168ec8b835d969458a948d29be48628db8b5100a`.
- Production frontend remains `sha256:1442e3b52cd0bcaaa81a2cbebac521dcc6f0ab0dc785fede96b3b7fd395493fa`, container `5b76c053c52435f03cd9028397ef7925a48754cf2157cb7f4b204c98d66fed08`.
- Candidate API is `sha256:a0934ba4e29d578a915a9f8caa1ccc5a4fe5a3e12cf2e9506e1906d4c13be052`.
- Candidate frontend is `sha256:60be9928de7e591e2d300384764dc97d604647ac0f6d64209cd6405a6fa0c752`.
- Candidate release label: `homepage-20261015-225200ed6774`; it is not live.

Post-deployment monitoring did not start because there was no deployment. Rollback was not needed. The production homepage regression remains unresolved in the live release. Resumption requires authorization following this second explicit preflight stop, then a new complete preflight, exact-candidate browser qualification, service-only deployment and rollback guards, live checks and at least ten minutes of monitoring.

Evidence: `ops/homepage-release-20261015/resume-20261015/baseline.json`, `inventory.json`, `qualified.json`, `backend-tests.txt`, `read-check-before.json`, `preflight-failure.json`, `fixture-reader-tests.txt` and `stopped-production-state.json`. Prior attempt evidence was retained separately.
