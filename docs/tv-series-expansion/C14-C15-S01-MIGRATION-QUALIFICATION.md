# c14 → c15 → s01 migration qualification

24 October 2026, Asia/Singapore. **Automatic default API migration removed locally; migration coupling remains BLOCKED.** All49 historical revision identifiers, parents and source hashes are unchanged, including approved e95 conditional archive drop.

## Exact chain

Observed production revision c13a2026dream,88tables,PG16.14. One local base18ee4436bfb5 and head s01a2026series. Full49-revision matrix is retained in `ops/auth-security-remediation-20261024/migration-matrix.json` and prior dependency evidence. Pending chain is reachable only through held security revisions; do not skip, stamp or reparent.

**c14a2026auth** — parent c13a2026dream. Creates auth_sessions with hashed session PK, required kind/generation/identity/issued/expiry fields, nullable revoked_at and expiry index. No FK deletes security evidence when an account disappears. No existing user/movie/TV row update or Redis import. Adds durable-primary session infrastructure; does not make existing cookies trusted. Downgrade explicitly raises RuntimeError to retain revocation ledger. Hold remains.

**c15a2026auth** — parent c14a2026auth. Creates auth_recovery_checkpoint, singleton id1, version>=1, nonce length>=16 and lowercase64hex digest constraints. No trusted baseline is seeded. Depends on the protected external recovery protocol and security state fingerprint. No existing row update. Downgrade explicitly refuses destructive checkpoint removal. Hold remains.

**s01a2026series** — parent c15a2026auth. Adds25normalized series tables; reuses existing TV/catalogue/users relationships. Private state references users.id, not an intrinsic auth-session FK, but declared ordering and runtime user dependencies remain. No unrelated existing table/data alteration. Downgrade is empty-series-only; after use retain schema on image rollback. Public/account/ingestion/schedule/availability flags remain independently OFF. Hold remains until security, recovery and release gates clear.

## Controlled launch change

Previously root CMD executed upgrade-head and server as one shell chain. It is unsafe for normal restarts with held prerequisites and multiple instances. New default CMD invokes scripts/backend_entrypoint.py: read-only current-primary schema check against the image's exact single head, exit78 on mismatch/unavailability, then exec existing Uvicorn. There is no `AUTO_MIGRATE`/skip flag or fallback that grants admission. Errors reveal safe codes, not SQL URLs or credentials.

This separates migration intent from normal API startup. It does not itself implement an approved production migration runner, distributed deployment lock or complete schema integrity verifier. Workers and explicit command overrides remain release-control dependencies. Schema may change after preflight; operator-enforced migration quiescence and a separate migration role are required, not inferred from one successful query.

Future workflow, **not authorized/executed in production**:

1. Obtain security prerequisite clearance, protected full-backup/no-loss history, exact admitted image/graph/configuration, operator/window and exclusive migration ownership.
2. On the approved isolated restored database, run a separate one-shot migration job from that admitted artifact with explicit Alembic target s01a2026series; verify c13→c14→c15→s01, compare source manifests and all records/constraints. Never run from the dirty host workspace.
3. Preserve nonzero/unknown outcomes and compare installed revision/catalog before retry. Do not start new application instances until the job and schema receipts pass. c14/c15 downgrades are prohibited.
4. Start admitted API images through read-only preflight, retain authentication quarantine until independently verified reconciliation, and verify all existing services. Keep TV flags OFF unless separately cleared.

Exact reproducible **local-only** test command is `.venv/Scripts/python.exe ops/auth-security-remediation-20261024/run_isolated.py`; it creates owned disposable PostgreSQL and app containers, not production Compose. `run_services.py` exercises owned PG/Redis/two-API lifecycle separately. No production migration command is released for execution while prerequisites fail.

## Evidence and outcomes

11/11 real-PG scenario records PASS. Fresh migration replay to c13 with synthetic movie/TV/provider/user; explicit c14 and c15 upgrades retain closed startup; interrupted transactional DDL rolls back and remains closed; s01 adds27tables total while preserving every existing fixture row. Both destructive security downgrades refuse. Candidate default-CMD startup/restart, previous-gated replacement and eight concurrent preflights leave schema/records unchanged.

4/4 real-service records PASS, including new startup exit78 during PG outage and closed recovery after unpause. No migration is attempted on ordinary restart. Incomplete-schema acceptance is tested at revision mismatch, not an assertion that a manually stamped schema is trustworthy.

Historical e95/f1 are already ancestors of c13, not pending changes. Their prior five PASS plus one synthetic backup recovery result remain retained; no historical source or recovery command was changed or rerun here. Actual production full-data backup/restoration, auth integrity through disaster recovery and production-size lock/time/capacity remain BLOCKED.

**Decision:** launch safety improved locally; held c14/c15/security dependencies and protected full-data qualification still prevent either code-only deployment or public TV activation.
