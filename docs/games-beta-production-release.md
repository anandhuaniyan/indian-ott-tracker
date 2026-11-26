# OTTTracker Games public beta — production release

Released 2 October 2026 (Asia/Singapore). Public URL: https://otttracker.in/games

This is a public beta, not final professional-quality acceptance. The earlier local readiness report remains a record of pre-release limitations; this report records the subsequent explicitly authorized deployment.

## Release

- GAMES_BETA_PRODUCTION_DEPLOYED: YES
- TOTAL_GAMES_IN_PRODUCTION: 18
- NEW_MIGRATION_APPLIED: NO
- PRODUCTION_ALEMBIC_REVISION: d2e3f4a5b6c7
- DATABASE_BACKUP: PASS
- ROLLBACK_POINT_RECORDED: YES

Only API and frontend were recreated with `docker compose up -d --no-deps --no-build --wait --wait-timeout 120 api frontend`. API's normal startup Alembic check ran against an already-current schema. No database tables, production configuration, Cloudflare maintenance configuration, or legitimate scores were changed.

Git HEAD before release: `aa13a7c57ac6a12cb4c4b8bb0d9ea2c782cbc6c1`. Games changes remain uncommitted in the working tree; this SHA alone is NOT the complete beta source reference. The exact deployed image references are below. No Git tags were pushed and no history was rewritten.

To exclude unrelated untracked work, images were built from a Git HEAD archive plus an explicit Games-only source allowlist, required shared integration files and the previously applied Games migration. The local QA harness and unrelated scripts/reports were excluded. Tracked non-Games application/frontend source was compared with the pre-release application image and matched after newline normalization.

### Backup and rollback

- Backup: `backups/pre-18-games-beta-20261001.dump`.
- Size: 143,647,042 bytes; PostgreSQL custom format; 833 archive entries checked with `pg_restore --list`.
- SHA256: `00E6D92B7C69B335E84F94731D10E70E0F375A35C90207FDE6CF371D004A3642`.
- Backup was taken before deployment; database connectivity and `SELECT 1` passed. A full restore rehearsal was not performed.
- Rollback API tag: `indian-ott-tracker-api:pre-18-games-beta-20261001`.
- Rollback API image: `sha256:5eb0a0e8db8a697a93811afd9d92b71daa7fb710b29d94ac3c8c8dbe9683f1ac`.
- Rollback frontend tag: `indian-ott-tracker-frontend:pre-18-games-beta-20261001`.
- Rollback frontend image: `sha256:2ac2aeaa3d0b71befba800bc00d40ad399753a2a2526bdc1049c777fc47a73d0`.
- Beta API image: `sha256:632a658e34e1c41526a90fad92779d429c236f73f65e4046a7adfd217375e611`.
- Beta frontend image: `sha256:b45c265b8495dd73f8157ab62c6db0e6631a33c7584e6d3cd4e710e3f417e42b`.

Application-only rollback, if needed, from the repository root:

```powershell
docker compose -f docker-compose.yml -f tmp/games-beta-release-20261001/rollback.override.yml up -d --no-deps --no-build api frontend
```

The rollback override selects the two preserved image tags. Do not restore the database backup or downgrade the schema for a routine application rollback: doing so could destroy newer user data. Detailed local inventory is in `tmp/games-beta-release-20261001/pre-release.md`.

### Service health

API, frontend, PostgreSQL, Redis, worker and beat are running and healthy. Cloudflared is running (it does not define a Compose healthcheck). API/frontend restart counts are zero at final verification. API `/health`, checked inside its container, returns `{"status":"healthy"}`. The public frontend `/health` is not the API health endpoint and serves the SPA shell; it was not used as proof of API health.

Unchanged container IDs confirm the other services were not recreated:

- PostgreSQL: `cc388218ea52`.
- Redis: `2427501f88e2`.
- Worker: `a1d77df6af4e`.
- Beat: `64f185d8b89b`.
- Cloudflared: `419f8f5d556e`.

New containers: API `ebcd9c1aeeb4`, frontend `5d9080c78be0`.

## Games

- ALL_18_ROUTES_LIVE: PASS
- ALL_18_RENDER: PASS
- ALL_18_START_GAMEPLAY: PASS

Each route returned HTTP 200 and was separately opened and started in the production browser. Primary input was exercised; no immediate JavaScript runtime/chunk errors appeared. These are short beta smoke checks, not expert-level balance certification.

- `/games/farm-build`: planted wheat, waited for growth, harvested; 80 points / 8 coins; pause worked.
- `/games/bubble-shooter`: aimed/fired, observed placement and connected pops; eight-shot run reached 120 points.
- `/games/fruit-merge`: repeated drops settled/collided/merged; test run reached 460 points.
- `/games/color-sort`: selected source and empty destination on a 375px layout; pour counter increased and numbered top layers changed.
- `/games/pixel-art`: palette/mistake feedback, successful cell fill and mobile zoom exercised.
- `/games/block-key`: valid group cleared for 100 points; existing Top 5 displayed.
- `/games/snake`: keyboard and mobile D-pad, food collection/growth (50 points / one eaten), wall death, guest save prompt and restart verified. Self-collision remains covered by automated tests, not this production smoke run.
- `/games/neon-lane`: lane switch, movement and pause exercised.
- `/games/tower-drop`: overlap/trimming, scoring and full miss/game-over exercised; one failed run ended at 100 points.
- `/games/orbit-escape`: switched rings and paused; HUD changed to Orbit 2.
- `/games/color-rush`: answered the displayed rule correctly; 55 points and round/combo advanced.
- `/games/meteor-defender`: fired projectile and paused; base-health HUD rendered.
- `/games/bridge-runner`: grew/lowered bridge and crossed perfectly for 150 points.
- `/games/memory-blitz`: watched Cell 2 and repeated it; 100 points and level-complete.
- `/games/gravity-flip`: switched to ceiling, collided with a hazard and reached game-over.
- `/games/number-merge-rush`: column selection and animated drop registered in HUD.
- `/games/laser-maze`: waited through preview, moved and collected a core for 100 points.
- `/games/movie-rush`: keyboard/mobile button movement, restart, collectible scoring (four points observed), bomb/life decrement and pause exercised. Shape-distinct bombs and standard leaderboard/PB shell rendered. Physical touch-device testing is deferred to beta feedback.

No loading/playing defect requiring a source fix was found during this deployment. Existing Cloudflare maintenance Movie Rush was not modified, deployed or made dependent on the origin Games APIs.

## Leaderboard

- SCORE_SUBMISSION: PASS
- TOP_SCORER_CARDS: PASS
- TOP_5: PASS
- ONE_USER_ONE_POSITION: PASS
- PERSONAL_BEST: PASS
- ANONYMOUS_SAVE_BLOCKED: PASS

A uniquely created disposable, verified normal USER account was used for real production HTTPS login and API checks. It had no admin privileges; no real account password was changed and no email was sent.

The check created a Bridge Runner session and submitted 150, then a separate session with 75. Both responses retained personal best 150 and one leaderboard position. The production browser verified `Games Beta QA (temporary) — 150` on the Games card and the corresponding Top 5 entry. Login and logout succeeded; after logout `/auth/me` returned 401. Anonymous gameplay was exercised separately and anonymous score submission returned 401. Anonymous sessions themselves legitimately return 200 with save disabled.

This confirms authenticated API/session/PB behavior plus public UI refresh. A complete authenticated browser play-to-game-over-to-save sequence was not performed; gameplay was tested as a guest, and authenticated submissions were API integration checks with the disposable account.

Cleanup succeeded: removed exactly the disposable account, its one score row and two authenticated game-session rows. Final database checks show zero disposable QA users and the same two legitimate scores as before release. Ordinary anonymous gameplay session rows were not bulk-deleted; their usual expiration behavior remains unchanged.

## Legacy Scores

- LEGACY_SCORE_COMPATIBILITY_FINAL_SIGNOFF: NO

Existing production maxima before and after release:

- Block & Key: 5,250. New first-level completion observed locally at 1,810; cumulative later levels can exceed 5,250. This is not obviously impossible, but equivalence of old/new rules is not established.
- Classic Snake: 1,000. New scoring is 50 per food, so this corresponds to 20 foods and is below the 14,250 full-board maximum. Not obviously impossible.
- Farm, Bubble Shooter, Fruit Merge, Color Sort and Pixel Art: no existing production score rows at the pre-release inspection.

No currently stored top score was obviously unreachable under the new numerical ranges. Broader fairness/season decisions remain open for beta feedback. No legacy score was reset, clamped, converted or deleted.

## Responsive

- DESKTOP_1440: PASS
- MOBILE_375: PASS
- MOBILE_390: PASS
- HORIZONTAL_OVERFLOW: NO

57 production layout checks: landing plus 18 game routes at all three widths. Canvas, controls, score panels and Top 5 fit without document-level horizontal overflow. Mobile-sized pointer controls were exercised in Movie Rush, Snake, Color Sort and Pixel Art; desktop keyboard controls were exercised across the arcade. The checks are browser responsive tests, not physical-phone certification or exhaustive touch/gesture testing.

## Existing Site

- HOMEPAGE: PASS — live movie sections populated.
- NORMAL_SEARCH: PASS — an Inception query returned results and navigated to a stored movie.
- DEEP_SEARCH: PASS — bounded Inception query returned live results.
- MOVIE_DETAIL: PASS — title, metadata, ratings, credits and galleries rendered.
- CALENDAR: PASS — weekly data loaded across the September/October boundary.
- AUTH: PASS — login form rendered; real disposable-account HTTPS login/logout and protected `/auth/me` checked.
- REQUEST_MOVIE: PASS — form and request-type controls rendered; no request was submitted, avoiding mail/Discord or queue side effects.
- ADMIN: FAIL — authenticated admin verification is incomplete, not a confirmed deployment defect.

### Admin verification boundary

`/admin/games` loads its protected page and displays an unauthenticated/sign-in state without score controls. Anonymous backend access returned 401; the disposable normal user received the required 403. An existing admin sign-in was requested but not supplied during verification. Therefore production admin record listing/filter/search/delete were not exercised while authenticated. Their local tests passed, but that is not a substitute for claiming a production admin UI pass. No new admin identity/access was created and no real player record was deleted.

## Tests

- Full backend: 473 passed, 19 deprecation warnings, 153.60 seconds.
- Full frontend: 199 passed across 19 files.
- Games-specific: 38 backend + 83 frontend = 121.
- Production frontend build: PASS.
- Docker production API/frontend builds: PASS.
- Tracked whitespace validation: PASS.

The only warnings were non-fatal existing library deprecations/module-directive notices. No Games regression occurred and no unrelated feature was modified to make tests pass.

## Logs

- CRITICAL_PRODUCTION_ERRORS: NO — no observed release-critical failure or rollback condition.
- Games/API exceptions, score 500s, missing game chunks and frontend HTTP 5xx: none observed in the post-release checks.
- Browser developer error log: empty after gameplay, navigation and final landing checks.
- Redis errors / API or frontend restart loops: none observed.

An unrelated pre-existing background issue remains: PostgreSQL logs repeated `value too long for type character varying(100)` during writes to `ott_evidence`. Matching errors were present before deployment (including 1 October 16:03, 16:32 and 19:00 UTC) and recurred afterward. The worker/beat containers were unchanged. This was recorded, not fixed or schema-altered during the Games release. Database connectivity and service health remain good; these are not Games score failures. Separate diagnosis is appropriate.

An initial broad log filter also matched successful HTTP response byte counts and an `errors: []` field; inspection and a status-position-specific filter confirmed those were not frontend 5xx/task failures. Unsolicited `.env` probes returned 404; no configuration was exposed.

## Changes During Deployment

- SOURCE_CHANGES_DURING_DEPLOYMENT: YES

Application/test changes beyond the already implemented Games system:

1. `frontend/src/pages/Games.jsx`: changed the existing small kicker to `GAMES BETA · PRESS PAUSE ON THE SCROLL`. No navigation redesign or layout change.
2. `frontend/src/pages/Games.test.jsx`: asserted that the beta label renders within the existing catalogue test.

UI skill guidance kept that label text-based, readable, and within the existing Games styling; no new UI framework or dependency was introduced.

Release-only artifacts: this report, staged source archive/build override, rollback override/inventory and a disposable account API-check script under `tmp/games-beta-release-20261001/`; backup under `backups/`; screenshot `tmp/games-beta-production.jpg`. The temporary QA script ran in memory and was not added to the deployed application or any production endpoint.

No gameplay redesign, speculative enhancement, unrelated source edit, production schema change, Cloudflare change, Git reset/stash/force-push, or legitimate data deletion occurred.

## Final

- PUBLIC_BETA_READY_FOR_FRIEND_FEEDBACK: YES
- FINAL_PROFESSIONAL_QUALITY_SIGNOFF: NO

The public beta is available for friends now. Remaining release-verification caveat: an administrator should sign in and verify Games score listing/filter/search and deletion of a deliberately created disposable test score. Keep the separate `ott_evidence` background error and legacy scoring fairness on the follow-up list. Physical-phone usability, difficulty balance and final polish remain the intended beta feedback work.
