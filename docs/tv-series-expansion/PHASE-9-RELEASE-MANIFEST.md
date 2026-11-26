# Phase 9 — held review release manifest

24 October 2026, Asia/Singapore. **Production NO-GO. Read-only production inspection and isolated QA only; no production execution authorization. All existing holds preserved.**

Evidence directory: `ops/tv-series-phase9-20261024/`. PASS is scoped evidence, not permission. BLOCKED requires a missing dependency/approval; NOT TESTED is not a pass.

## Identities

Git HEAD `aa13a7c57ac6a12cb4c4b8bb0d9ea2c782cbc6c1` plus a large dirty working tree; HEAD alone is not this candidate. New Phase 9 application changes: **none**. `baseline.json`, status-before.txt, scope-check.json and artifact inventory bind exact scope. Existing Phase 8/8.5 artifacts are retained, not overwritten.

Local immutable image IDs:

- Backend review: **`sha256:572c373366abe954ba1f4b69a6ac6e09f1639714ac7f52561c7d5f5138ca85de`**, based on pinned gated QA runtime `sha256:ceec04ba01c29e6d851e9460f0be8c049aba878a90159eff10fd988d2abc0222`.
- Frontend OFF review: **`sha256:eb1b870b69be1a27ba4e343a09c72deaf0c8ce37210728ba83e3e9bf81a6aa41`**, based on the observed production frontend image `sha256:78b0b27e04e9da08c36f5cc3654a7f95e240d2ddaf9e744a42974c50372031f0`.

`image-build-manifest.json` records unique review tags, Docker-reported local RepoDigests, sizes and source hashes. No registry push/availability/signature attestation is claimed. **These are held full-integration QA artifacts, not independently approved production images or security-fixed rollback guarantees.** Their creation does not lift any hold.

## Scope, dependencies and configuration

Frozen image-context contains explicit app Python/public-page JSON, Alembic source/config, requirements reference and the TV-OFF static build. No .env, backup, media, production credential or whole dirty-repo COPY. Unrelated manual_discovery_pilot service/worker modules are excluded. Other local authentication code is included unchanged and prominently held; do not mistake this integration snapshot for a clean TV-only delta. Production source comparison records 10 differing existing Python files and 23 local additions; these include held auth/WS changes and unrelated manual-pilot modules which were not included in the image context.

No new dependency installed or remote pull: dependencies inherited from verified local pinned base; Docker build uses network none/pull false and scoped unique tags. Legacy-builder deprecation warning retained. Actual ASGI import/startup/shutdown, health, OFF gates and missing-authority denial pass in a read-only network-isolated auto-removed test container. Runtime startup is not full contract/load qualification inside the OCI image; the 78-test suite ran in host Python against disposable PostgreSQL.

Backend review CMD runs Uvicorn without automatic migrations. It does not change production's root Dockerfile/Compose, whose automatic upgrade-head startup remains unsafe for an unapproved chain. Public/private/ingestion/schedule/availability flags all default false. Rights refs default empty. Static frontend TV/account switches require literal true; the OFF image has TV OFF, account OFF, analytics IDs blank and advertising OFF. **QA analytics configuration is not the production consent/GA4 configuration.** ON static output is separately retained for isolated review, not activated.

Current frontend Dockerfile/Compose do not wire VITE_ENABLE_TV/account build args for public activation. A future separately qualified static/image packaging step must handle intended flags; runtime environment changes cannot retroactively enable a Vite build. No production Compose/env change was made to solve this blocked activation stage.

## Production comparison and restrictions

Observed production API `sha256:168e63d6de2c9a927c5ce66610ed2202acc9f5e64fa64bf58c9615588d534562`, frontend `sha256:78b0b27e04e9da08c36f5cc3654a7f95e240d2ddaf9e744a42974c50372031f0`, revision c13a2026dream. Existing Nginx hash matches source; Cloudflare/volumes and seven container identities are bound in read-only receipts. This is baseline evidence, not an approval to roll back to those images after security changes. The API is older/ungated and is not a safe post-cutover auth rollback target.

Source restrictions: held auth prerequisites, no independently licensed public series data, noindex/crawler/sitemap limitations, manual accessibility and backup/security continuity unresolved. Target navigation remains TV Series → Discover / Calendar / All Series. Existing Games/Chess/site paths are fixture-regression tested and unchanged, not a new live multiplayer/Chess-recovery certification.

The immutable review ZIP/entry inventory is identified by `ops/tv-series-phase9-20261024/archive-manifest.json` and review-candidate.sha256. It includes frozen review source/builds/reports/evidence, not deployable production configuration. Full-data backup is not included. Docker images are retained locally by the IDs above; no disposable QA container/volume remains. Exact source fingerprints and configuration hashes are in the accompanying manifests.

## Forward/rollback release readiness

**BLOCKED.** An independently reconciled production API/worker/frontend scope, actual production-configured frontend, trusted security-fixed rollback pair, backup/security evidence, registry retention, asset-serving qualification and maintenance authorization must be supplied before promotion. Do not run Compose up/build from this dirty workspace. The rollback report contains guarded planning stages, no runnable production migration or cutover authorization.

## Final local frontend image check

PASS_LOCAL_IMAGE: the held Nginx image started in a disposable read-only/network-isolated container, retained all **60 production-baseline hashed assets**, verified all **62 current build assets**, and served one old and one current asset with matching bytes. No equal-name/different-byte conflict. See frontend-image-results.json. This is local asset-serving evidence, not Cloudflare cache, old live-tab, API-proxy or public-edge acceptance. The QA container was removed.
