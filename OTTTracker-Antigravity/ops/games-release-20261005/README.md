# Games-only production composition

Historical four-game release: the subsequent icon-only frontend release is now pinned in `ops/game-icons-release-20261005`. Its helper is the latest frontend deployment/rollback entry point. Running this older helper's frontend phase would revert the icon update.

Run `release.ps1 -Phase Validate`, then `-Phase Api` and `-Phase Frontend` separately, verifying each stage before continuing. The script uses explicit canonical project/network/storage and immutable local image IDs. It targets one service with no dependency recreation, build or pull. PostgreSQL, Redis, worker, beat and tunnel are not targets. No migration runs at API startup.

The current live admin hash must remain unchanged. The helper pins its existing value through a temporary process environment variable, verifies all resolved API environment settings match live, never prints the value and clears the variable afterward. Compose's displayed dollar escaping initially produced a comparison mismatch; a one-shot candidate confirmed its real environment value matches live. Do not invoke these overrides directly without the preservation step. No credential has been reset or modified.

`RollbackApi` and `RollbackFrontend` target only their corresponding immediate pre-release images. They do not restore the database, downgrade schema, undo media repairs or recreate background services. The PostgreSQL backup is for an explicit recovery decision, not an automatic rollback step.

Candidates are local overlays of the exact current production images, not full dirty-repository builds. API changes are six game-engine Python files, room manager, multiplayer endpoint, main's listener lifecycle and the already-applied corrective migration source. Frontend comes from a reproduced production source baseline with only Games files replaced and retains old hashed assets for open tabs and non-Games source. A final Games-only nginx route correction prevents the new artwork directory redirecting the catalogue toward HTTP; security headers, crawler restrictions and other nginx behavior remain. Existing PayNow and branding assets are unchanged.

Pre-release: API `35f021291d79…`, frontend `d15584f11e69…`; production revision `f1a4c8d20501`. Final API `bf724f52eedf…`, frontend `a65889a3b228…` (supersedes initial `cd756f2d9bf3…` with identical application assets and a route-only nginx correction). Exact hashes are in the overrides. Detailed verification is recorded in `docs/games-production-upgrade-20261005.md`.

An unknown external deployment mechanism was noted during prior recovery. These files do not control it. Unexpected image/container drift requires stopping and reconciliation rather than competing deployments.
