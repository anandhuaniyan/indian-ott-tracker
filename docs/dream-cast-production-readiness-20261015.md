# Dream Cast production-readiness audit — NO-GO

**Superseded by the completed blocker-resolution validation:** see `docs/dream-cast-blockers-resolved-20261015.md`. All four technical blockers passed; readiness is now GO for explicit user approval, with no production deployment authorized or performed. This original audit and its failure evidence are retained.

Completed 15 October 2026, Asia/Singapore. **Do not deploy.** The audit prepared commands, backed up production and verified isolated restores/migrations. It did not modify production application code, schema, accounts, container identities, image references, configurations, networks or volumes. All disposable restore/concurrency containers were removed. Feature code was reviewed, not patched; a new failing readiness test records a real defect.

## Release blockers

1. **Hidden-movie protection is incomplete.** `locked()` checks suggestion visibility and ownership but not the movie's current safety visibility. After a public movie becomes hidden, listing correctly returns 404, but an authenticated reaction request to a known suggestion ID returns 200, creates a reaction and serializes the casting proposal. Other suggestion mutation routes reuse this helper. Reproduced by `tests/test_dream_cast_readiness_audit.py` (one failing security expectation, one passing identity-validation expectation). Apply movie visibility authorization to suggestion operations, define author deletion behavior explicitly, and add edit/report/vote regression cases before release.
2. **No approved, production-reconciled candidate exists.** `otttracker-dream-cast-local:20261014` includes the whole dirty working tree and is build evidence only. Production frontend has since received Sequence Finder, games-control and reconciled-chess asset changes. The latest live frontend preserves a deliberately reconciled bundle graph; a fresh build from local sources does not prove those runtime changes are retained. Candidate API must derive from the current live API and carry only approved Dream Cast files/integration edits. Candidate frontend must reconcile against the current live asset graph, including search/games/chess/admin/SEO, and prove all unrelated behavior remains intact. Scope-bound image manifests and immutable candidate digests are absent.
3. **Default startup and naive rollback are unsafe.** The live API runs `python release_start.py`, which accepts only `c12a2026merge`. After c13 migration, restarting that old image with its original command would fail. The original Dockerfile instead runs an unchecked `alembic upgrade head`, which is also unacceptable. Prepared overrides use an explicit read-only c13 check for deployment and a c12/c13 check for application rollback. These inline launchers need testing inside the exact candidate and rollback images before approval.
4. **API environment equivalence is not certified.** Conservative in-memory comparison found one difference: `ADMIN_PASSWORD_HASH`. Frontend environment comparison passed. Compose serialization/interpolation may explain the API difference, but this audit has not proved that an actual isolated candidate receives the exact current value. No whitespace/dollar normalization was used to force a pass. Existing source files remain unchanged. Release must bind exact key sets and per-value hashes, secret-key/session continuity, host configuration, mounts, ports and networks to the actual isolated candidate. The prepared command plan remains blocked until these gates pass.

Approval alone cannot turn these findings into GO. Resolve them, produce immutable scoped images, test their startup/application rollback, and rerun the release gate.

## Production identity confirmed

Compose project: **`indian-ott-tracker`**. Explicit project directory: `C:\Users\anadh\Development\indian-ott-tracker`; legacy provenance paths resolve through the same directory junction. Seven production services were identified by Compose labels, not names alone:

- API: `indian_ott_api`, container `55197c9fd96995f04ca2c41a90b1ef2158f5929d66533f0c217d6362cb15c2c4`, image `sha256:b2a901562ab066f36c5d069659132fcd568c557a830fbcdfebcedc451edc4189`.
- Frontend: `indian-ott-tracker-frontend-1`, container `ccc936c30e66f6bb75061cc166b18fef349559f73cd34e45db73331b234506fa`, image `sha256:8f3980e0102b69e2670fc18aea0231f94d33013ff93e8af53d5b8d1dd0c338ae`.
- PostgreSQL: `indian_ott_postgres`, container `7b21397a9f6ac6de3e29c497d9c90c87c9baabe76de1700d1d5611574b2d97de`, PostgreSQL 16 image `sha256:33f923b05f64ca54ac4401c01126a6b92afe839a0aa0a52bc5aeb5cc958e5f20`.
- Redis: `indian_ott_redis`.
- Worker: `indian-ott-tracker-worker-1`.
- Beat: `indian-ott-tracker-beat-1`.
- Tunnel: `indian_ott_cloudflared`.

All health-checked services were healthy; the tunnel has no Docker health check. Each expected service alias had exactly one holder on `indian_ott_network`. PostgreSQL uses `indian-ott-tracker_ott_postgres_data`. Current database revision is **c12a2026merge**, with **48,008 movies, 10 users, one community rating, and no Dream Cast tables**. No historical image/identity assumptions were reused as current facts. Full secret-free identity/configuration evidence is `ops/dream-cast-readiness-20261014/production-baseline.json`.

## Backup — VERIFIED

Archive: `C:\Users\anadh\Development\indian-ott-tracker\backups\dream-cast-20261014T155416791Z\production.dump`.

- Size: **154,499,492 bytes**.
- SHA-256: **`5da781dbf62002972f408c03438bb7a9744bec1e8a27b6d2bfa8a693f804b3de`**.
- Full custom-format database dump, including source ownership/ACL information. Counts and table-content MD5 fingerprints came from the exact read-only exported snapshot supplied to pg_dump.
- Full restore using the exact production PostgreSQL image, `pg_restore --exit-on-error --no-owner --no-acl`, in a new offline, read-only-root container with bounded tmpfs, zero published ports, no persistent volumes and only the archive mounted read-only.
- **All 83 public tables matched source-snapshot counts and content fingerprints**, including movie/user credentials, games, ratings, cast/crew and administration data. There are no non-public application tables or large objects in this database.
- Semantic schema comparison passed after an exact, reviewed transformation of five varchar-array-to-text-array expression renderings. The transformation preserves literal values, types and order; no constraints or indexes were dropped/ignored. All other object definitions remained exact. The raw mismatch and every failed attempt remain preserved.
- Archive checksum unchanged before/after validation. User/SYSTEM-only Windows ACLs verified; archive is excluded from Git, Docker contexts and production web mounts. No external transfer or credential export was performed.
- The first schema-text comparison stopped; a later clone run hit its tmpfs limit and another exposed an overly broad verifier comparison including new feature indexes. WAL/scratch handling and source-object identity comparison were corrected, with immutable attempt evidence retained. The final backup and migration verification passed; earlier failures are not rewritten as successes.

Final certification: `backups/dream-cast-20261014T155416791Z/20261014T160408899Z-verified-backup-retry.json`. Final preservation/cleanup: `20261014T160408899Z-completion-retry.json` (pass true). Keep the verified archive and its evidence until a separately approved retention/deletion decision. This database backup is not a cluster-global roles/configuration backup or a media-volume backup. Production recovery still depends on preserving the existing PostgreSQL role/configuration and media volumes.

The snapshot was taken on 14 October around 23:54 Singapore time. Recheck freshness and take a new verified backup immediately before any later approved rollout if production has advanced. PostgreSQL documents consistent concurrent backups and exported snapshots in [pg_dump](https://www.postgresql.org/docs/16/app-pgdump.html); restore ownership remapping and error-stop behavior are described in [pg_restore](https://www.postgresql.org/docs/16/app-pgrestore.html).

## Migration and data preservation — PASS on the production-data clone

The approved migration path would be **c12a2026merge → c13a2026dream**, creating only five feature tables and their indexes/constraints. The same exact generated SQL was applied to the isolated restored production database, then downgraded there.

- **All 82 existing data tables preserved their counts and content fingerprints** on upgrade; only Alembic revision metadata changed.
- **All 1,808 existing schema objects preserved their definitions**; new schema objects belonged only to Dream Cast.
- Clone downgrade returned every original table fingerprint and semantic schema object to the backup state.
- No production migration/downgrade/restore was executed. Generated upgrade and downgrade SQL are in `ops/dream-cast-readiness-20261014/` for review.
- The proposed production migration uses transaction boundaries, a locked revision check, **3-second lock timeout and 60-second statement timeout**. New foreign keys can briefly contend with writes to referenced tables; additive does not mean lock-free. On a timeout, stop and let the transaction roll back rather than removing the guard. See [PostgreSQL locking](https://www.postgresql.org/docs/16/explicit-locking.html).

Evidence: `backups/dream-cast-20261014T155416791Z/20261014T160408899Z-production-clone-migration.json`.

## Feature/security audit

**Authentication/ownership: PASS for tested account protections.** Existing signed cookies, session-version revocation, active-user validation, author ownership and same-origin write checks are reused. Anonymous writes and normal-user admin access are denied; invalid actor IDs/unknown fields/markup/email nicknames are rejected. This does not override the hidden-movie blocker above.

**Nickname privacy: PASS for serialization and tested changes.** Generated defaults use an HMAC pseudonym, not account names/emails. Public payloads omit owner IDs/emails/private account data. Nickname edits resolve across existing submissions; administrator suspension resets the public nickname. All Dream Cast responses are private/no-store. Offensive-name checks remain a small baseline; multilingual/evasive abuse depends on reports and moderation.

**Voting concurrency: PASS.** Reran the current source against a fresh local PostgreSQL 16 QA database. Eight simultaneous same-account votes produced one row; eight distinct accounts produced exactly eight likes. Concurrent switching/removal preserved uniqueness and exact live totals. Duplicate submission races produced one acceptance and seven explicit conflicts. Self-votes were denied; account/owner-deletion cascades preserved totals and canonical data. Nine PostgreSQL checks passed. A 3,002-entry local list took about 15 ms; this is not a production latency guarantee. QA container was removed.

**Moderation permissions: PASS for authentication/role/origin/ownership.** Existing administrator session protection covers all admin routes. Private account/report data appears only in protected admin serializers. Moderation changes visibility/participation and writes an audit record. Active-vote inspection shows at most 50 entries, not a complete history of removed/switched votes. The UI cannot dismiss a report while keeping the suggestion visible in one action, though the API supports `hidden:false`; treat that as a follow-up usability item.

**Mobile: PASS for the reviewed local bundle.** Earlier production-bundle browser evidence covers 320/390/768/1440 px, no overflow, 44 px controls, compact actor cards, missing-role entry, autocomplete, optimistic rollback and bounded expansion. Eleven browser checks passed with synthetic APIs and no page errors. The current source is covered by full frontend tests. These results do not certify a future reconciled candidate; repeat browser checks against its exact bundle. Loading reserves a minimum section area rather than a measured full-card layout, so field CLS is not certified.

**Performance: conditional.** Public first reads materialize server-side ranked ID snapshots and prune expired entries. Pages are bounded and people/profile/reaction loads are batched. Snapshot storage grows with active sessions × community size; cleanup is request-driven. Cursor reads do not currently have a separate read-rate bucket. Monitor shared DB latency, snapshot storage and rate-limit effects, particularly shared-IP traffic. These are operational limits, not evidence of existing-feature regressions.

## Existing features/regression results

- **265 backend tests passed** across Dream Cast, movie/user/rating flows, games, multiplayer/chess, crawler rendering and Sequence Finder.
- **33 direct movie-search/deep-search/SEO tests passed**.
- **1,033 frontend tests passed across 80 files**, using four workers and a 15-second per-test budget. The first unrestricted parallel run had one Pixel Studio timeout; the isolated test passed, then the complete bounded run passed. No assertions were weakened.
- Readiness security expectations: **one failed (hidden-movie mutation), one passed**. This failure is a release blocker, separate from the passing regression count.
- Live API `main.py` and model-registration comparison showed only Dream Cast router/cache-header/model-import integration changes in those two local files. No search, games, rating or SEO changes are required by the feature. Actual-cast JSON-LD remains separate.
- Existing production containers remained unchanged throughout backup/restore/QA checks.

**Conclusion on noninterference:** the feature design and local regressions support isolation, and clone migration preserves existing data. They do **not** prove the proposed whole-working-tree image preserves the latest production frontend behavior. That guarantee requires the scoped runtime reconciliation and exact-image tests listed in blocker 2. No blanket “will not affect existing features” claim is made.

## Exact prepared deployment/rollback commands — BLOCKED, not executed

Command script: `ops/dream-cast-readiness-20261014/commands.ps1`. The manifest `command-plan.json` binds the full current Compose file chain and private override paths. There is no approved candidate manifest or candidate digest yet. The current `readiness.json` contains NO-GO; deployment invocation was checked and **stopped before any Docker/migration action**. A later approved run must supply an audited `approved-release.json` binding source/image/environment/backup hashes and startup/browser/auth/moderation evidence.

```powershell
Set-Location 'C:\Users\anadh\Development\indian-ott-tracker'

# ONLY after the blockers are fixed, exact candidate manifests are validated,
# and the user explicitly approves the new GO recommendation:
pwsh -NoProfile -File '.\ops\dream-cast-readiness-20261014\commands.ps1' -Action Deploy -Approved

# Application rollback after a separately authorized, recorded rollout:
pwsh -NoProfile -File '.\ops\dream-cast-readiness-20261014\commands.ps1' -Action Rollback -Approved
```

The reviewed deployment body first runs read-only preflight; streams only the exact c12→c13 SQL to `docker exec -i indian_ott_postgres psql -X -v ON_ERROR_STOP=1 -U ott_user -d ott_tracker`; then runs explicit Compose `up -d --no-deps --no-build --pull never --wait --wait-timeout 120 api`, API checks, and the same scoped frontend command. It never runs `upgrade head`, `compose down`, `down -v`, volume removal, PostgreSQL/Redis replacement or an all-service update. Future approval must cover replacing only the API/frontend application containers; this audit replaces none.

Rollback is pinned to the API/frontend image digests recorded above. It restores the old frontend first, then the old API with the read-only c12/c13 launcher. It **keeps the additive c13 tables and community data**. It does not replay the backup over a running production database or drop feature tables. Schema downgrade is a separate, destructive-to-feature-data option, tested only in the clone; it requires separate approval and prior feature-data export. The existing c12-only API command must never be used after c13 migration without the tested rollback override.

Pre/postflight templates are prepared, but are not substitutes for validated scoped candidate evidence. Their readiness/manifest checks remain closed. Re-run current identities, configuration equivalence, backup freshness, candidate runtime/source hashes, expected database target and an exact rollback rehearsal before changing NO-GO to GO.

Automatic approval review rejected an initial plan to persist production environment values in Compose files. That action was abandoned. The revised plan exports **no environment credentials**, stores only hashes/names for comparison and retains the existing configuration sources; exact environment equality remains a blocker rather than being bypassed.
