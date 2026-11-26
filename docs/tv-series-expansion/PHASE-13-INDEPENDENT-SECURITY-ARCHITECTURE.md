# Phase 13 — independent security architecture

25 October 2026, Asia/Singapore. **Design recommendation, not an implemented or qualified authority. Production remains NO-GO.** No external resource was provisioned and no quarantined runtime was changed.

## Verified starting point

`ops/tv-series-phase13-20261025/reconciliation.json` verifies 681 protected source files, all 34 Phase 12 manifested artifacts and four frozen archives unchanged. Required reports exist. Git HEAD remains `aa13a7c57ac6a12cb4c4b8bb0d9ea2c782cbc6c1`; the tree is already dirty and was not reset/staged. The Phase 10 statement that the patch was not applied is historical: the later APPROVED-AUTH-PATCH-VALIDATION-20261025.md records its authorized application. Current validator SHA256 `5fe457a6657852ed549f6499333b099c4842d8c67f60aa0895bd69f70df8f780`; startup guard `401f30df72d307908ead97cfa9bcc28664d286ce812b321a5047f14eedc5af43`; approved patch `52ec369b5b8bae8a0a9154fc3badd4901e7505996ee332a32f3d5c5cb80e0c3d`.

Existing prototypes are Phase 12 `history.sql/history.py` and `broker.cjs`, reusing the earlier Ed25519 contract. Their same-host storage/admin boundaries cannot satisfy the new requirement. They remain unchanged; another local substitute was not built. Current observed c13→held c14→c15→s01 dependency and read-only startup remain intact.

## Decision: option D, with an independently administered deployment host

Recommend retaining PostgreSQL's transactional session ledger, adding a **remote security authority with regional DynamoDB transactional head/event records, HTTPS protocol adapter, protected signing/control keys, and synchronously sealed S3 compliance-retained receipts in a separate audit custody boundary**. Move the production trust boundary to a separately administered Linux host, not merely to another container on Windows. These are proposals requiring approvals A/B; nothing has moved.

Boundaries and ownership:

1. Application account/host: new Linux VM, restricted release agent, API, primary PG16, Redis, Celery and trusted frontend/ingress/media writers. Ordinary app/release identities have no root/Docker socket, arbitrary command or deployment-policy editing capability. No trusted credential is inherited from the existing Windows host.
2. Security account: separate administrator/custodian and secure device/MFA; regional authority service, head/events and nonexportable signing/control keys. Application receives read/limited mutation capabilities only. It cannot release quarantine, choose a restored table, change policy/key identity or authorize image rollback.
3. Audit custody: separately controlled account/bucket/key policy with compliance retention and an independently pinned epoch/authority identity. Application and ordinary authority writers cannot delete versions, shorten retention, hide records with delete markers, change bucket policy or redefine the trusted epoch. Custody must survive application and authority backup restoration. A different volume or account with the same unrestricted administrator is insufficient evidence of separation.

The owner must supply actual accounts, custodians, restrictions and retention approvals before claiming these boundaries exist. A distinct region/provider may improve disaster independence; its latency, residency and price need approval. A regional outage must deny authentication rather than fail over to an asynchronously stale authority. Loss/compromise of every trust root still cannot be detected without another surviving reference.

## Options A–D

The estimates below are engineering planning allowances in USD/month for history only, excluding application compute, tax and labor. They are not vendor quotations; full SGD model and source dates are in PHASE-13-COST-COMPARISON.md.

### A. Independent managed PostgreSQL

Separately administered managed PG with dedicated append/CAS roles offers familiar transactions and low adapter complexity. It survives application DB/Redis rollback only if its control plane, credentials and restores are separate. Append-only roles constrain ordinary writers, not the database administrator. Restoring the authority itself still needs an externally retained current checkpoint; immutable audit export cannot be merely asynchronous after acknowledgement. Missing authority fails closed; recovery must reconcile its protected high-water mark before use. Operational requirements include restricted administration, backup/key custody, TLS, audit access and tested PITR. Estimated history allowance USD 20–70/month, roughly 20–40 engineering hours before independent recovery tests. Residual risks: administrative restore/promotion and mutable audit configuration. A second ordinary PG database alone does not close the blocker.

### B. External append-only audit storage

S3 compliance retention provides retained object versions, but does not itself implement the application's prepare/publish ticket protocol or an online monotonic head. Object Lock protects versions; it still permits newer versions and delete markers. Thus a mutable `latest.json` is not a safe authority. Independent custodians must enforce conditional unique event keys, version-aware verification, retention and restricted readers/writers. Missing/gapped/conflicting records quarantine authentication. Recovery scans/verifies the trusted retained epoch instead of trusting a restored local pointer. Storage allowance USD 2–8/month at the stated small workload; archive-only engineering8–16 hours, **not a complete recovery solution**. Residual risks include forged latest pointers, lifecycle expiry, key loss and reader reliance on current-version listings. [AWS Object Lock semantics](https://docs.aws.amazon.com/AmazonS3/latest/userguide/object-lock.html).

### C. Independent security authority

An HTTPS service backed by DynamoDB can serialize conditional transitions and issue independently verifiable commitments; restrict clients to protocol operations, not raw table writes. Administrative policy and table/epoch replacement are separate trust roots. Use strongly consistent primary-table reads; transactions have additional request-unit cost. Missing authority or mismatched state closes admission. Restore to a new table must not silently change the accepted identity; reconcile against a surviving external checkpoint. Estimated USD 8–25/month at low volume,30–50 engineering hours plus real failure tests. This reduces database operations but introduces custom protocol/IAM/observability ownership. Without immutable independently held evidence, an administrator's authority rollback remains a residual risk. [DynamoDB consistency](https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/HowItWorks.ReadConsistency.html), [transaction behavior](https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/transactions.html), [restore creates a new table](https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/pointintimerecovery_restores.html).

### D. Transactional application state plus protected external commitments — preferred

Combine existing PG session/checkpoint transactions with C and B, using the existing fail-closed prepare/publish contract. The external ledger is authoritative for recovery admission; PG remains authoritative for current session/account state once matched. Remote serial/checkpoint and retained receipt must agree before acknowledging security publication. This is more work than plain audit export but avoids introducing another general-purpose DB and prevents an application backup from resetting trust. Estimated history USD 10–33/month,40–65 engineering hours; deployment-boundary integration adds roughly 10–25 hours. These estimates exclude already completed TV development and are not implementation qualification. Operational requirements are independent custody, single regional writer, explicit reconciliation and outage monitoring. Residual risks: authority/custodian compromise, shared root credentials, retention expiry and untested remote latency. D is the least-cost studied design that covers both online monotonic admission and retained history; no global cheapest-vendor claim is made.

## Required protocol semantics

Bind each event to authority/epoch, sequence, unique operation ID, previous hash, transition type, affected opaque identity/session hashes, checkpoint version/digest, image/policy revision and result. Never store cookies, passwords, reset tokens or signing secrets in history. Security history includes logout, password/reset, disable/delete, generation changes, admin revocation, key-policy rotation and WS invalidation. A state digest detects drift; it cannot reconstruct a lost new password or disabled-account record.

Proposed publication sequence, to implement and qualify externally:

1. Strongly read the independently fixed epoch/head and compare retained integrity reference. CAS READY→PENDING with a unique ticket; durably seal its event. Do not return successful prepare before required commits verify.
2. Existing API executes the authorized PG mutation/checkpoint. Failed/unknown mutations remain PENDING/quarantined; neither a failed response nor a restart grants permission to reverse a revocation.
3. Validate expected serial/ticket/checkpoint. Store publication intent and protected receipt, then commit the matching READY head. Return successful publish only after both current head and required retained receipt verify. DynamoDB and S3 are not one atomic transaction: intermediate or uncertain states stay closed and need idempotent reconciliation.
4. A crash after remote commit but before HTTP response must not undo history. A newer/missing/conflicting receipt, unresolved publication, authority outage or restored PG digest mismatch rejects authentication. Reconciliation belongs to a separate control role, never an application fallback.

Do not use asynchronous export-after-HTTP-ack as zero-loss evidence. Protect receipt version IDs and the monotonic epoch floor independently; a cached or restored head is not proof of freshness. The external verifier must detect extra retained events beyond the restored head, gaps, conflicting content and unexpected table/key/epoch changes. Conditional key writes can help constrain overwrites; they do not replace custody/IAM. [S3 conditional writes](https://docs.aws.amazon.com/AmazonS3/latest/userguide/conditional-writes.html), [strong read/list semantics](https://aws.amazon.com/s3/consistency/).

Retention must span every supported backup/image/session recovery horizon. An artifact older than retained trusted history cannot be released automatically. Key rotation needs a retained signed chain and pinned minimum epoch, not acceptance of whichever key an old backup names. Account closure, key destruction, provider compromise or total trusted-reference loss are outside any demonstrated guarantee; require outage/quarantine and human security reconstruction, not a safe-recovery claim.

## Runtime compatibility and qualification boundary

Current `allowed()` makes two uncached authority head requests and checks database/fence state. It retains0.3s remote request timeout,0.75s outer deadline, four workers/eight admission slots. The authority adapter must preserve `auth-dr-poc/v1`, identity, exact serial increments, modes, tickets and checkpoint responses. The QA-named capability header is not evidence of production IAM; secure provisioning and rotation are prerequisites. No deadline extension, affirmative cache, rate-limit bypass or runtime patch is authorized here. Cold starts, cross-provider RTT and serialized mutations may fail the existing contract: measure in independent QA before choosing capacity/hosting, and request separate exact runtime approval if needed.

No independent target/account evidence was supplied. Existing production recovery-setting presence flags are false. Independent commit/restore/freshness tests are therefore **BLOCKED**, not simulated PASS. Prior148 conditional checks and Phase 12 suites are reused only at their original boundaries. `qualification-scope.json` records VERIFIED/PROTOTYPE ONLY/BLOCKED/NOT TESTED per scenario, retaining both unsafe negative controls. No new authentication tests, no local replacement prototype and no production backup access occurred.
