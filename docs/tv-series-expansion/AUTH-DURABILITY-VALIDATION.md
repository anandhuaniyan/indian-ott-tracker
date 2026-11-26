# Authentication durability validation

24 October 2026, Asia/Singapore. **AUTHENTICATION DURABILITY: BLOCKED. No zero-loss recovery claim.** Companion AUTH-SECURITY-REMEDIATION.md identifies the one local startup fix; authentication runtime is unchanged.

## Authoritative state and acknowledgement gap

PostgreSQL `auth_sessions` stores hashed session identity, kind, generation, subject, issue/expiry and revocation. Reads require current-primary safety and current expiry/revocation; Redis is not affirmative session evidence. The local revocation fence provides another denial record, but storage separation on the same recovery host does not establish independent durability. `auth_recovery_checkpoint` binds current security state to the witness. Security fingerprint includes account password/status/role/version, reset/verification tokens, sessions, fence and relevant signing/configuration state.

`recovery_admission.transition` checks current admission, prepares a witness transition, runs the operation, validates its write footprint, commits a checkpoint and publishes it. The implemented success path does not require a qualified independent durable WAL/event receipt. Multi-process witness CAS can serialize a prototype transition; it does not establish the provider's storage/admin failure domain or history retention. A local primary's synchronous_commit=on protects its local commit, not every independent recovery boundary.

The existing negative control rolled back database, fence, reference, configuration and controller reference together and accepted an historical cookie. Without an independently retained reference this rollback is undetectable. This is a **FAIL of the required guarantee**, not a successful recovery case. Account/password/admin invalidations can likewise disappear when their trusted history disappears. Fail closed while integrity is unknown; never bootstrap trust from the stale restored database.

## New measurements and exact scope

- Eleven migration/startup records: PASS. Actual fresh c13→c14→c15→s01 additive upgrade preserves every original fixture row; refusals and repeated startup do not change schema/records. Both security downgrades explicitly refuse. API forward→previous-gated→forward replacement preserves exact fixture state. No session was issued through a fake authority in these drills.
- Four service records: PASS. Two API instances share the same disposable PostgreSQL/Redis; missing-authority HTTP and WebSocket admission remains denied consistently. Abrupt API interruption/restart and Redis loss do not open that gate. With QA PostgreSQL paused, a new candidate exits78; after recovery it does not migrate or release quarantine. These are availability/fail-closed checks, not authenticated concurrency, durability or capacity qualification.
- Thirty-one local contracts per image: PASS. Local witness loss/restart, stale references, pending tickets, write footprints and middleware admission contracts retain their stated assumptions. Tests that substitute a provider are labelled; no simulation is called independent storage.

No new live trusted login, acknowledged logout or account reset was performed. Real successful user/admin login/logout/password/token/WS lifecycle under a retained emulated reference was previously exercised in auth-final-recovery-qualification.md (138phase receipts). Runtime is unchanged, so those conditional results were reused rather than relabelled as new independent proof. Expiry, invalid credentials, fixation, CSRF, cross-user/privilege isolation and TV private writes remain fixture-covered but trusted-provider production acceptance remains BLOCKED. No rate limit, timeout or hash cost was reduced.

## Recovery scenarios and decisions

- Current PG/Redis/authority retained and both gated images: prior conditional lifecycle PASS; new startup/replacement and denial PASS. Actual independent recovery qualification BLOCKED.
- Old Redis with current PostgreSQL/security authority: prior conditional rejection PASS; no affirmative Redis fallback introduced. Independent rate-limit history after Redis rollback remains unqualified.
- Old PostgreSQL with a surviving trusted reference: prior quarantine and stale-release refusal PASS. New startup guard adds no authority; an old DB with the same head can pass its schema check while authentication must remain quarantined.
- Missing/corrupt/stale fence or reference: prior conditional fail-closed tests PASS. Actual independent-provider failure-domain/retention proof absent.
- All trusted references rolled back together: demonstrated unsafe negative control remains FAIL; no local file or schema guard can detect this without an external surviving reference.
- Complete physical/WAL replay to trusted target: prior mechanics PASS. Missing WAL stopped recovery; no forced promotion. Production off-host continuity, independent acknowledgement-time receipt and continuous <=15minute RPO remain BLOCKED.
- Older ungated application rollback: prior authenticated-cookie acceptance while quarantine was active remains FAIL. Keeping database tables does not compel older code to validate them.

## Requirements before durable authentication PASS

Supply a genuine independently administered/stored QA authority with protected monotonic latest reference, integrity/freshness/identity validation and audit/retention/deletion evidence. Application capability may publish a bounded security transition but cannot erase history, rewind the reference, release quarantine or roll back the image policy floor. Require independently durable history through every acknowledged security change, with receipts bound to exact checkpoint/database commit; after any uncertainty stay closed. Verify complete WAL/timeline continuity and no loss of logout/password/reset/account/admin/key invalidations through supported restore scenarios, including concurrent instances and both exact secure images.

Required RPO maximum15minutes/preferred<=5minutes is separate from **zero lost acknowledged revocations**. A fresh logical dump or asynchronous archive after success cannot alone satisfy the latter. A protected current full production backup and secure restoration authorization remain absent; no personal production dump was restored. Existing old dump assessment in FULL-BACKUP-RECOVERY-QUALIFICATION.md remains unchanged.

No production persistence/configuration or auth runtime was changed. The new launcher reduces unapproved DDL risk but cannot clear authentication durability.
