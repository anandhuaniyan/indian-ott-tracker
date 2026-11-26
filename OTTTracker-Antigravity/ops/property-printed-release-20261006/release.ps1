param([ValidateSet('Validate','Deploy','Rollback')] [string]$Phase='Validate')
$ErrorActionPreference='Stop'
$taskRoot='C:/Users/anadh/Development/indian-ott-tracker'
if((Resolve-Path -LiteralPath (Join-Path $PSScriptRoot '../..')).Path -ne (Resolve-Path -LiteralPath $taskRoot).Path){throw 'Wrong release repository'}
$taskApi=(docker inspect indian_ott_api | ConvertFrom-Json)[0]
if($LASTEXITCODE -ne 0 -or $taskApi.Image -ne 'sha256:7ede5a18d56af55fb9b0614d9709199f523343e1a4eb7bffbf883e5a6ec1a275'){throw 'API drift: stop and reconcile'}
$taskFrontend=(docker inspect indian-ott-tracker-frontend-1 | ConvertFrom-Json)[0]
$taskCandidate='sha256:b2f4fe9755840574964e956bebab8e426a9be7888af2e751c1b609349d137674'
$taskPrevious='sha256:49f22af874bc7a033d656af4d22e1bd963197387b5c82b0c2baaf60e0c8ab20d'
if($LASTEXITCODE -ne 0 -or $taskFrontend.Image -notin @($taskPrevious,$taskCandidate)){throw 'Frontend drift: stop and reconcile'}
if($taskFrontend.Mounts.Count -ne 0){throw 'Unexpected frontend mounts'}
if($taskFrontend.Config.Labels.'com.docker.compose.project' -ne 'indian-ott-tracker'){throw 'Wrong live project'}
$taskOtherNames=@('indian_ott_api','indian_ott_postgres','indian_ott_redis','indian-ott-tracker-worker-1','indian-ott-tracker-beat-1','indian_ott_cloudflared')
$taskOtherIds=@{}
foreach($taskName in $taskOtherNames){$taskOtherIds[$taskName]=docker inspect $taskName --format '{{.Id}}';if($LASTEXITCODE -ne 0){throw "Missing service $taskName"}}
$taskHashLine=$taskApi.Config.Env | Where-Object {$_.StartsWith('ADMIN_PASSWORD_HASH=')}
if(-not $taskHashLine){throw 'Cannot preserve current API setting'}
$env:GAMES_RELEASE_ADMIN_HASH=$taskHashLine.Substring('ADMIN_PASSWORD_HASH='.Length)
try {
  $taskOverride=if($Phase -eq 'Rollback'){'rollback.override.yml'}else{'release.override.yml'}
  $taskArgs=@('compose','-p','indian-ott-tracker','--project-directory',$taskRoot,
    '-f',(Join-Path $taskRoot 'docker-compose.yml'),
    '-f',(Join-Path $taskRoot 'ops/final-production-repair-20261004/api.override.yml'),
    '-f',(Join-Path $taskRoot 'ops/final-production-repair-20261004/background-pins.override.yml'),
    '-f',(Join-Path $taskRoot 'ops/reminder-ui-20261004/frontend.override.yml'),
    '-f',(Join-Path $taskRoot 'ops/request-movie-release-20261005/release.override.yml'),
    '-f',(Join-Path $PSScriptRoot $taskOverride))
  $taskConfig=(& docker @taskArgs config --format json | ConvertFrom-Json)
  if($LASTEXITCODE -ne 0 -or $taskConfig.services.api.image -ne $taskApi.Image){throw 'Invalid composition or API image drift'}
  $taskMap=@{}
  foreach($taskItem in $taskApi.Config.Env){$taskPair=$taskItem.Split('=',2);$taskMap[$taskPair[0]]=$taskPair[1]}
  foreach($taskSetting in $taskConfig.services.api.environment.PSObject.Properties){if($taskMap[$taskSetting.Name] -cne ([string]$taskSetting.Value).Replace('$$','$')){throw "API environment drift: $($taskSetting.Name)"}}
  if(($taskConfig.services.api.command -join ' ') -ne 'uvicorn app.main:app --host 0.0.0.0 --port 8000 --proxy-headers --forwarded-allow-ips=*'){throw 'Unsafe API command'}
  if($taskConfig.volumes.ott_postgres_data.name -ne 'indian-ott-tracker_ott_postgres_data'){throw 'Wrong database volume'}
  if($taskConfig.services.frontend.volumes.Count -gt 0){throw 'Unexpected frontend mount'}
  if($taskConfig.services.frontend.ports.Count -ne 1 -or $taskConfig.services.frontend.ports[0].host_ip -ne '127.0.0.1' -or $taskConfig.services.frontend.ports[0].published -ne '5173'){throw 'Unexpected frontend exposure'}
  Write-Output 'PASS: pinned frontend, canonical project, live API settings and data/background identities preserved.'
  if($Phase -ne 'Validate') {
    & docker @taskArgs up -d --no-deps --no-build --pull never --wait --wait-timeout 120 frontend
    if($LASTEXITCODE -ne 0){throw 'Frontend release failed; inspect before reviewed rollback'}
    foreach($taskName in $taskOtherNames){if((docker inspect $taskName --format '{{.Id}}') -ne $taskOtherIds[$taskName]){throw "Unexpected recreation: $taskName"}}
    $taskExpected=if($Phase -eq 'Rollback'){$taskPrevious}else{$taskCandidate}
    if((docker inspect indian-ott-tracker-frontend-1 --format '{{.Image}}') -ne $taskExpected){throw 'Frontend identity mismatch'}
    Write-Output 'PASS: frontend healthy; all six other service identities unchanged.'
  }
} finally {Remove-Item Env:GAMES_RELEASE_ADMIN_HASH -ErrorAction SilentlyContinue}
