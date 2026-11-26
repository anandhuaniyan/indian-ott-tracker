# Phase 14 — isolated validation

25 October 2026, Asia/Singapore. **Local validation PASS at stated scopes. Independent qualification BLOCKED.** No existing148-check suite was repeated.

## New results

- **49 pytest cases PASS:**27 authority core/SDK-contract cases,7 HTTP handler restriction/failure cases and 15 host/IAM/retention/Compose/static-render cases. Receipt/Dynamo clients are explicit in-memory/fake clients; these cases do not execute AWS. JUnit evidence: `ops/tv-series-phase14/evidence/contracts.xml`.
- **20 Node admission checks PASS:** actual Ed25519 cryptography with injected policy/nonce/executor adapters. Evidence `admission-results.json`. Restart/replay scope is retained provider state, not independent crash recovery.
- **11 real PG16/Redis checks PASS:** exact unchanged c14/c15 migration operations create only synthetic security tables; new NOLOGINrole grants applied there. Separate reader/writer clients agree before/after committed revocation; writer DELETE/TRUNCATE/DROP/ALTER denied; restricted owner and fsync/synchronous_commit verified; Redis pause leaves PG record unchanged; PG container restart/reconnect and a fresh connection preserve revocation. Evidence `postgres-results.json`. This is two SQL clients, **not two serving FastAPI instances or proof of cookie behavior**.

Do not sum these into a new independent authentication qualification. The local all-reference rollback negative control is unsafe/undetectable as expected. It is not a passed recovery guarantee.

## First fixture failure and cleanup

First service attempt stopped before assertions with IndexError because Docker Desktop supplied no host port on the internal test network. It retained `postgres-first-run.json`; cleanup completed. The test was corrected to use a dedicated task-owned local bridge with PG bound only to127.0.0.1. It made no external requests and did not join a production network. This fixture difference does not qualify the target host's private firewall.

Corrected real-service run:11/11, cleanup=true. It restarted/paused only random `ott-phase14-*` resources and verified owner labels before removing its PG/Redis containers, data volume and network. No production volume/media/DB was mounted or copied. The restart test replaces the PostgreSQL process in the same container, not the production container or a new API image. Synthetic passwords were generated transiently and not emitted/stored in evidence.

## Required scenario classification

Security-history sequencing/publication/duplicate/missing/conflicting/local rollback/external-mismatch/interruption: **LOCAL CONTRACT PASS; simulated external storage**. S3version hiding/retention request handling is SDK-contract/static only. Independent commitments, IAM/retention enforcement, authority table restore, custody, loss/rollback and actual remote reconciliation: **BLOCKED/NOT TESTED**.

Approved/rejected digest, downgrade, signatures, explicit rollback, policy outage and replay/controller-state persistence: **LOCAL CONTRACT PASS**. Actual external nonce durability, real deployment-controller restart/executor/ingress denial and privileged-host exclusion: **BLOCKED/NOT TESTED**. Existing privileged-bypass negative evidence remains unsafe.

PG persistence and Redis-outage effect on PG state: **REAL LOCAL PASS**. API replacement, two-FastAPI consistency, HTTP/WSrevocation/expiry and conditional rollback/forward: **RETAINED prior148-check evidence only**, unchanged runtime/images; not new validation under Phase 14cloud/IAM/PG role templates. The prepared roles deliberately do not grant all account/application DML and were not assigned to a real FastAPI instance. New authority HTTP unavailability is not an HTTP service test; core failure handling is local, and real external outage remains unqualified.

Cloud-init boot, SSH/firewall/LUKS/TLS/log forwarding/alert delivery, Compose TLS certificate ownership and image boot, provider CloudFormation/IAM validation, AWS SDK/network and real signatures/receipt KMS: **NOT TESTED**. JSON/YAML/static checks do not certify them. No cfn-lint/SDK/CloudFormation validation or cloud credential access occurred. Shell files are prepared commands, not executed against disks or backups.

Production-source reconciliation verifies739 identities; closing metadata compares the same seven container identities/mounts/start times/restarts and schema to retained/current read-only observations. No protected archive content was accessed. Exact final verification and artifact manifest accompany the completion report. No capacity256/64, frontend rebuild, public TV, ingestion, Journey, Chess recovery or unrelated regression work occurred.
