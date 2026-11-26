# Classic Games GUI production release — 6 October 2026

Status: deployed and verified at https://otttracker.in/games. Frontend only; no API rebuild, migration, data-service restart, credential change, commit or push.

## Baseline and scope

Fresh inspection found the newer Request Movie release running, not the historical icon-release baseline. Reconciled against `docs/request-movie-production-release-20261005.md` and reproduced its preserved frontend source. Entry `index-DFdpZ6k3.js` and all 48 generated/static files matched the actual running frontend byte-for-byte before applying Games replacements.

The isolated release copies only the 24 reviewed multiplayer GUI/motion/artwork source and regression files, plus the existing CineGuess test-only accessible-name `.trim()` correction. No CineGuess runtime change. All non-Games frontend source and public assets retain the current production baseline, including Request Movie, donations and admin. See the explicit file allowlist in `ops/games-classic-release-20261006/build-frontend.ps1`. Dirty repository source was not built wholesale.

The classic release includes the earlier local kinetic/stagecraft/table-art passes needed by the final GUI. Server rules, room protocol and game engines remain those of the current live API. Current Request Movie API `sha256:7ede5a18d56af55fb9b0614d9709199f523343e1a4eb7bffbf883e5a6ec1a275` and its container were untouched.

## Release identities and recovery

- New frontend image: `sha256:49f22af874bc7a033d656af4d22e1bd963197387b5c82b0c2baaf60e0c8ab20d`.
- New frontend container: `66794336030eef7f61f7814bcb644c57cc2bdc4f74bbb880ca9a3481cfac46db`.
- Started: 2026-10-06 00:23:14 Singapore time. Healthy with zero restarts at final checks.
- New entry: `index-BB16-Olb.js`.
- Immediate rollback image retained: `sha256:021bd007fdd3089f2c25efd0c1b66d6aeb0cc863abc3a758e4f87015f0459ff1`.
- Built by overlaying generated dist on the exact current frontend image. Existing nginx routing/security settings and all 47 prior static/build assets other than the replaced `index.html` remain byte-identical. No image pull. All 49 final build/static files matched the deployed container.
- `ops/games-classic-release-20261006/release.ps1` supports `Validate`, `Deploy`, `Rollback`, with explicit canonical project, pinned local images, `--no-deps --no-build --pull never`, health waiting and non-frontend identity checks. Stops on API/frontend drift. Rollback changes only the frontend; it does not restore the database or roll back Request Movie.

Only the frontend container was recreated. API, PostgreSQL, Redis, worker, beat and Cloudflare tunnel kept their pre-release identities and zero restarts. Database/media/private volumes were neither changed nor removed. No production restore or schema operation was required. Ordinary private gameplay verification created room/match data; no user records were deleted to hide those checks.

## Verification

- Exact isolated release source: 534 tests passed across 42 files; build passed with 115 modules. Existing React Router directive warnings remain non-fatal.
- Initial isolated run caught the baseline CineGuess test using a leading-space accessible name. Applied its already-existing local test-only `.trim()` normalisation and reran the full suite successfully; runtime unchanged.
- Candidate nginx configuration syntax passed in a disposable no-network container.
- Public HTTPS 200 and new entry verified for `/games`, `/games/`, all four multiplayer routes, `/` and `/search`.
- Four private Normal-computer matches started through visible live UI using the existing signed-in session, not an account creation or an admin operation:
  - Reverse Chaos `SL94Q9`: Green Reverse Draw Two play, reversed direction, bot accepted +2; four native movement proxies and action cue observed.
  - Color Clash `RHWCMH`: Yellow 5 play, bot Yellow 3 response; two native card proxies observed on mobile.
  - Five Lines `3C3AAH`: selected 9 Clubs, two legal spaces highlighted, placed row 4/column 4; AI placed 3 Clubs. Both chips confirmed.
  - Property Empire `Q9MK8N`: rolled 2+1, token moved to Alley; bought it for $60, cash became $1,440, ownership/development panel and portfolio updated.
- These are limited smoke workflows, not four complete matches, a load test or a balance assessment. Room records remain subject to normal product lifecycle.
- Mobile 375×812: document width 360 for all four live tables, no page-level horizontal overflow. Five Lines and Property Empire remain inside swipe containers. Default viewport restored.
- Live browser error log empty across this verification tab. Frontend/API error/Traceback/HTTP-5xx scan since deployment found zero matches.
- Final API `/health` returned healthy; Redis returned PONG; frontend, API, PostgreSQL, Redis, worker and beat healthy. Tunnel running (no Docker healthcheck).

Proofs and isolated source/build: `tmp/games-classic-release-20261006/`, with screenshots under `proof/`. The live Property Empire tab is retained for the user. Existing local preview remains available separately.

No ongoing monitoring created. Prior unrelated backend Pinterest/Redis fixture failures were not changed or rerun for this frontend-only deployment. No claim of objective industry-wide 10/10, physical-device performance certification or control over an external deployment process.
