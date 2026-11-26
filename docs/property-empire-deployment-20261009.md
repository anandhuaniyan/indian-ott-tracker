# Property Empire combined release — historical blocked preflight

**Superseded after the user-authorized Docker repair and API/frontend rollout.** See [the final production release report](property-empire-production-release-20261009.md). Everything below records the earlier blocked attempt, not current production status.

9 October 2026. **NOT deployed.** The combined Indian-name and camera release requires **API and frontend**. Backend labels are authoritative; a frontend-only deployment cannot deliver the requested names consistently to saved rooms and computer/multiplayer modes.

Read the Indian-name and camera verification reports. Offline preflight passed: precisely four runtime frontend sources differ from the verified deployed-mobile source baseline (PrintedBoard.jsx, PropertyEmpire.jsx, BoardCamera.jsx, board-camera.css). The scoped dist has 51 files. Source hashes match the verified staging candidate; nginx and build configuration match the preserved baseline. Final camera and multiplayer evidence both report passed. The one additional API runtime source is app/core/games/property_empire.py. Exact hashes are recorded in `ops/property-empire-release-20261009/offline-payload.json`.

## Deployment blocker

At the start, Docker's desktop-linux engine pipe was unavailable. Read-only Docker inspection could not retrieve containers or current image IDs. Starting the existing Docker Desktop installation did not restore the engine: its backend log reports a startup crash while removing `C:/Users/anadh/AppData/Local/Docker/run/dockerInference` (`The file cannot be accessed by the system`). Read-only inspection shows a zero-byte runtime reparse-point file. Its ownership/liveness has not been proven sufficiently to remove it safely.

No Compose commands, image builds, service replacements, migrations, database resets, score submissions or notifications were performed. No Docker runtime file was deleted, and no factory reset was attempted. The existing stack, project files, data and volumes were not modified by deployment operations.

Current production compatibility, current image IDs and operational rollback commands are **not yet confirmed**. Previously recorded frontend `sha256:7f8acec0e8733e43f06753db5de975394292dee2897c5df92b77849b7fb4c3ca` and API `sha256:338d1f62472f1568d0554b0a53b6a2a453b8923f0019ba683d90313bf67c53fb` are historical evidence only, not fresh running-image verification. Do not run the previous frontend-only rollback helper for this combined release.

## Required continuation

Restore Docker Desktop safely without resetting containers, volumes or databases. Then inspect current images and the live existing Compose chain, reconcile any newer production changes, build immutable scoped image overlays, record rollback images/commands before changing services, and replace only API/frontend using no-deps/no-build/no-pull. Preserve worker/beat/database/Redis/tunnel/network/volume identities and runtime configuration. Verify public routes, exact deployed payloads, nginx/SEO, service health and stable logs; use isolated fixtures made from deployed files for authenticated camera/gameplay mutations. Roll back affected services if release-related checks fail.

No post-deployment/live feature checks are claimed. Physical Android/iPhone and Safari/WebKit sign-off remains outstanding; use the physical checklist in the camera report after a successful deployment.
