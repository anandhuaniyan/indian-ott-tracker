# Dream Cast final readiness — GO for explicit deployment approval

Completed 15 October 2026, approximately **13:27 Singapore / 05:27 UTC**. **No deployment is authorized or performed by this work.** No production migration, restart, replacement, account change, credential change or volume deletion occurred. Farm & Build and unrelated applications were untouched. Only newly created offline backup-verification containers were started and removed.

## Corrected gate — PASS

Host-wide running-container equality has been removed as a release condition. `sameContainers()` still compares the seven production service records and network/revision exactly; unrelated additions/removals are returned as diagnostic evidence. `capture()` now inspects **all 52 existing containers, including stopped containers**, and applies the resource guard before returning a successful state.

Protected checks remain: Compose project `indian-ott-tracker`, seven running expected services, canonical project directory and labels, exact image/container/configuration/host hashes, all runtime environment evidence, network and service aliases, mounts, ports, startup/restart state, health, PostgreSQL volume identity and actual database identity (`ott_tracker`, role `ott_user`). Revision must be `c12a2026merge`, with no Dream Cast tables. Source Compose fingerprint, candidate/rollback image IDs, feature source hashes, migration SQL hash and backup freshness/integrity checks remain enforced.

Foreign containers fail for critical named-volume access, overlapping bind sources, production network attachment, conflicting host-port/protocol/address bindings, production container namespace/links/volume dependencies, host networking, duplicate project labels or a renamed Compose project using the production directory. Windows/Docker Desktop mount paths are normalized, including host-root overlap. Stopped unauthorized resource consumers also fail.

The forward guard binds **16 operational/backup evidence files by SHA-256**, including the resource guard, exact exception baseline, commands, Compose overrides and backup certification/completion. Editing a bound guard or exception requires renewed validation. Application code and immutable candidates were not rebuilt or changed. Original release manifests were preserved as `validated-release-before-scoped-preflight.json` in both operational directories; current manifests reference the fresh verified backup and still record `userApproval:false`.

Final live **forward preflight PASS** and **rollback preflight PASS**. Forward evidence: `ops/dream-cast-release-20261015/scoped-preflight-qualified-final.txt`; rollback evidence: `scoped-preflight-rollback-qualified-final.txt`.

## Host inventory differences — explained, non-blocking

Relative to the saved Dream Cast baseline:

- Prowlarr: `34d70c05b5f1…` replaced by `ad1fabbe2d95…`.
- qBittorrent: `7248c5b0db03…` replaced by `73fa9bf2a586…`.
- Radarr: `8005976bcba5…` replaced by `7e05a90c16e8…`.
- Sonarr: `c3072573af9d…` replaced by `aa49174a5a8d…`.
- Seerr: `6c680cd30167…` added relative to the baseline.

These are project `compose`, use `compose_default`, media-specific binds and ports, and share no critical OTTTracker resources or declared dependencies. Four replacement image IDs equal their historical predecessors. Full IDs and historical/current evidence remain in `docs/dream-cast-preflight-investigation-20261015.md` and its linked JSON files. The earlier report's reversed added/missing labels were corrected. The new gate reports these changes without failing.

## Discord and retained utilities — PASS, exact-state exceptions

Discord container `22dc19719aaf652a5f1a01584df6b391171c90b67512c3b0ba25996376b11c4c` remains running with its original image, configuration and HostConfig hashes, corroborated against historical evidence. Its existing attachment to `indian_ott_network` is preserved. The guard checks its full sanitized record exactly; an image/configuration/resource/state change or missing integration fails.

Scanning stopped containers found additional existing resources that the old running-only check never covered. `resource-baseline.json` records narrow exact-state exceptions for:

- Stopped `indian_ott_pgadmin`.
- Stopped `otttracker-recovery-api-schema-check-20261004`: network none, no mounts or ports.
- Stopped `otttracker-recovery-physical-backup-20261004` and `otttracker-recovery-volume-check-20261004`: network none, no ports; PostgreSQL source volume mounted **read-only**. The physical-backup helper also retains a writable backup-directory mount and separate scratch volume.
- Three stopped enrichment utilities: `indian_ott_imdb_enrichment`, `indian_ott_recent_enrichment`, `indian_ott_enrichment`. Created in September; no published ports or writable mounts, retaining production-network configuration.

These resources were inspected and pinned in place, not started, detached or cleaned up. No blanket exemption exists for old names or labels: exact IDs/configuration/mounts/networks/state must remain unchanged; starting a retained stopped utility fails validation. The stopped helpers' original authorization was not independently established from human approval records; this work authorizes only preserving their inspected inert state, not running them. Future cleanup requires its own scope.

## Regression validation — PASS

**31 offline tests passed**, zero skipped or failed. They cover unrelated start/stop/removal/recreation; volume, bind, network, port, namespace and dependency conflicts; duplicate/renamed production stacks; missing services; changed image/environment/mount/network; revision mismatch; missing/changed Discord; activation of a stopped exception; Windows path aliases and root mounts; differing address/protocol port cases.

Run with:

```powershell
node .\ops\dream-cast-readiness-20261014\resource-guard.test.cjs
```

The saved final run used `node --test`; evidence is `ops/dream-cast-release-20261015/scoped-preflight-final-tests-31.txt`. Live checks are read-only, separate from fixture mutations.

## Exact candidates and preservation — PASS

- API: `sha256:2ed572318ced7da1d6677bdc9a2b1dc7511f7fb5cb7f02e3465b473c831e1f26`.
- Frontend: `sha256:1442e3b52cd0bcaaa81a2cbebac521dcc6f0ab0dc785fede96b3b7fd395493fa`.
- Compatible rollback API: `sha256:a61f6dfb1654e3aec727cc10a0d257d897c81545b3bfdd631f2cf2536a93ca39`.
- Rollback frontend: `sha256:8f3980e0102b69e2670fc18aea0231f94d33013ff93e8af53d5b8d1dd0c338ae`.

All four were inspected by immutable ID and matched the manifest. Production API remains `sha256:b2a901562ab066f36c5d069659132fcd568c557a830fbcdfebcedc451edc4189`; frontend remains the rollback frontend above, exactly the bases used for candidate reconciliation. The scope hash and all bound feature sources still match. Therefore prior exact-image filesystem evidence remains applicable: **214 existing frontend non-index assets and 334 existing API files preserved**, only scoped Dream Cast integration changes. Recent games, chess, search and SEO releases remain represented in that preserved baseline; no Farm & Build upgrade was introduced.

Current production health, search, games and movie detail reads returned 200; anonymous auth/me returned expected 401; Dream Cast admin returned expected 404 because Dream Cast is not deployed. Evidence: `ops/dream-cast-release-20261015/final-image-and-read-checks.json`.

Earlier exact-candidate validation remains 318 backend tests, 1,047 frontend tests, nine PostgreSQL concurrency checks, 13 isolated actual-image browser checks, and production-clone forward/data-preserving rollback rehearsal. Those suites were not rerun for this operations-only correction, and are not described as new production smoke tests. Scope/immutable identities and current unchanged production bases were revalidated instead.

## Fresh backup and isolated restore — PASS

Archive: `C:\Users\anadh\Development\indian-ott-tracker\backups\dream-cast-20261015T052227231Z\production.dump`.

- Created around **13:22 Singapore**, verification completed **13:25:16 Singapore** on 15 October.
- **155,051,674 bytes**; SHA-256 **`f47d81e263a52219085e0a0fdfc0d1b4638b3f3ace237374ef74ce841e642738`**.
- Full custom-format dump retains source ownership/ACL metadata. Exported repeatable-read read-only snapshot supplies both the dump and comparison fingerprints. User/SYSTEM-only ACLs verified; Git/Docker exclusion checked. No application environment secrets were exported separately or printed. The authorized database archive contains private production data and must remain protected.
- All **83 public tables** restored with equal row counts/content fingerprints, including users/authentication, movies, cast/crew, ratings, games, donations and administrative data. Source schema objects match semantically, using only the same five previously reviewed varchar-array cast rendering normalizations, preserving values/types/order.
- Exact production PostgreSQL image; network none, zero published ports, read-only root filesystem, bounded tmpfs, no persistent volumes, no production mounts; only the archive mounted read-only. Restore uses `pg_restore --exit-on-error --no-owner --no-acl` in the isolated verifier.
- Verification retry completion records `pass:true`, no source writes, production containers unchanged and verifier removed. All earlier backups retained, including the certified 14 October archive.

Certificates in the new backup directory: `20261015T052408578Z-verified-backup-retry.json`, `20261015T052408578Z-completion-retry.json`, `source-snapshot.json`, `schema-normalization.json`. The first restore also matched all tables/schema, but its final check failed because this agent changed metadata shape while the running process retained the old module in memory. `failure.json` is preserved. A full second restore in a fresh process passed; no assertion or data comparison was bypassed. Only backup verification ran on this new clone, with **no migration**.

Production currently has 48,193 movies, 10 users, one community rating, revision c12 and zero Dream Cast tables. Movie growth since the previous snapshot is not treated as a container mismatch. Row-content preservation is certified against the new exported snapshot, not an older live count.

## Recovery and exact commands — prepared, not executed

Read-only deployment prerequisite, rerun immediately before any future release:

```powershell
Set-Location 'C:\Users\anadh\Development\indian-ott-tracker'
node .\ops\dream-cast-readiness-20261014\preflight.cjs
```

After explicit new deployment approval only:

```powershell
pwsh -NoProfile -File '.\ops\dream-cast-readiness-20261014\commands.ps1' -Action Deploy -Approved
```

The script applies only guarded c12→c13 SQL, with revision lock, 3-second lock timeout and 60-second statement timeout, then replaces only API, verifies it, and replaces only frontend. Exact image overrides, no build/pull/dependencies. On migration failure stop; never relax guards. Production DB/Redis/worker/beat/tunnel and their volumes stay in place.

Data-preserving application rollback, only under an approved release/incident procedure:

```powershell
pwsh -NoProfile -File '.\ops\dream-cast-readiness-20261014\commands.ps1' -Action Rollback -Approved
```

This restores original frontend first, then the c12/c13-compatible rollback API. It keeps c13 tables and Dream Cast data, never restores an old DB snapshot or runs destructive downgrade. Its revised read-only resource/configuration/infrastructure guard passed on current production; the exact application rollback was previously tested on an isolated production-data clone.

Repeat isolated restore verification, if required, without any production migration:

```powershell
node .\ops\dream-cast-readiness-20261014\verify-existing.cjs '.\backups\dream-cast-20261015T052227231Z' --backup-only
```

That verifier creates a new offline PostgreSQL container, restores the archive and compares against its saved snapshot, then removes only its own container. A real database disaster recovery is separate: preserve roles/configuration/media, validate the archive, restore into a new isolated target first, and obtain explicit authorization for cutover. Do not replay this archive over active production as routine release rollback.

## Remaining conditions and recommendation

**GO for explicit deployment approval. No technical blocker remains in this revised preflight/backup scope. Deployment remains unauthorized.** The manifest's 24-hour backup limit is measured conservatively from before snapshot acquisition; rerun preflight at execution and renew backup if expired. Any production/configuration/integration drift requires review, not baseline overwriting. Shared-host CPU/memory/disk contention remains possible despite resource separation; health passed, but this is not a load test or a host-capacity guarantee.

Production Dream Cast smoke tests, Chromium/WebKit desktop/tablet/mobile checks and at least ten minutes of post-release monitoring remain required **after a separately approved deployment**. Snapshot-table growth, contextual nickname moderation and brief migration FK locking remain the previously documented operational risks. No blanket claim of zero future impact is made.

