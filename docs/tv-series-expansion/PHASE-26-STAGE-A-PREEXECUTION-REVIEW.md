# Phase 26 — Stage A final pre-execution review

27 October 2026, Asia/Singapore. **REVIEW PARTIAL; execution-eligible 0; excluded 75; worktree safety FAIL; sampled checkpoint STABLE; production unchanged by this task; deployment NO-GO.** No creation, transfer or runtime correction is authorized by this report.

## Owner decisions and exact inventory

TV reviewer is the TV Series Codex session, as designated by the owner. Pinterest reviewer is the Antigravity/Pinterest workstream, whose current ownership still needs confirmation. Shared Celery requires joint review. Authentication and recovery remain protected. Production authorization is absent.

All 75 proposed entries were checked. Every entry has an exact absolute source and destination in `ops/tv-series-phase26/stage-a-preexecution-review/TRANSFER-DECISIONS.json`, a source SHA-256, exclusion category and no-overwrite/copy-only action. The original proposal used relative source paths; the new decision inventory expands them to absolute paths without changing or approving the original proposal. There are no duplicate destinations, path escapes, missing source files or proposed-source hash mismatches. Neither proposed worktree target exists at inspection. These checks do not constitute permission to create them.

All proposals are non-destructive only if implemented as verified copies to vacant destinations with originals/index preserved. Do not move/delete sources, overwrite destination edits, apply the Celery patch or silently omit work. Copy-back is not a rollback plan: an original tree must never be overwritten from an unqualified destination. On failure, stop and preserve evidence; destination deletion requires separate approval.

## Excluded transfers — exact disjoint counts

- **6**: Database migrations excluded from Stage A, including evidence-only copies.
- **26**: Pinterest ownership evidence not confirmed.
- **1**: Shared Celery joint review outstanding; patch forbidden.
- **42**: TV-owned candidate blocked by unqualified worktree safety.

Total: **75 excluded, 0 execution-eligible**. The 42 TV paths are ownership-qualified candidates, not eligible transfers until the destination safety gate passes. The Pinterest migrations remain excluded even when the old proposal would copy them outside executable paths; the latest owner restriction excludes database migrations from Stage A altogether. No credential, production configuration, authentication or recovery file is introduced into the subset. Shared worker/settings/router/model-registration files must not be transferred as whole-file dependencies to make it start.

Private-series API and account UI are TV-owned consumers of existing authentication. They do not authorize copying or editing the authentication implementation. Tests can indirectly import database/authentication helpers; no tests or application imports were executed here. Shared dependencies are identified risks, not automatically authorized transfers.

## Checkpoint verification

The 913 current source/test/script/migration/configuration paths were compared with the accepted checkpoint. At `2026-10-27T17:00:05.163257+08:00` there were **zero full-file hash or modification-time differences**. A second observation at `2026-10-27T17:00:47.847885+08:00` also found no changes or added paths. Branch/commit, scoped Git status and worktree registry matched across this review. Checkpoint is **STABLE for bounded sampled evidence**, not a continuing freeze. The earlier 90.39-second watch remains historical evidence; this review does not claim a new continuous watcher or renewed process/session inspection. Revalidate again before any future authorized capture.

## Worktree safety — FAIL

A Git worktree is source separation, not network/credential isolation. The proposed base contains tracked settings, Compose and frontend proxy configuration. Current settings load a relative .env and can also inherit environment variables. Local default database/Redis ports overlap existing shared-service ports; Compose defines fixed service/container/network/volume names. Merely omitting .env from transfers does not prevent inherited credentials, shared local databases, external calls or accidental Compose usage. Absence of tracked .env files does not prove an isolated environment. No credentials were read.

No destination exists, so no enforceable no-egress boundary or synthetic-only connection guard has been verified. The requirement that a destination cannot accidentally reach production is therefore **not met**. A no-start instruction is useful containment for static review but is not a technical network-isolation PASS. Do not create a full checkout containing runnable production configuration under a claim that all excluded configurations were kept out; a normal worktree inherits tracked files from its base.

The next safety proposal must specify an isolated runtime/network with default-denied outbound access, synthetic PostgreSQL/Redis only, no production volumes/networks/sockets or host credential delivery, an allowlisted/sanitized environment, dedicated container/port/project identities, and negative tests proving forbidden targets cannot be reached. Alternatively, propose non-executable evidence-only directories instead of runnable worktrees; that is a changed Stage A scope requiring explicit owner approval, not an unannounced substitute. No sandbox/network policy or application guard was installed here.

## Authentication drift — protected

Exact previously affected path: `C:\Users\anadh\Development\indian-ott-tracker\app\core\session_policy.py`. Earlier Phase 26 SHA-256: `e665fec9a0d6a442e2867ef73b5e82005ff70342fb42cdd752e7381f0709bf5b`. Accepted-checkpoint and current SHA-256: `2ffe4cc4cffac1b438953496bf3f7705c29824babef8254a4292f7cb39e37b4d`. No new authentication-path hash differences from the accepted checkpoint were detected in the inspected app source. The historical change remains unexplained; writer, intended scope and authorization are unconfirmed. Only file hashing/metadata was performed: no content investigation, authentication test, modification or transfer was undertaken. It remains a protected blocker for broader integration.

## Precise candidate subset — 42, held rather than approved

These source paths are listed for owner review only; the decision JSON provides their exact absolute destination and hash. No path below is presently eligible for execution.

- `C:\Users\anadh\Development\indian-ott-tracker\app\api\v1\series_account.py` → `C:\Users\anadh\Development\otttracker-tv-series\app\api\v1\series_account.py`.
- `C:\Users\anadh\Development\indian-ott-tracker\app\api\v1\series_public.py` → `C:\Users\anadh\Development\otttracker-tv-series\app\api\v1\series_public.py`.
- `C:\Users\anadh\Development\indian-ott-tracker\app\models\series.py` → `C:\Users\anadh\Development\otttracker-tv-series\app\models\series.py`.
- `C:\Users\anadh\Development\indian-ott-tracker\app\repositories\series_repository.py` → `C:\Users\anadh\Development\otttracker-tv-series\app\repositories\series_repository.py`.
- `C:\Users\anadh\Development\indian-ott-tracker\app\schemas\series.py` → `C:\Users\anadh\Development\otttracker-tv-series\app\schemas\series.py`.
- `C:\Users\anadh\Development\indian-ott-tracker\app\services\series_availability.py` → `C:\Users\anadh\Development\otttracker-tv-series\app\services\series_availability.py`.
- `C:\Users\anadh\Development\indian-ott-tracker\app\services\series_ingestion.py` → `C:\Users\anadh\Development\otttracker-tv-series\app\services\series_ingestion.py`.
- `C:\Users\anadh\Development\indian-ott-tracker\app\services\series_jobs.py` → `C:\Users\anadh\Development\otttracker-tv-series\app\services\series_jobs.py`.
- `C:\Users\anadh\Development\indian-ott-tracker\app\services\series_metadata.py` → `C:\Users\anadh\Development\otttracker-tv-series\app\services\series_metadata.py`.
- `C:\Users\anadh\Development\indian-ott-tracker\app\workers\series_tasks.py` → `C:\Users\anadh\Development\otttracker-tv-series\app\workers\series_tasks.py`.
- `C:\Users\anadh\Development\indian-ott-tracker\frontend\src\features\tv\accessibility.jsx` → `C:\Users\anadh\Development\otttracker-tv-series\frontend\src\features\tv\accessibility.jsx`.
- `C:\Users\anadh\Development\indian-ott-tracker\frontend\src\features\tv\Account.jsx` → `C:\Users\anadh\Development\otttracker-tv-series\frontend\src\features\tv\Account.jsx`.
- `C:\Users\anadh\Development\indian-ott-tracker\frontend\src\features\tv\api.js` → `C:\Users\anadh\Development\otttracker-tv-series\frontend\src\features\tv\api.js`.
- `C:\Users\anadh\Development\indian-ott-tracker\frontend\src\features\tv\Calendar.jsx` → `C:\Users\anadh\Development\otttracker-tv-series\frontend\src\features\tv\Calendar.jsx`.
- `C:\Users\anadh\Development\indian-ott-tracker\frontend\src\features\tv\Catalogue.jsx` → `C:\Users\anadh\Development\otttracker-tv-series\frontend\src\features\tv\Catalogue.jsx`.
- `C:\Users\anadh\Development\indian-ott-tracker\frontend\src\features\tv\components.jsx` → `C:\Users\anadh\Development\otttracker-tv-series\frontend\src\features\tv\components.jsx`.
- `C:\Users\anadh\Development\indian-ott-tracker\frontend\src\features\tv\config.js` → `C:\Users\anadh\Development\otttracker-tv-series\frontend\src\features\tv\config.js`.
- `C:\Users\anadh\Development\indian-ott-tracker\frontend\src\features\tv\Details.jsx` → `C:\Users\anadh\Development\otttracker-tv-series\frontend\src\features\tv\Details.jsx`.
- `C:\Users\anadh\Development\indian-ott-tracker\frontend\src\features\tv\hooks.js` → `C:\Users\anadh\Development\otttracker-tv-series\frontend\src\features\tv\hooks.js`.
- `C:\Users\anadh\Development\indian-ott-tracker\frontend\src\features\tv\navigation.css` → `C:\Users\anadh\Development\otttracker-tv-series\frontend\src\features\tv\navigation.css`.
- `C:\Users\anadh\Development\indian-ott-tracker\frontend\src\features\tv\Navigation.jsx` → `C:\Users\anadh\Development\otttracker-tv-series\frontend\src\features\tv\Navigation.jsx`.
- `C:\Users\anadh\Development\indian-ott-tracker\frontend\src\features\tv\Phase20.test.jsx` → `C:\Users\anadh\Development\otttracker-tv-series\frontend\src\features\tv\Phase20.test.jsx`.
- `C:\Users\anadh\Development\indian-ott-tracker\frontend\src\features\tv\Phase21.test.jsx` → `C:\Users\anadh\Development\otttracker-tv-series\frontend\src\features\tv\Phase21.test.jsx`.
- `C:\Users\anadh\Development\indian-ott-tracker\frontend\src\features\tv\Phase22.test.jsx` → `C:\Users\anadh\Development\otttracker-tv-series\frontend\src\features\tv\Phase22.test.jsx`.
- `C:\Users\anadh\Development\indian-ott-tracker\frontend\src\features\tv\Phase23.test.jsx` → `C:\Users\anadh\Development\otttracker-tv-series\frontend\src\features\tv\Phase23.test.jsx`.
- `C:\Users\anadh\Development\indian-ott-tracker\frontend\src\features\tv\presentation.js` → `C:\Users\anadh\Development\otttracker-tv-series\frontend\src\features\tv\presentation.js`.
- `C:\Users\anadh\Development\indian-ott-tracker\frontend\src\features\tv\README.md` → `C:\Users\anadh\Development\otttracker-tv-series\frontend\src\features\tv\README.md`.
- `C:\Users\anadh\Development\indian-ott-tracker\frontend\src\features\tv\sections.js` → `C:\Users\anadh\Development\otttracker-tv-series\frontend\src\features\tv\sections.js`.
- `C:\Users\anadh\Development\indian-ott-tracker\frontend\src\features\tv\test\catalogueFixtures.js` → `C:\Users\anadh\Development\otttracker-tv-series\frontend\src\features\tv\test\catalogueFixtures.js`.
- `C:\Users\anadh\Development\indian-ott-tracker\frontend\src\features\tv\test\fixtures.js` → `C:\Users\anadh\Development\otttracker-tv-series\frontend\src\features\tv\test\fixtures.js`.
- `C:\Users\anadh\Development\indian-ott-tracker\frontend\src\features\tv\test\routeFixtures.js` → `C:\Users\anadh\Development\otttracker-tv-series\frontend\src\features\tv\test\routeFixtures.js`.
- `C:\Users\anadh\Development\indian-ott-tracker\frontend\src\features\tv\tv.css` → `C:\Users\anadh\Development\otttracker-tv-series\frontend\src\features\tv\tv.css`.
- `C:\Users\anadh\Development\indian-ott-tracker\frontend\src\features\tv\Tv.test.jsx` → `C:\Users\anadh\Development\otttracker-tv-series\frontend\src\features\tv\Tv.test.jsx`.
- `C:\Users\anadh\Development\indian-ott-tracker\frontend\src\features\tv\TvApp.jsx` → `C:\Users\anadh\Development\otttracker-tv-series\frontend\src\features\tv\TvApp.jsx`.
- `C:\Users\anadh\Development\indian-ott-tracker\frontend\src\features\tv\types.js` → `C:\Users\anadh\Development\otttracker-tv-series\frontend\src\features\tv\types.js`.
- `C:\Users\anadh\Development\indian-ott-tracker\tests\test_series_phase2.py` → `C:\Users\anadh\Development\otttracker-tv-series\tests\test_series_phase2.py`.
- `C:\Users\anadh\Development\indian-ott-tracker\tests\test_series_phase21.py` → `C:\Users\anadh\Development\otttracker-tv-series\tests\test_series_phase21.py`.
- `C:\Users\anadh\Development\indian-ott-tracker\tests\test_series_phase22.py` → `C:\Users\anadh\Development\otttracker-tv-series\tests\test_series_phase22.py`.
- `C:\Users\anadh\Development\indian-ott-tracker\tests\test_series_phase4.py` → `C:\Users\anadh\Development\otttracker-tv-series\tests\test_series_phase4.py`.
- `C:\Users\anadh\Development\indian-ott-tracker\tests\test_series_phase5.py` → `C:\Users\anadh\Development\otttracker-tv-series\tests\test_series_phase5.py`.
- `C:\Users\anadh\Development\indian-ott-tracker\tests\test_series_phase6.py` → `C:\Users\anadh\Development\otttracker-tv-series\tests\test_series_phase6.py`.
- `C:\Users\anadh\Development\indian-ott-tracker\tests\test_series_phase7.py` → `C:\Users\anadh\Development\otttracker-tv-series\tests\test_series_phase7.py`.

## Approval required and next action

**No execution approval should be sought for the current worktree proposal while safety FAIL remains.** The next owner decision is whether to approve preparation/isolated validation of an enforceable synthetic-only runtime boundary or to change Stage A to non-executable evidence capture. Neither decision authorizes production, source changes or worktree creation.

After that safety gate passes, submit a revised exact manifest limited to the 42 TV-owned candidates, with all migrations/Pinterest/shared-Celery/configuration/authentication/recovery transfers removed, for explicit approval. That later approval must name the destination/base/branch, environment policy, exact file hashes, no-overwrite transfer protocol, source-preservation/rollback procedure and a current write-free capture interval. Pinterest ownership, joint Celery changes, migration repair and shared dependency splits require separate approvals. Do not apply the pending Celery patch.

Only local review report/evidence files were written. Existing uncommitted work, prior manifests and source/index were preserved. No worktrees, transfers, migrations, tests, containers, services, credentials, media or production connections were created or changed. All deployment/security holds remain. Existing 137/28 test results were not rerun or presented as new passes.
