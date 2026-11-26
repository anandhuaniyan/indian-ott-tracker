$ErrorActionPreference = 'Stop'
$reminderRepo = Split-Path -Parent (Split-Path -Parent $PSScriptRoot)
$reminderCompose = Join-Path $reminderRepo 'docker-compose.yml'
$reminderRecovery = Join-Path $reminderRepo 'ops/recovery-20261004/images.override.yml'
$reminderOverride = Join-Path $PSScriptRoot 'worker.override.yml'
docker compose --project-directory $reminderRepo -p indian-ott-tracker -f $reminderCompose -f $reminderRecovery -f $reminderOverride up -d --no-deps --no-build --pull never --wait --wait-timeout 120 worker
if ($LASTEXITCODE -ne 0) { throw 'Worker startup failed. Inspect before retrying; this script sends no notification.' }
