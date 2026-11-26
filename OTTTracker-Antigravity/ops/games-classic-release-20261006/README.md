# Classic Games frontend release

See `docs/games-classic-production-release-20261006.md` for verification and identities.

From the canonical repository root:

```powershell
./ops/games-classic-release-20261006/release.ps1 -Phase Validate
# Only when a release/rollback is authorized:
./ops/games-classic-release-20261006/release.ps1 -Phase Deploy
./ops/games-classic-release-20261006/release.ps1 -Phase Rollback
```

Frontend only. Current Request Movie API stays pinned and running. No migrations or data restore. Helpers stop on unexpected image drift. Do not use historical Games/icon release helpers, the malformed general deployment script, or an unrestricted Compose build/up/down for this release.

The current release's isolated source is retained under `tmp/games-classic-release-20261006/stage-frontend`. Baseline build reproduction was completed before applying replacements; re-running the Baseline phase intentionally refuses to overwrite that stage.
