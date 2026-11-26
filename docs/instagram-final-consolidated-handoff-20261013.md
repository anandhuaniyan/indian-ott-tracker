# Final OTTTracker Instagram controlled-release handoff

Prepared 2026-10-13. RECOMMENDATION: HOLD DEPLOYMENT. All remaining authorized local/offline preparation is complete. One immediate authorization is needed for the exact prepared targeted schema capture; external administrator actions and a later controlled release/configuration approval remain mandatory. No production or Sequence Finder code was changed. No new restore or full database export occurred during this consolidation.

CURRENT_PRODUCTION_HEALTH: PASS
ORIGINAL_PROTECTED_SERVICES_UNCHANGED: PASS — all 22 original running services match; final read-only capture 2026-10-13T10:48:42.055Z
INVENTORY_DRIFT_RESOLVED: PASS for current state — 22/22; unchanged strict gate passes; no inventory exception activated
SCHEMA_MISMATCH_CAUSE: UNRESOLVED — restored schema text is unavailable
REAL_SCHEMA_DIFFERENCE: NOT CONFIRMED; representation-only difference also not confirmed
BACKUP_ARCHIVE_INTEGRITY: PASS — current SHA256 and original evidence match
BACKUP_CERTIFIED: NO
API_CANDIDATE_READY: PASS for immutable image/source/runtime verification; deployment blocked
FRONTEND_CANDIDATE_READY: PASS for immutable assets/config and browser tests; deployment blocked
OAUTH_SECURITY: PASS for reviewed code/offline tests; live Meta authorization not performed
CREDENTIAL_LOGGING: PASS for candidate API/Nginx; overall release logging remains blocked by external settings
CLOUDFLARE_EDGE_LOGGING: UNVERIFIED
ACCOUNT_PIN_CONFIGURATION: FAIL in current production; exact two-key delta prepared, not applied
AUTOMATIC_PUBLISHING_DISABLED: PASS for candidate code and inspected consumer scope
RELEASE_GATE: prepared compatibility PASS; release readiness FAIL — Verified backup too old
ROLLBACK_READY: PASS for immutable targets and config-only validation; execution not authorized
OFFLINE_TESTS: PASS — 109 Python, 45 frontend, 28 backup, 48 release-gate, five diagnostic comparison tests; zero skips
SAFE_TO_REQUEST_CONTROLLED_DEPLOYMENT: NO

PRODUCTION_DEPLOYED: NO
PRODUCTION_RESTARTED: NO
PRODUCTION_MIGRATED: NO
PRODUCTION_ENV_CHANGED: NO
INSTAGRAM_POSTS_PUBLISHED: NO

## Current authority and candidates

New immutable review-only authority: release-manifest-consolidated20261013.json, bound to baseline-consolidated20261013.json. The old baseline/manifest/artifact evidence remains unchanged. Fresh read-only production evidence was captured before and after validation; all original identities/images/environment fingerprints/host configuration/mounts/ports/network/volumes/startup/schema/revision remain compatible with the original guards. API health is 200, Redis PONG, PostgreSQL c12a2026merge. Inventory returned from 26 to 22 through changes outside this task; no container was stopped, deleted or changed here. Historical four QA identities cannot be fully reconstructed from hashed failed-run evidence, and they are absent from current running and all-container inspection. Therefore no proposed inventory filtering is necessary and no count/ownership guard was relaxed. Other stopped historical containers were inspected without modification.

Production API/rollback: sha256:6cd54116ada1e17d6b05169ba084eadabd2da582a65621c74b857b4958d37d6d.
Production frontend/rollback: sha256:01c7d70fe7e54975d4d3fe79ebaf98550effde902cf53aca3fbd83738614df01.
Candidate API: sha256:58451266aa0d5bd5e488786f0c967c54278da59e3f512e8c823b88900dc241b0.
Candidate frontend: sha256:b80827b77c58eb8203119e6499c7875fa610ac12f646236ccaf3818925cceae2.

Both existing candidates were verified by tag/image identity and complete reviewed runtime/source/asset/dependency hashes. No rebuild occurred. API changes remain the same nine reviewed files; no migrations, dependency changes or unrelated Reader/Chess/Sequence Finder implementation was added to the candidate. API startup is python release_start.py, user 10001:10001, and verifies the exact revision in a read-only transaction before starting Uvicorn. Four startup regression cases passed. The root Dockerfile invokes Alembic and remains prohibited for this release.

Only api/frontend are proposed release targets. Current worker/beat/tunnel/PostgreSQL/Redis and all other services are protected. Config-only validation of release/rollback fragments confirms unchanged environment inputs, protected services, networks/volume definitions and no build fallback/pull. Rollback is image-only to the two current baseline images, preserving startup/runtime/environment; it does not restore DB or migrate. See rollback-plan.md for trigger/sequence details, with stale backup-export notes superseded by this handoff. Old OAuth logging returns on rollback, so an approved OAuth-blocking step must precede emergency rollback.

## Security and consumers

Reviewed 256-bit state/proof generation, ten-minute signed Redis attempts, atomic single-use GETDEL, live initiating-session/credential-version and ADMIN-role binding, Secure/HttpOnly/__Host Lax proof cookie and unchanged Strict authentication cookies. Actual offline Edge redirects pass; no authentication credentials are placed in URLs. Exact Page/Instagram pin enforcement, direct Meta relationship verification, app-bound token validity, expiry/data-access expiry, scopes/granular targets and read-only publishing-limit probe precede approved database token storage. Error stages are fixed/sanitized; no exception/token/code response is shown. Existing token storage remains the approved DB table; tokens are not application-level encrypted in that existing Text column, and no new encryption-at-rest claim is made. No raw credentials are written outside that approved storage or private sensitive schema evidence.

Admin status/start routes enforce authenticated authorization. Callback uses the OAuth proof rather than requiring the Strict cookie. Frontend /admin/instagram, own-property stage lookup, unknown/prototype stage cases, expired/denied/error handling and server-confirmed success pass. Full reviewed candidate graph browser tests run with all remote traffic intercepted.

The candidate publishing hold is unconditional code before both workflow token/DB access and low-level media/create/publish requests. No environment toggle or account connection releases it. Tests cover 24 backlog attempts and low-level paths without requests or post mutation. Current DB still has three review rows and zero token rows. Worker/beat retained source and images are unchanged and contain no Instagram publishing task/schedule. Current n8n read-only inspection: seven workflows, two active, zero Instagram/Meta matches, no credentials read. The 24 local creative records are assets rather than an evidenced scheduled publishing queue. Arbitrary inaccessible external automations are not certified safe.

## Logging and configuration

Candidate API logging redacts normalized/trailing/encoded/malformed callbacks, sensitive diagnostics, cookies/headers and tracebacks. Candidate Nginx logs method/safe normalized path/status without queries, cookies, Authorization or referers and overrides inherited combined logs. Nginx error logging is suppressed server-wide to prevent upstream URI/cookie exposure; this reduces non-OAuth diagnostics and requires explicit operational signoff. Real isolated Nginx regression tests pass.

Local tunnel configuration is mounted read-only, has no explicit logging directives/debug override, and the API has no tracing-agent environment keys. Cloudflare edge/Logpush/Workers/APM retention remains UNVERIFIED. administrator-actions-consolidated-20261013.md contains the exact requested review of full URL/query/header/body/cookie capture, destinations/retention and origin exception tracing. No external settings were changed.

Current nonsecret app ID, callback and site URL match the request. META_FACEBOOK_PAGE_ID and META_EXPECTED_INSTAGRAM_ACCOUNT_ID are both absent. proposed-account-pins-20261013.env.review contains only those exact two values (1367686773098391 and 17841422260781741). The delta was not applied; no secret rotation is proposed. A later explicitly reviewed environment/post-stage comparison must permit only those two exact additions while continuing to reject all unrelated environment changes. The current manifest still prohibits production environment changes and deployment.

## Backup and schema evidence

Archive current-c12.dump remains immutable with SHA256 a6abd06f1e8af385cd53eccd7e58043e99005df27a870ae0c66ab403f9e1fbff. All ten original archive/checksum/forensic files retain their hashes. Checksum collision and durable evidence fixes pass their current offline tests. Existing valid LF/CRLF checksums are reused, mismatches reject, missing checksum creation is exclusive/fsynced, certification is staged/ACL-checked then committed atomically without replacing history. Pending reports cannot announce VERIFIED. The archive remains UNVERIFIED, no certificate exists, and its 30-day retention clock has not started; no automatic deletion.

Earlier authorized restore exit 0, revision and all 83 counts passed. Expected schema hash 2bbc746660290aaca1a8040b842a0f7f72e81398cbc3ccc551bc0414bdd4d420 differs from actual 710cd7d6998a1a4db129a6a7524e0fd3c4c588fd568b3c30c9827afe46c9cdd3. The attempted targeted run captured only source raw/normalized schemas before inventory stopped it; the source exactly reproduced the expected hash. Raw schemas remain ACL-restricted and are not copied into this report. Header/owner/version/ordering hypotheses are not proven causes. No comparator normalization was changed.

Prepared targeted-schema-procedure-consolidated-20261013.md gives the exact one-attempt command, assertions, raw/normalized/schema-version retention and cleanup. New compare-schema-evidence.cjs is diagnostic only, preserves full block bytes, hashes identifiers/definitions and cannot authorize certification. Five offline positive/negative tests prove changed/missing definitions and header differences cannot be mislabeled as ordering-only. After private statement/object review, a comparator change may be proposed only with evidence and fail-closed complete inventory/definition coverage; unknown objects remain errors. The existing hash gate stays unchanged.

The new manifest retains the older verified backup reference explicitly as historical evidence rather than falsely pointing to an uncertified certificate. Release readiness rejects it as too old. After authorized successful certification, bind the new certificate hash to a new immutable manifest and re-run the unchanged freshness/approval guards. The existing archive does not need another full export to diagnose its schema mismatch; actual freshness at release time remains mandatory.

## Exact remaining actions

1. Immediate authorization: execute the single prepared targeted schema-capture/restore procedure against this existing archive now that the strict inventory gate passes. No new export, normalization changes, publishing or deployment. This is the only additional execution approval needed to finish the blocked diagnostic work. If it proves a structural or representation mismatch, retain evidence and propose the minimum correction for review; do not silently certify or retry.
2. Administrator action: provide sanitized confirmation of Cloudflare edge/tunnel/APM credential-retention controls and accept the documented Nginx diagnostic tradeoff. Confirm Meta's exact HTTPS callback/app permissions before later OAuth. Inaccessible settings cannot be replaced by a local PASS.
3. Later controlled-release approval, only after backup certification: approve the exact two-key account-pin delta and the API/frontend-only controlled execution/post-stage/rollback procedure, retaining the hard publishing hold. Refresh immutable baseline/manifest within the one-hour and verified-backup-within-24-hours limits. Current configuration guards remain exact until that explicit approval; no generic Dockerfile/Alembic startup. Live OAuth and publishing are separately outside this release approval.

## Validation and review evidence

Current results: 109 Python tests including OAuth/security, 12 real Edge browser cases, Uvicorn/Nginx redaction, 26 publishing hold cases and four startup cases; 45 frontend tests covering route and admin flows; 28 backup diagnostics/certification tests; 48 gate regression checks against the new handoff manifest; five diagnostic schema-comparison tests. No missing chess dependency or skipped tests. One existing Starlette/httpx TestClient deprecation warning. Sandbox-only frontend/read access and stalled Python test execution were resolved by running the authorized offline tests with reviewed elevated access. Initial default gate test targeted an obsolete reviewed manifest and rejected its Dockerignore hash; rerun against the complete/new immutable manifest passed without changing guards or historical files.

Evidence: consolidated-audit/baseline dated snapshots, candidate-verification-consolidated-20261013.json, compose-verification-consolidated-20261013.json, gate-test-results-handoff-20261013.json, n8n-consumer-current-20261013.json and local-logging-consumers dated report. Reviewed existing implementation-vs-production.diff and current candidate source/runtime matches, migration-free startup, publishing hold and diagnostic/checksum diffs. New local preparation scripts only capture/read/compare/save exclusive evidence; production acceptance modules were unchanged. New release handoff manifest hashes the prepared diagnostic scripts and keeps all approval flags false.
