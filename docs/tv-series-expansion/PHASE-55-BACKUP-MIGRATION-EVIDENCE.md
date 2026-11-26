# Phase 55 — Authoritative backup and migration evidence collection

29 October 2026, Asia/Singapore. **PARTIAL:** authoritative historical receipts FOUND; newer full production backup identified within inspected local scope; current production Alembic/schema state remains UNKNOWN. Backup provenance PARTIAL overall, with fresh byte/receipt integrity checks passed. No database connection, SQL, restore, role/grant operation, Docker command or production write occurred. Production UNCHANGED; deployment NO-GO.

## Scope and collection method

Reviewed Phase 53's sanitized failed-privilege assessment, the inspection/role plans and Phase 54. Reused their limitations: the one historical Phase 53 connection stopped before version/schema collection; Phase 54 created no role. This phase neither reopens that connection nor reuses its approval/reservation.

Enumerated existing local backups/ and ops/ filesystem metadata, with dependency/cache/build/temp exclusions; reviewed selected docs and migration/restore/release JSON records; searched output/ for backup-shaped evidence paths; inspected current TV migration source and available local Git history. No remote Git fetch or external/production service access. Archive bytes were streamed only for SHA-256, not decoded into production application rows. Only the known production schema-only/version-only exports were read as SQL **text**, and only version identifiers plus whitelisted schema metadata were extracted. No SQL or backup tool was executed.

Initial suffix inventory included dependency .json.gz files; 938 dependency assets were excluded from backup classification. Refined inventory has 82 candidates: 74 readable archive/schema/version fingerprints, eight image-tar candidates excluded as non-database backups. Two older output/readers-corner archive candidates were additionally fingerprinted but remain unqualified for production authority. No read errors or size/mtime changes occurred during the 74-file pass. These are bounded local inventories, not an offsite/cloud/other-host census; unrelated artifacts are not trusted just because they have .dump names. Full details: backup-inventory.json, backup-candidates.json, artifact-fingerprints.json, supplemental-output-archives.json. No backup was modified, deleted, copied or restored.

## Newest receipt-backed full production backup found

**Source:** `C:/Users/anadh/Development/indian-ott-tracker/backups/auth-post-chess-qualification-20261022/ott-tracker-20261022T065720Z.dump`.

- Authoritative recorded source snapshot: **22 October 2026, 14:57:20.998868 SGT** (`2026-10-22T06:57:20.998868+00:00`).
- Size: **162,095,174 bytes**.
- Fresh SHA-256: **`7e19795147b6d026ad26ab9892a804e165fbfe90c34b0ec3f24f6a861dc653f1`**, exactly matching the original archive receipt.
- Current Windows filesystem creation UTC: 2026-10-22T06:57:20.999890+00:00; last-write UTC: 2026-10-22T06:57:30.295392+00:00. These are not substituted for the snapshot timestamp.
- Producer/source evidence: static source `ops/auth-post-chess-qualification-20261022/backup-migration.py` names indian_ott_postgres, database ott_tracker, role ott_user and a custom-format pg_dump using the coordinated exported snapshot. The code was read, not executed; no configured credentials were inspected.
- Matching restore receipt: `ops/auth-post-chess-qualification-20261022/backup-migration-results.json`, current SHA-256 **`c1173420f17e3a46b4b9d0f042a4ba29080df4f982d07c33f55affe284a35e31`**, also matches that phase's retained manifest entry.

The 22 October report/receipt records a complete isolated restore taking **70.98 seconds**, all **88** source public tables matching the exported snapshot, then an isolated **c14** authentication qualification changing only version/new-table state while retaining existing business-table hashes. This is historical recorded validation, not a fresh restore or an authority to execute authentication work. Its NO_GO release seal explicitly records no production migration/deployment. Original successful/failed intermediate receipts remain preserved.

This is newer than the previously emphasized 11 October f1a4c8d20501 archive. It is the newest **full production archive with a matched original receipt** found in the inspected paths; it is not claimed to be globally newest or current. Backup/source custody and independently authenticated completeness remain PARTIAL: these local files/seals are not digital signatures or a complete deployment journal. Its old 15-minute age check was valid only at the 22 October sealing, not now. No backup freshness, offsite durability, full current recovery or zero-loss security acceptance is cleared.

The newer 24 October production exports are **schema/version-only**, not a full data backup. Newer 24 October synthetic recovery/compatibility dumps are explicitly QA, not later production snapshots. Filesystem order, same archive size, a local tag or a synthetic head cannot establish a later production backup. No locally matched post-27-October backup was found; unavailable off-host records remain an open question.

Evidence: latest-full-backup-review.json and evidence-register.json. The latter records path, hash, filesystem creation/write dates, declared capture times where present and interpretation for thirteen principal source/receipt/report artifacts. Unqualified archive candidates retain UNKNOWN source authority rather than invented production provenance.

## Revision and schema facts supported by existing records

### Historical production

The 22 October production closing reconciliation at 07:02:40.099 UTC records **c13a2026dream** and productionMigration=false. The dump's source table inventory contains no normalized series_* tables. The later Phase 9 production observations and the actual retained 24 October version-only export also record **c13a2026dream**.

Fresh hashes of 24 October exports match the retained restore receipt:

- production-schema-only.sql: `f0d8e5f60fae3561a811d91e45ff9e90cf413755c723eb11e5cd5e6a689811a1`.
- production-version-only.sql: `58b6c44a126e2fb4826ed95ee69947077f29277e305d13da80910116683b4854`.

Static export inspection finds **88 public tables**, **zero normalized series_* tables** and absence of all **25** names declared by the local TV migration. Therefore that historical snapshot has no normalized TV columns/indexes/constraints to inspect. It does retain legacy tv_shows, tv_show_genres, tv_show_languages and tv_show_ott_availability. Their exact captured CREATE TABLE/index/constraint statements are preserved as metadata in historical-schema-review.json. **Legacy TV tables do not establish deployment of the normalized TV-series expansion.**

The earlier Pinterest schema effects and api_environment/source-parity limitation are not resolved by this older snapshot. No exact affected-draft execution receipt was found. Its first retained local appearance is 27 October, later than both snapshot dates; filename/header/filesystem times do not prove its first possible execution elsewhere.

### Isolated QA and expected source, not production

Phase 9's `production-schema-qa-migration.log` records c13 → c14 → c15 → s01 against its disposable **schema-only QA restore**. schema-restore-results.json reports PASS_SCHEMA_ONLY, source c13, installed QA s01, 27 new relations (two auth plus 25 TV), no production mutations and full production backup restore NOT TESTED. This is positive historical QA migration evidence, not production execution or full-data preservation qualification.

Current local `alembic/versions/s01a2026series_add_series_domain.py` declares parent c15a2026auth and, by non-importing AST inspection, **25 tables and 49 explicit index statements**, with column/constraint definitions. `tv-migration-source.json` records its fingerprint, expected table columns/constraints, index statements and Git results. Both s01 and the invalid Pinterest draft remain untracked. The available path history for s01 has no commits; HEAD is aa13a7c57ac6a12cb4c4b8bb0d9ea2c782cbc6c1, which is a local source anchor, not proof of the deployed TV source. No migration file was imported, repaired or run.

The held release-manifest describes candidate head s01 while separately recording actual historical production c13 and pending c14/c15/s01. Do not promote candidate images/manifests or the QA upgrade log to a production receipt. Nine P1 release blockers remain.

### What remains unknown

Current production head, current normalized TV schema, any later manual/stamped/downgraded operations, the draft's exact executed bytes and authoritative parent remain UNKNOWN/UNRESOLVED. A version table records heads, not all historical applications. Source/snapshot/upgrade evidence must be tied to the exact deployment/environment; later changes are not excluded by an old backup. No current or global non-application conclusion follows from absence in these historical records.

## Is an isolated restore necessary?

**UNDETERMINED for the unresolved current-state objective; not necessary to repeat already-established historical facts.** Existing receipts and the schema-only export already establish historical c13/no-normalized-series state. Restoring the 22 October archive would independently check its old contents but cannot answer post-27-October/current production state. A newer authoritative snapshot or sufficient later source/execution receipts must first be supplied to justify the added private-data handling and infrastructure work.

Recommend owner-provided existing later version/schema/deployment receipts first. No production reader role is provisioned. No new backup acquisition, qualified second-PC setup or protected recovery operation is authorized by Phase 55.

## Conditional separate restore proposal — NOT AUTHORIZED

Machine-readable exact proposal: isolated-restore-proposal.json. The exact eligible historical full source is the 22 October archive/path/size/hash above. Prefer the already-retained 24 October schema/version-only artifacts for a metadata-only verification if the owner specifically needs an independent historical check; do not restore private application/security rows unnecessarily.

- **Destination:** separately controlled qualified QA host/daemon, not this production-hosting Docker daemon. No such target is currently established. Proposed only: container otttracker-p55-evidence-pg, volume otttracker-p55-evidence-data, database otttracker_phase55_evidence. Names are not reserved/created. Check exact collisions and exclusive lifecycle authority before any later resource approval; never recreate existing resources.
- **Image:** PostgreSQL 16 candidate digest sha256:33f923b05f64ca54ac4401c01126a6b92afe839a0aa0a52bc5aeb5cc958e5f20, subject to separate local-image availability/security approval. No pull/build/install or image/runtime operation here.
- **Isolation:** no network/published ports/DNS/external services; no production credentials, roles, DB volumes, media or broad host mounts. Only the approved exact archive/source files mounted read-only; separately controlled target-local identity. No app/worker/source jobs or external integrations. Custodian must approve private backup handling and enforce host boundaries, not infer isolation from a container name.
- **Initial scope:** reviewed schema-only restore plus only alembic_version data, no application rows, no migration/stamp/upgrade. Proposed 1 CPU, 1 GiB RAM, 2 GiB hard disk quota, one restore job and 5-minute overall limit. Named volumes alone do not enforce a storage cap; qualify quota/capacity before approval.
- **Optional full restore:** only with additional protected-data purpose/approval; proposed 1 CPU, 2 GiB RAM, 8 GiB hard storage quota and 15-minute limit. A previous 2 GiB tmpfs attempt failed during index creation; do not repeat an insufficient RAM-backed assumption. These are proposed ceilings, not fresh capacity/peak measurements.
- **Verification:** hash original and approved mounted copy; preserve native listing/restore stdout/stderr/exit separately without executing anything against production; inspect the as-restored version/table/column/index/constraint state **before** any migration. Compare the known historical source baseline, validate original source ownership/ACL handling in isolated scope and preserve all failures. Restore with reviewed no-owner/no-acl semantics so production owners/logins are not recreated implicitly. Dumps can contain executable DDL/functions; review/contain them as untrusted input. No bare restore to an application host.
- **Evidence:** proposed ops/tv-series-phase55/restore-qualification-001/ (not created), with approval/source/target identities, resource/image fingerprints, tool/native exits, sanitized metadata and source-cutoff limitations. Do not print user/auth data, tokens, passwords or connection secrets.
- **Cleanup:** after clients close, verify exact labels/IDs/daemon again, then remove only separately approved owned ephemeral target/storage. Never delete/modify the original backup, existing/production volumes or unrelated resources. Unknown ownership/outcome stops cleanup. Preserve sanitized logs/hashes; private restored-data disposal requires approved custody/cleanup. No broad prune command or automatic resource replacement.

Separate approval must bind the exact source, scope (metadata-only vs full), independent target/capacity/network/quota proof, image identity, transfer/custody, resource creation, restore/verification queries and cleanup. No restore command is released for execution in this phase. An old-source restore must never be labeled current production evidence.

## Integrity and deliverables

All new findings live in ops/tv-series-phase55/ and this report. Archive fingerprints were collected read-only; no contents were restored or rows decoded. Existing backup/receipt files were preserved; protected migration remains SHA-256 4076ad4b2a873ee32e55b42115da7bb6ba770886ce94fcf8b3095d21bee14079. Phase 53 SQL/runner and Phase 54 planning artifacts remain unchanged. No application/backend/frontend/browser regression suite was rerun for evidence-only analysis. AST/text/hash checks are not SQL/runtime tests.

Final status: AUTHORITATIVE RECEIPTS FOUND (historical); LATEST TRUSTWORTHY FULL BACKUP Identified within inspected scope; BACKUP PROVENANCE PARTIAL; ALEMBIC REVISION HISTORICAL ONLY; TV-SERIES SCHEMA HISTORICAL ONLY; ISOLATED RESTORE REQUIRED UNDETERMINED. Current applied/parent questions remain unresolved. Database connections 0; SQL executed 0; production UNCHANGED; deployment NO-GO. Stop pending separately approved evidence/restore scope; no role provisioning or production change authorized.
