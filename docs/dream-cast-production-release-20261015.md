# Dream Cast controlled production release — BLOCKED

**Historical stopped deployment attempt.** The scoped preflight and fresh backup have since passed; see `docs/dream-cast-final-readiness-20261015.md`. No deployment has occurred, and new explicit deployment approval remains required.

Attempt: 15 October 2026, approximately 01:16 UTC / 09:16 Asia/Singapore. The user explicitly approved the exact validated candidates, conditional on every mandatory preflight and fresh-backup check passing.

**Deployment stopped at the first failed preflight. No production migration, application replacement, credential change, test-data write, volume change or rollback was performed.** No application code or candidate image was changed or rebuilt.

## Exact blocker

Read-only command executed:

```powershell
node ops/dream-cast-readiness-20261014/preflight.cjs
```

It exited **1**, with `AssertionError [ERR_ASSERTION]` in `audit-lib.cjs:25` at the `allRunningIds` comparison. The host-wide running-container inventory changed from the recorded baseline: five additional container IDs and four missing baseline IDs. Their ownership/purpose was not investigated after the failure, respecting the instruction to STOP immediately. This is not evidence that OTTTracker itself changed; the gate compares every running container on the Docker host.

Baseline IDs absent from the current inventory (corrected after investigation):

- `34d70c05b5f1ab0ad0cb57edc050b43e530141688ace15fab7b934037d72d923`
- `7248c5b0db0347f53c5045ad07141d31197230789370fab6778c7a1ac96bb72f`
- `8005976bcba55afe997e6232e4d3b3c1401fde59835bdf98a3ff42bde806c32f`
- `c3072573af9d4097a3a5301d00fb3faccf0a3db9d7f7f2564fd6de7fb3d3e676`

Current IDs absent from the saved baseline (corrected after investigation):

- `6c680cd3016790c4a5bd3f891389f090a66fae2d522b80493c033a1594516174`
- `73fa9bf2a586ada1dbbff978d74aac4c446b9da5a4b78b9784fe17aa5013ba77`
- `7e05a90c16e88927a0d669a098fd3782178a7177b24019bcf38c3810073ce177`
- `aa49174a5a8dae4cdec2ca918c77f3eda986374e675d4dd6426f4e42ff5cc5a6`
- `ad1fabbe2d95fb98cfc7ac1cabeb05bb7be5775eeda65111a8b590321fbdc27e`

No baseline was overwritten and no guard was bypassed. A future attempt requires review of this inventory difference and a justified preflight treatment of unrelated host containers, followed by all remaining gates. Production resources must not be replaced to force the comparison to pass.

## Preflight results

- **PASS:** required seven services belong to `indian-ott-tracker`, are running and satisfy existing health checks; tunnel has no health check. The capture rejects duplicate project services and duplicate service aliases.
- **PASS:** all seven service records exactly match the baseline, including IDs, images, environment evidence, configuration/host hashes, mounts, network assignments, restart counts and startup timestamps. Network identity matched. PostgreSQL data-volume identity matched.
- **FAIL:** host-wide running-container inventory equality, as detailed above.
- **NOT COMPLETED:** explicit revision comparison, retained archive checksum/freshness, source Compose configuration fingerprint, candidate/rollback image availability and digest checks, source and migration hashes. The live database was queried read-only during capture, but its result was not emitted or compared before the inventory assertion failed.
- **NOT COMPLETED:** fresh timestamped backup and isolated restore verification. Existing verified backup and all previous evidence were retained.
- No credential values were printed, exported, persisted or modified.

## Release and database state

No Dream Cast candidate was deployed. Current API/frontend service records still matched the original recorded images during capture:

- API: `sha256:b2a901562ab066f36c5d069659132fcd568c557a830fbcdfebcedc451edc4189`.
- Frontend: `sha256:8f3980e0102b69e2670fc18aea0231f94d33013ff93e8af53d5b8d1dd0c338ae`.

Approved but **not deployed or reverified in this attempt**:

- API: `sha256:2ed572318ced7da1d6677bdc9a2b1dc7511f7fb5cb7f02e3465b473c831e1f26`.
- Frontend: `sha256:1442e3b52cd0bcaaa81a2cbebac521dcc6f0ab0dc785fede96b3b7fd395493fa`.
- Compatible rollback API: `sha256:a61f6dfb1654e3aec727cc10a0d257d897c81545b3bfdd631f2cf2536a93ca39`.

Expected pre-release revision is `c12a2026merge`; target is `c13a2026dream`. No migration ran, so this attempt made no database revision change. A new current-revision verification remains required before resuming.

## Backup and recovery

Retained earlier certified archive:
`C:\Users\anadh\Development\indian-ott-tracker\backups\dream-cast-20261014T155416791Z\production.dump`.

Earlier certification: 154,499,492 bytes, SHA-256 `5da781dbf62002972f408c03438bb7a9744bec1e8a27b6d2bfa8a693f804b3de`; all 83 tables restored and compared against the exported snapshot. This attempt did not recertify the archive. It does not substitute for the newly requested backup.

Full database recovery requires a separately authorized controlled restore, preserving production role/configuration and media volumes. Verify the archive in a disposable isolated PostgreSQL 16 environment with `pg_restore --exit-on-error --no-owner --no-acl` before planning recovery. Never restore it over current production as routine application rollback.

The exact previously tested application rollback command is:

```powershell
Set-Location 'C:\Users\anadh\Development\indian-ott-tracker'
pwsh -NoProfile -File '.\ops\dream-cast-readiness-20261014\commands.ps1' -Action Rollback -Approved
```

It restores the original frontend, then the compatible API, retaining c13 and Dream Cast data. It does not downgrade, restore the database or remove volumes. **Not executed or needed in this attempt:** no deployment occurred. Prior isolated-clone recovery verification remains documented in `docs/dream-cast-blockers-resolved-20261015.md`.

## Verification and recommendation

Dream Cast production smoke tests, existing-feature production regression checks, Chromium/WebKit desktop/tablet/mobile checks and ten-minute post-release monitoring were **not run**, because deployment was blocked. Previous isolated validation remains historical evidence, not production-release success. Farm & Build and unrelated services were untouched.

**Recommendation: NO-GO for this execution attempt.** Review the host inventory discrepancy before a new attempt; do not weaken or silently bypass the failed gate. Existing approval was conditional and did not authorize continuing after a failed preflight.

