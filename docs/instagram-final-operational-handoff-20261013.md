# Final Instagram operational handoff — 2026-10-13

RECOMMENDATION: HOLD. No deployment/configuration/production write occurred. No restore container was created: the authorized diagnostic invocation stopped at the unchanged API-image baseline assertion after source-schema capture succeeded. The one actual restore authorization remains unused, but the baseline transition must be reviewed before safely continuing it. No automatic retry occurred.

BACKUP_SCHEMA_ROOT_CAUSE: UNRESOLVED; current execution stopped on changed production API image before restore.
BACKUP_SCHEMA_EQUIVALENCE: UNVERIFIED; source still reproduces 2bbc746660290aaca1a8040b842a0f7f72e81398cbc3ccc551bc0414bdd4d420, restored SQL unavailable.
BACKUP_CERTIFIED: NO; no certificate exists and retention clock has not started.
PRODUCTION_HEALTH: PASS — API 200, Redis PONG/7.4.10, c12a2026merge, healthy production services.
OAUTH_SECURITY: PASS for candidate implementation/offline tests; no live authorization.
ACCOUNT_PIN_CONFIGURATION_READY: REVIEW DELTA READY; production values remain absent/not applied.
CLOUDFLARE_LOGGING: Local candidate protections PASS; edge/APM UNVERIFIED.
AUTOMATIC_PUBLISHING_DISABLED: PASS for candidate and inspected consumer scope.
API_CANDIDATE_READY: New local rebase verified; deployment authority pending.
FRONTEND_CANDIDATE_READY: New local rebase verified; deployment authority pending.
RELEASE_GATE: BLOCKED correctly by production baseline transition and uncertified/stale backup authority.
ROLLBACK_READY: Executable guarded procedure/post-stage checks prepared; current authority reconciliation required before use.
TEST_RESULTS: 109 Python + 45 frontend + 28 backup + five schema diagnostic + 14 execution-guard + 48 release-gate checks passed. New frontend graph: 12 browser cases passed cleanly on rerun; new Nginx fixture passed. No skipped tests.
PRODUCTION_UNCHANGED: YES by this task; observed production identities/configuration/environment/network/mounts stable across independent work. Original approved API/frontend baseline had already changed externally.
INSTAGRAM_POSTS_PUBLISHED: NO.
SAFE_TO_DEPLOY: NO.

## Concrete baseline drift and local resolution of candidate regression

Current production API: sha256:c991c222d78e02fa43036ff951d41108093a2a0f17923ba1dfe6586851b7189c.
Current frontend: sha256:6e3408f4fdf6daf0f82d101863d63bfb23ca1d6b8a7a50a5e76944f70835d17d.

Read-only hashing proves the previous API candidate would revert five current files: app/core/multiplayer.py, app/api/v1/games.py, app/api/v1/games_multiplayer.py, app/core/games/__init__.py, app/core/games/sequence_finder.py. The two old prepared images still exist with their original IDs and were preserved; they are unsafe release targets against this newer production without rebasing. The original baseline/manifests and guards were not altered to force acceptance.

Because this is a specific verified defect, new LOCAL ONLY proposals were built from the observed current production bases, with --network none, no dependency installation, no migration/RUN steps and no database archive in the isolated context:
API proposal: sha256:4be9f806da13531d8e273a6405ab04ec19d18e82b3b34fb5c2ca63af929e4e49.
Frontend proposal: sha256:41341114861c747c58566029f37266d7080b8eb99233bd5f7ebddf3a06e7eeac.

The API overlays only the same nine reviewed Instagram files. Exact full-file/package verification proves every other current API file, including all five game/Sequence Finder files, is preserved. Source Sequence Finder files and its release directory were not modified. The frontend copied all current assets and retains all 171 original non-HTML files byte-identically, then adds a separate shared React/router graph for Instagram. Current Nginx equals the preserved original config; the prior tested logging-only candidate configuration is reusable. Runtime image Config values, dependencies and migration-free release_start.py are unchanged. New graph browser and Nginx tests pass. current-rebase-proposal-manifest-20261013.json records the new IDs and current-image rollback targets as proposals only; releaseAuthorized/guardActivationAuthorized/environmentChangeAuthorized remain false.

## Backup and preserved evidence

The source capture for this stopped task is schema-targeted-32568a32-9666-40b8-98d2-fe9d58bd66fb. Raw and normalized source SQL/version/provenance are ACL-restricted in the approved archive directory. Neither SQL nor sensitive definitions are included in this handoff. Baseline assertion expected old API 6cd54116... but observed c991c222..., independently recorded in final-attempt-baseline-stop evidence. No pg_restore database command or restore container ran. Prior actual restored schema hash 710cd7d6998a1a4db129a6a7524e0fd3c4c588fd568b3c30c9827afe46c9cdd3 remains historical evidence, not a current schema representation. No representation-only or real-object explanation can be established from these hashes alone, and normalization remains unchanged.

Archive SHA256 remains a6abd06f1e8af385cd53eccd7e58043e99005df27a870ae0c66ab403f9e1fbff. All ten original backup/checksum/forensic files still match their recorded hashes. Checksum reuse, durable evidence-before-abort, retained PASS checks, mismatches, write failures and staged atomic certification tests all pass. No certificate, retention start, expiry or deletion schedule was created. Thirty days begin only after real successful certification. No new export is required for the blocked diagnostic comparison.

## Configuration, logging and publishing

Exact review-only delta: META_FACEBOOK_PAGE_ID=1367686773098391; META_EXPECTED_INSTAGRAM_ACCOUNT_ID=17841422260781741. Both remain absent in live production. Existing app ID/callback/site values are unchanged. No secret/environment value was modified. The separate configuration action must approve only these additions and preserve all other environment fields, then bind exact new evidence; no broad environment exception is acceptable. Token storage stays in the existing approved DB table; no new application-level encryption claim or migration is made.

Reviewed secure random signed expiring single-use Redis state, initiating admin-session/proof binding, unchanged Strict authentication and Lax __Host proof cookie, direct exact Page/IG relationship, token app/expiry/permissions, long-lived exchange, sanitized errors/status and frontend admin routing. All live Meta authorization/preflight/publishing remains unperformed. API status deliberately does not claim publishing readiness.

Local tunnel config/command previously revalidated has no explicit debug/logfile directives and no tracing-agent environment keys; current tunnel identity/configuration remains unchanged. Cloudflare edge HTTP logs/Logpush/Workers/APM full URLs, queries, headers/cookies/body and exception locals are still inaccessible/UNVERIFIED. Administrator must exclude/redact callback code/state and token/secret fields before persistence/export and attest destinations/retention. Nginx safe access logs omit query/headers/cookies/referers and normalize callback variants; server-wide error-log suppression reduces upstream and non-OAuth diagnostics and needs explicit signoff. Current production still has older handlers; do not initiate live OAuth before release/configuration/external logging checks pass.

Candidate publishing is unconditional code-held before workflow token/DB access and low-level media calls. Account connection cannot release it; no environment toggle exists. Fresh current worker/beat static checks find zero publishing consumers. Fresh read-only n8n checks find seven workflows, two active, zero Instagram/Meta publishing matches and no credentials read. All 24 creative assets remain untouched by the task; their local SHA256 is recorded in consumer-check-final-20261013.json. Current production remains three review rows/zero token rows. Inaccessible arbitrary external automations are not claimed reviewed.

## Executable controlled procedure and exact remaining actions

controlled-release-reviewed.cjs, execution-post-stage.cjs and execution-stage-capture.cjs form the held executable review package. Default --check is read-only. Execute/rollback require a separate future-expiring permit bound to manifest/executor/post-gate/capture hashes, exact API/frontend scope and no environment/DB/migration/publishing permission. All readiness checks run first. The post-stage guard permits only reviewed replacement IDs/images/compose provenance/automatic endpoint identifiers and retains the original compareBaseline checks for everything else. Its 14 tests reject protected images, environments, host settings, schema/revision/counts, volumes/networks, wrong candidates/IDs and unknown labels. It privately resolves config, prevents builds/pulls/dependency changes, stages API/frontend separately, waits for health and verifies admin status denial and frontend route. No executor lifecycle mode was run; no production execution success is claimed.

Image-only rollback requires its own permit/reference and preserves DB/environments/protected services. The review-only current-proposal rollback targets are the actual new production images, not the stale old images. OAuth blocking before rollback is separately required because old logging returns. Full procedure/approval bindings and held commands are in controlled-release-procedure-final-20261013.md. Current-proposal overrides were prepared but not activated. They are not the old authorized candidate override and need explicit acceptance with the new authority.

Only genuine blockers/actions remain:
1. Review/accept the documented legitimate API/frontend production transition and the verified new proposal package. Bind a new immutable baseline/manifest and reviewed guard transition preserving all other service/environment/network/volume/schema checks; do not edit historical expectations. Then resume the already-authorized single diagnostic restore. An additional actual restore after a comparator fix would need separate authorization. Certification must remain fail-closed until exact schema evidence resolves the mismatch.
2. Operator must provide sanitized Cloudflare edge/APM credential-retention evidence and approve the Nginx diagnostic tradeoff. Exact checklist: administrator-actions-consolidated-20261013.md.
3. Once certified, approve the exact two account-pin additions and the controlled API/frontend-only production procedure under fresh one-hour baseline/24-hour backup evidence. Production configuration, deployment and live OAuth remain outside current authorization. No vague extra investigation is requested.

## Test caveats

One initial new-graph run had 13 passing assertions/tests but a Windows asyncio teardown error; the isolated browser rerun completed all 12 cases cleanly. Existing Starlette/httpx TestClient deprecation persists. No restore was retried. Exact image/source/asset/dependency verification passed for both proposals. Old-authority live preflight failed as designed; a passing offline unit gate is not reported as current release readiness. The unchanged original safety modules were preserved.
