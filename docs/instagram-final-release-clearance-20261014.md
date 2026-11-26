# Instagram final release clearance — 2026-10-14

Decision: HOLD. SAFE_TO_REQUEST_CONTROLLED_DEPLOYMENT: NO.

SCHEMA_COMPARATOR_FIX: PASS — approved locally, restricted to the exact previously reviewed source/restored hashes plus complete projected-byte equality. Original hashes are retained; no arbitrary equivalent new expressions are accepted.
FIVE_SCHEMA_EQUIVALENCES: VERIFIED against retained private captures, not a new restore.
ARCHIVE_SHA256: PASS — expected SHA256 a6abd06f1e8af385cd53eccd7e58043e99005df27a870ae0c66ab403f9e1fbff; existing checksum reused and ACL checks passed before baseline failure.
ISOLATED_RESTORE: NOT RUN — preflight failed before any restore container creation.
DATABASE_REVISION: PASS in preflight; historical archive restore c12a2026merge retained.
ALL_83_TABLE_COUNTS: historical PASS, NOT REVALIDATED in this invocation.
SCHEMA_EQUIVALENCE: PASS for retained approved pair; NOT REVALIDATED in a new restore.
BACKUP_CERTIFIED: NO.
BACKUP_RETENTION_START: NOT STARTED.
BACKUP_RETENTION_EXPIRY: NOT SET.
PRODUCTION_BASELINE: FAIL.
OAUTH_SECURITY: PASS from existing focused offline evidence; code unchanged, no live authorization performed.
CLOUDFLARE_LOGGING: UNVERIFIED — previous legitimate read-only request returned 403. No permission bypass or repeated access attempt.
NGINX_DIAGNOSTIC_TRADEOFF: DOCUMENTED — server-wide error-log suppression reduces operational diagnosis. Candidate safe access logs omit callback query/cookies/authentication/referer. Separate approval still required.
ACCOUNT_PIN_CONFIGURATION: READY as unapplied exact-two-variable proposal, Page 1367686773098391 and Instagram 17841422260781741; app 1091972979889837. No production configuration changes.
AUTOMATIC_PUBLISHING_DISABLED: YES in reviewed candidate; no publishing occurred.
API_CANDIDATE_READY: YES for the prior reviewed current API base; baseline release clearance remains blocked.
FRONTEND_CANDIDATE_READY: NO against the newly changed production frontend; prior verified image preserved, not rebuilt or deployed.
PRODUCTION_GAME_COUNT: 25 in retained catalogue observation; NOT freshly fetched after guard failure.
RELEASE_GATE: FAIL for production readiness, PASS offline fail-closed checks.
ROLLBACK_READY: NO for current frontend until new baseline transition is reviewed; previous image-only targets are preserved as historical plans.
OFFLINE_TESTS: PASS — 43 comparator-proposal/backup-diagnostic/certification tests, 16 approved-comparator tests, 48 offline release-gate checks. Existing OAuth/browser/frontend/startup results reused. No skipped tests in these fresh runs.
PRODUCTION_UNCHANGED: YES by this task; externally changed frontend was detected. This does not claim equivalence to yesterday's baseline or a successful before/after certification preservation check.
DISPOSABLE_CONTAINER_REMOVED: NOT APPLICABLE — no disposable container created.
SAFE_TO_REQUEST_CONTROLLED_DEPLOYMENT: NO.

## Exact stop evidence

Certification invocation returned exit 1 before restore. Immutable diagnostic entry:
ops/instagram-oauth-controlled-release-20261013/backups/20261013T054955359Z-1dc601ff/diagnostic-f60f8037-3443-4179-b05d-39b711ac8ee2-0039.json
Check ID: baseline.before; timestamp 2026-10-13T16:29:19.762Z (2026-10-14 00:29:19.762 Asia/Singapore).

Changed service: indian-ott-tracker-frontend-1.
Expected image: sha256:6e3408f4fdf6daf0f82d101863d63bfb23ca1d6b8a7a50a5e76944f70835d17d.
Expected image-string fingerprint: ea96a02bedd80eaa907aee4d15a40fa2a60c9c8b1cc7310a1f6afa664fc2fd44.
Actual image-string fingerprint: db2cae59e3ec4c4c9cb79afe4d7b0864d8c16d3cc9a43648c9e5930489c99779 (71-character image ID, redacted evidence retains its hash).
Container identity, created/start times, config fingerprint and generated network identity also differ. No identity exception was added. Full raw current ID was not retained; do not infer it from the fingerprint.

Live baseline counts also differ: movies 47545 → 47635; game_scores 9 → 10; multiplayer_matches 22 → 23. Live activity is not evidence of archive corruption. Archive count requirements remain tied to archive-derived counts and original critical snapshot counts, not these later live values. Revision and source schema baseline checks passed before the stop.

## Local implementation and review

New schema-comparator-approved.cjs wraps the existing tested projection and permits only the reviewed exact schema pair or exact original source. Hash pinning rejects any unknown additional/missing/modified definitions; complete projected text must still match. Sixteen tests cover the retained exact pair, original source, modified/missing object classes and added functions, triggers or columns. The original proposal remains unchanged.

New verify-authorized-backup-final-20261014.cjs retains all original revision, 83 counts, critical counts, ACL, isolation, archive immutability, production-preservation and atomic certification checks. It adds explicit expected archive SHA256/checksum preflight, current source schema capture and durable private schema evidence, then approved full-schema comparison in place of strict textual equality. Original strict hashes are retained in certification evidence. Expected/actual journal direction was reviewed and corrected locally after the stopped invocation; no invocation was retried. Historical verifier scripts and evidence are unchanged.

Exact verifier diff: certification-clearance-verifier-20261014.diff. Scope: these new verifier/comparator/tests and immutable reporting artifacts only; no game/Sequence Finder modifications.

The release-gate test reporter initially refused to overwrite its existing immutable result (EEXIST). A new dated test-runner copy writes a new result; all 48 offline checks passed, without invoking Docker or changing acceptance predicates.

## Specific remaining actions

1. Review the documented frontend release that replaced the baseline image. Authorize/evidence an immutable baseline reconciliation including current frontend features and legitimate live activity, then assess whether the existing Instagram frontend must be rebased. Do not accept an unexplained image replacement or silently reset expectations. The certification invocation stopped; no automatic retry. A renewed explicit certification authorization is required after prerequisite reconciliation.
2. Administrator: inspect Cloudflare HTTP/Workers Logpush datasets and fields, Log Explorer retention, destination/filter settings, and external APM tracing. Confirm callback code/state query, Authorization/Cookie headers, request bodies and sensitive exception locals are excluded/redacted before retention. Provide sanitized evidence using legitimate read-only access. Approve the documented Nginx diagnostic tradeoff separately.
3. After backup certification and fresh baseline/candidate readiness, separately approve applying only the two account-pin additions and controlled deployment. No deployment plan is cleared by this report.

No new export, production write/restart/migration/environment modification, Instagram authorization/publishing or archive deletion occurred. Thirty-day retention will begin only upon successful future certification; no automatic deletion is scheduled.
