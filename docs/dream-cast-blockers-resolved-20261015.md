# Dream Cast — blockers resolved, GO for explicit approval

Completed 15 October 2026, Asia/Singapore. **No production deployment, migration, credential change, container replacement or volume change was performed.** Production still runs the original c12 application stack. All four technical blockers passed validation. Production release remains unauthorized until the user explicitly approves these exact candidates.

## Blocker results

- **PASS — hidden/internal movie exposure.** `app/core/movie_visibility.py` derives the public allowlist (`FULL`, `DIRECT_ONLY`) from the existing content-safety policy. Unknown/internal/empty/hidden values fail closed. Dream Cast listing, submission, known-ID edit/delete/vote/report, serialization, administrator listing/moderation and account-activity aggregates consistently check that policy. SQL filters deny unauthorized records before loading casting payloads; shared movie locks protect visibility during requests. Administrators do not bypass movie visibility on Dream Cast endpoints. A hidden suggestion on an otherwise public movie remains privately available to authorized moderators. Actor autocomplete exposes only existing canonical person data, not movie/suggestion ownership or community records.
- **PASS — current frontend preservation.** Candidate derives from the running frontend image, not an older build or the dirty working tree. All **214 existing non-index assets remain byte-identical**. Forty reachable JS modules were copied with dependency paths rewritten. Only three integrations change behavior: a Dream Cast element near Cast/Crew, one lazy admin route and one admin navigation link. The original modules remain retained; every other copied module differs only in dependency names. New compiled inputs are limited to Dream Cast and its administration component, using the existing React/router/API runtime. All existing styles, metadata, games/Sequence Finder/chess assets and frontend nginx configuration are inherited unchanged.
- **PASS — launcher and rollback.** Forward launcher checks c13 read-only and refuses c12; it never runs migrations. A dedicated compatible rollback image derives from the current API image, changing **only its launcher** to accept c12 or c13. In a production-data clone, the exact forward API launched after the explicit c12→c13 migration; rollback restored the original frontend followed by this compatible API; forward restart succeeded afterward. Signed sessions survived. Existing movie detail/search/games reads and frontend proxy checks passed. All five Dream Cast tables retained their counts/content fingerprints across rollback and restart. No production or application-rollback schema downgrade occurs.
- **PASS — environment equivalence.** Actual offline Compose-created forward and rollback containers each matched **all 79 runtime environment variables**, including `ADMIN_PASSWORD_HASH`, byte-for-byte against the current API. Values were never manually trimmed/unescaped. The source `compose config` serialization was fed back through Compose stdin, proving its dollar escaping roundtrip. Credentials stayed in process/pipe/temporary-container memory; only hashes, variable names, presence/equivalence and configuration fingerprints were recorded. No credentials were printed, written to reports/config files, committed or changed in production. Existing frontend runtime environment defaults are inherited from the unchanged base image.

## Exact candidates and preserved bases

- Forward API: `otttracker-dream-cast-api:candidate-20261015`, **`sha256:2ed572318ced7da1d6677bdc9a2b1dc7511f7fb5cb7f02e3465b473c831e1f26`**.
- Frontend: `otttracker-dream-cast-frontend:candidate-20261015`, **`sha256:1442e3b52cd0bcaaa81a2cbebac521dcc6f0ab0dc785fede96b3b7fd395493fa`**.
- Compatible API rollback: `otttracker-dream-cast-rollback:candidate-20261015`, **`sha256:a61f6dfb1654e3aec727cc10a0d257d897c81545b3bfdd631f2cf2536a93ca39`**.
- Frontend rollback: original live image **`sha256:8f3980e0102b69e2670fc18aea0231f94d33013ff93e8af53d5b8d1dd0c338ae`**.
- API base: original live image **`sha256:b2a901562ab066f36c5d069659132fcd568c557a830fbcdfebcedc451edc4189`**.

Offline filesystem inspection verified **334 existing API files unchanged**. The forward overlay changes only main/router integration, model registration and launcher, and adds the feature API/model, shared visibility helper and c13 migration. Rollback changes only the launcher. No dependencies were added or updated. These candidates were built with networking disabled from verified local base-image aliases; the original production tags/container image references were unchanged.

## Final validation

- **318 backend security/regression tests passed**, including 43 Dream Cast/visibility cases and existing search, ratings, games/chess, authentication, administration and SEO coverage.
- **1,047 frontend regression tests passed across 82 files**.
- **Nine real PostgreSQL checks passed** for unique reactions, simultaneous same-account/distinct-account voting, concurrent switching/removal, duplicate submissions, deletion cascades, migration roundtrip and bounded pagination. The final visibility-locking implementation was used.
- **13 actual-image browser checks passed** on the isolated production-data clone: native movie integration and actual-cast JSON-LD, canonical domain, 320/390/768/1440 px layouts, mobile submission, authenticated voting, movie search, Sequence Finder, reconciled chess and normal-user admin denial. No JavaScript page errors; external browser traffic was blocked. A loopback relay reached the candidate nginx/API inside the internal QA network.
- The retained backup restored exactly before testing. Explicit c12→c13 migration preserved all **82 existing data tables** (only Alembic metadata changed). Earlier certified clone verification also preserved **1,808 existing schema objects** and tested schema downgrade there. Application rollback in this final test retained c13 and all feature data.
- Exact-image forward refusal on c12, forward launch on c13, original-frontend/compatible-API rollback, session continuity, feature preservation and forward restart all passed.
- Read-only production preflight passed after validation: container identities, images, configuration/environment hashes, network, mounts, volumes and schema revision remain unchanged. The seven production services belong to **`indian-ott-tracker`**. Every temporary QA container/network was removed.

Earlier browser failures are preserved as fixture/harness evidence: email verification was initially absent on synthetic identities; a games-heading expectation did not match the deployed copy; a fixed chess-load delay and the five-minute harness checkpoint were too short; Docker Desktop internal-network publishing and a separate API client's socket allocation required the loopback relay/browser-native requests. Authentication policy and application assertions were not weakened. The final successful run used the correct verified fixture, native route readiness, actual API responses and real candidate images.

Evidence is in `ops/dream-cast-release-20261015/`: `candidate-scope.json`, `image-preservation-results.json`, both `environment-results-*.json`, `browser-results.json`, `clone-results.json`, `clone-cleanup.json`, `concurrency-results.json` and `validated-release.json`. Source/image/configuration/backup hashes are bound in the validated manifest; it explicitly records `userApproval:false`.

## Backup and remaining operational conditions

Retained verified backup: `backups/dream-cast-20261014T155416791Z/production.dump`, **154,499,492 bytes**, SHA-256 **`5da781dbf62002972f408c03438bb7a9744bec1e8a27b6d2bfa8a693f804b3de`**. The checksum remained unchanged. User/SYSTEM-only ACLs, Git/Docker/web exclusion and all 83 table snapshot/count/content comparisons were certified in the earlier audit. It was read-only mounted in the isolated clone.

The command preflight rejects a backup older than **24 hours**, production/configuration drift, missing candidate/rollback images, source or migration hash changes, and any revision other than c12. If approval comes after that window, obtain a fresh verified backup and updated manifest/preflight before release. PostgreSQL FK creation can briefly contend with existing writers; the targeted migration has a 3-second lock timeout, 60-second statement timeout and transaction/revision guard. A timeout must stop rollout, not weaken those limits.

Snapshots still require operational monitoring: storage grows with active sessions and community size, cleanup is request-driven, and first-page ordering is materialized server-side. The offensive-nickname filter remains a baseline requiring contextual moderation. Browser checks certify responsive layouts and functional routes, not every possible multiplayer interaction or field performance metric; existing full tests plus byte-preserved runtime modules support preservation of unrelated features. Candidate regression tests ran on the local test tree, while separate exact-image runtime and filesystem checks establish scope preservation.

## Updated deployment and rollback commands — not executed

`ops/dream-cast-readiness-20261014/commands.ps1` now uses the exact immutable candidates, their tested image launchers and the validated manifest. Read-only preflight checks the source Compose configuration fingerprint, source/SQL hashes, verified backup freshness/checksum, live identities, current schema and all rollback images. Current readiness is **GO_FOR_EXPLICIT_APPROVAL**, with `productionDeploymentAuthorized:false`. Running the script without `-Approved` stops before any production action.

```powershell
Set-Location 'C:\Users\anadh\Development\indian-ott-tracker'

# Execute only after explicit approval for these exact candidates:
pwsh -NoProfile -File '.\ops\dream-cast-readiness-20261014\commands.ps1' -Action Deploy -Approved

# Application rollback under the approved release procedure:
pwsh -NoProfile -File '.\ops\dream-cast-readiness-20261014\commands.ps1' -Action Rollback -Approved
```

Deployment performs the explicit, guarded c12→c13 SQL transaction, starts only the API with no build/pull/dependencies, verifies it, then starts and verifies only the frontend. PostgreSQL, Redis, worker, beat and tunnel are not recreated. Application rollback restores the original frontend first, then the explicitly compatible rollback API, retaining c13 tables and submissions/reactions/profiles/reports/snapshots. It never restores an old backup over current production data, runs `upgrade head`, drops feature tables or removes volumes. Schema downgrade remains a separately authorized destructive-to-feature-data procedure, not part of application rollback.

**Recommendation: GO for explicit user approval of these exact candidates. Do not deploy until that approval is received and the final preflight passes.**
