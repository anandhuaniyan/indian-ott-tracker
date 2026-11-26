# Four-game catalogue icon upgrade — 2026-10-05

Status: deployed and verified on https://otttracker.in/games. Only the frontend was replaced; the preceding Games API and all background/data services remain unchanged.

Property Empire now uses the original illuminated city artwork with a gold frame, pip dice and a house emblem. Five Lines has a framed dimensional board, five connected chips, a playing card and a protected-chip shield. Color Clash has illustrated action cards on emerald felt with a gold rail. Reverse Chaos has its own purple arena, drawn shield/mirror/reverse symbols and directional arcs. This replaces only the four multiplayer catalogue illustrations; the other 19 game illustrations and game rules are unchanged.

Implementation: `frontend/src/games/MultiplayerGameArt.jsx`, consumed by `GameArt.jsx`. Original repo-native SVG drawing; no new image-generation call, dependency, external artwork/font request or CSS animation. The existing city PNG is reused without modification. Definition IDs use React `useId` so duplicate instances do not collide. Artwork is decorative beside the labelled game links and remains hidden from assistive technology; the UI/UX skill influenced these semantics and mobile checks.

Verification: 427 frontend tests passed across 36 files, including eight new icon tests; build passed with 103 modules and only the existing React Router directive warnings. Desktop plus 375×812 portrait and 812×375 landscape previews showed all four icons, no document-wide horizontal overflow and no browser error logs. Temporary viewport overrides were reset. Screenshots: `tmp/game-icon-proof/strategy-desktop.png` and `strategy-mobile.png`.

The original implementation pass made no production changes. The subsequent explicitly authorized deployment is recorded below. No commit or push was performed.

## Production deployment

- Reproduced the exact prior production entry `index-CtDzNoEh.js` from the preserved isolated source before making replacements. The new stage differs by only `src/games/GameArt.jsx` plus the new `MultiplayerGameArt.jsx` and its test. Public assets and other source files remain unchanged. The dirty repository was not deployed wholesale.
- The isolated candidate again passed **427 tests across 36 files** and built 103 modules. New production entry: `index-_hgcs_0I.js`. The new image overlays the exact prior frontend image, retaining old hashed assets and all nginx/security settings, including the direct Games-route fix.
- Deployed frontend image `sha256:31ac9a73564b5fb9c3c0c7936fdde0127400eda0d1b32a5112db43481f644f60`; container `d1484c7340f3649af94e027f98ab3f50596cf097400af53680c737fe2edc978e`, started 2026-10-05 10:04:04 UTC. Healthy, zero restarts at final checks.
- API, PostgreSQL, Redis, worker, beat and tunnel retained their exact pre-release container IDs and zero restarts. No migration, database/credential change or game action was performed during this deployment. API health returned healthy. Tunnel is running but has no Docker healthcheck.
- HTTPS checks returned 200/new entry for `/games`, `/games/`, `/` and `/search`. API catalogue and original city PNG also returned 200. Live browser DOM showed the new entry and all four upgraded icon components; desktop and 375×812 portrait / 812×375 landscape screenshots verified their rendering with no page-wide overflow. Browser error log was empty; frontend error/5xx scan found no matches. Temporary viewport overrides reset.
- Live proof: `tmp/game-icons-release-20261005/proof/strategy-production-desktop.png` and `strategy-production-mobile.png`. Isolated source/build workspace: `tmp/game-icons-release-20261005/`.
- Scoped deployment/rollback helper: `ops/game-icons-release-20261005/release.ps1`, phases `Validate`, `Deploy`, `Rollback`. Uses explicit canonical composition, pinned local images and frontend-only `--no-deps --no-build --pull never`, preserving live API settings in memory without displaying them. It verifies that all non-frontend container IDs stay unchanged. Immediate rollback frontend image `sha256:a65889a3b228ad039a72c99a034db8d41c8936f7d141280567a3ae3ae912f1fa` is retained. Rollback does not change the API or restore the database.

No ongoing monitoring was created. The unknown external deployment mechanism noted during prior recovery remains outside this release; the helper stops on unexpected image drift. The older Games-release helper pins the pre-icon frontend and must not be mistaken for this latest release.
