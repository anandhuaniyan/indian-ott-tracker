# Phase16 — focused end-to-end QA

**61/61 tests PASS**,0failure/error,59.48seconds console. Retained JUnit: ops/tv-series-phase16/evidence/qa-tests.xml. No earlier148auth/Phase14/Phase15suites unnecessarily repeated. The new suite imports their frozen protocol/core/signing code but writes only Phase16 artifacts/fixtures.

Composition:11admission network cases,11credential-delivery cases,33HTTP/TLS/Lambda/history cases,3offline bundle/template/disabled-startup cases and3approval/concurrent-publication cases. Reproduce run_tests.py with loopback TCP permission. All data/certs/secrets are synthetic. No cloud, Docker executor, production backup or paid resource used.

Actual local network path: representative API HTTP client -> HTTPS bridge -> Phase15 SigV4 adapter -> HTTPS IAM gateway emulator -> new Lambda-compatible Service -> Phase14 DynamoStore low-level interface -> emulated conditional store -> RSA-signed S3-version/retention/KMS-verifier interfaces. TLS/HMAC/RSA, subprocess Node policy signatures, SQLite grant persistence and file-credential replacement are real local operations. AWS IAM/Dynamo/S3/KMS semantics, external custodians and physical independence are emulated.

PASS within that scope: normal prepare/publish; rejected/duplicate/conflicting transitions; missing/corrupt/expired/deleted receipts; KMS/store/receipt outages; network loss/timeout; lost committed response with no false success; credential expiry/rotation/revocation; strict route/context/body controls; certificate rotation; audit failure after commit; one acknowledged concurrent prepare; changed digest/signature/rollback/policy denial and consumed grant after replacement.

Explicit limitations, not external PASS:

- API replacement replaces the adapter/HTTP boundary and reopens persisted local high-water; no OTTTracker API image/container was launched.
- Redis outage and PostgreSQL interruption are synthetic API precondition flags; no real Redis/PG failure was run in this new integration. Redis is not used as authority; PostgreSQL unavailable flag blocks the synthetic API. Existing real-service evidence stays at its old boundary, not promoted.
- Database-only rollback rejects against surviving receipts; store+receipt rollback rejects when local observed high-water survives. A deliberate negative control rolls every remote fixture back and uses a fresh local high-water: old genesis is accepted. The test confirms the known undetectability limitation, NOT successful zero-loss recovery. Independent protected history is still mandatory and BLOCKED.
- Windows package import is not Python3.12Linux Lambda execution or Ubuntu/systemd permission qualification.
- No actual Docker-root bypass, external policy executor, protected recovery, real two-API login/logout/WS reconnect, Chess runtime/capacity or cloud availability qualification is claimed. Existing app/frontend hashes are unchanged, but no new live compatibility pass inferred.

Measured call fanout at3events:1GetItem+1Query+1ListObjectVersions+3GetObjectRetention+3GetObject+3Verify =12SDK-shaped calls/head. The remote factory adds1STS assume-role call/invocation. Existing runtime can request two heads per authentication check. Full-history scan increases cost/latency with chain length; no caching, skipped verification or longer deadline introduced to hide it. evidence/sdk-fanout.json is call-shape evidence, not an AWS bill or production performance result.

QA TLS temporary directories/keys/listeners/threads removed by fixture teardown. Local admission DB/ephemeral signing keys live only in owned test directory and are removed. Deterministic public-code bundle and non-secret reports remain for review. Independent cloud resources:0. Production changes:0.

Final retention regression adds one case to the earlier60-case result. Final consolidated61/61PASS in59.48seconds, including the new signed-minimum-retention read check. Earlier pre-final receipt retained separately.3package checks after immutable-version binding passed before final consolidation; final suite retested that binding with the new bundle.
