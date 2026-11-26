$ErrorActionPreference = 'Stop'

# Always address the original project and preserved volume names explicitly.
$recoveryRepoRoot = Split-Path -Parent (Split-Path -Parent $PSScriptRoot)
$recoveryBaseCompose = Join-Path $recoveryRepoRoot 'docker-compose.yml'
$recoveryImagesOverride = Join-Path $PSScriptRoot 'images.override.yml'

docker compose --project-directory $recoveryRepoRoot -p indian-ott-tracker -f $recoveryBaseCompose -f $recoveryImagesOverride --profile tunnel config --quiet
if ($LASTEXITCODE -ne 0) { throw 'Production recovery configuration is invalid.' }

docker compose --project-directory $recoveryRepoRoot -p indian-ott-tracker -f $recoveryBaseCompose -f $recoveryImagesOverride --profile tunnel up -d --no-build --pull never --wait --wait-timeout 120 postgres redis api frontend worker beat cloudflared
if ($LASTEXITCODE -ne 0) { throw 'Production services did not become healthy. Inspect them before retrying.' }

docker compose --project-directory $recoveryRepoRoot -p indian-ott-tracker -f $recoveryBaseCompose -f $recoveryImagesOverride --profile tunnel ps
