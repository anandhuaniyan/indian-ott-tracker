param([ValidateSet('Validate','Api','Frontend','RollbackApi','RollbackFrontend')] [string]$Phase='Validate')
$ErrorActionPreference='Stop'
$taskRoot='C:/Users/anadh/Development/indian-ott-tracker'
if ((Resolve-Path -LiteralPath (Join-Path $PSScriptRoot '../..')).Path -ne (Resolve-Path -LiteralPath $taskRoot).Path) {throw 'Wrong release repository'}
$taskRuntime=(docker inspect indian_ott_api | ConvertFrom-Json)[0]
if($LASTEXITCODE -ne 0){throw 'Cannot inspect live API'}
$taskAllowed=@('sha256:7ede5a18d56af55fb9b0614d9709199f523343e1a4eb7bffbf883e5a6ec1a275','sha256:bf724f52eedfaa158bd81029b8c69a260e1bfc4056c5fe7ebe65e4705bd0d8e8')
if ($taskRuntime.Image -notin $taskAllowed) {throw 'API image drift detected: stop and reconcile'}
$taskFrontend=(docker inspect indian-ott-tracker-frontend-1 | ConvertFrom-Json)[0]
if($LASTEXITCODE -ne 0 -or $taskFrontend.Image -notin @('sha256:31ac9a73564b5fb9c3c0c7936fdde0127400eda0d1b32a5112db43481f644f60','sha256:021bd007fdd3089f2c25efd0c1b66d6aeb0cc863abc3a758e4f87015f0459ff1')){throw 'Frontend image drift detected'}
$taskOtherNames=@('indian_ott_postgres','indian_ott_redis','indian-ott-tracker-worker-1','indian-ott-tracker-beat-1','indian_ott_cloudflared')
$taskOtherIds=@{}
foreach($taskName in $taskOtherNames){$taskOtherIds[$taskName]=docker inspect $taskName --format '{{.Id}}';if($LASTEXITCODE -ne 0){throw "Missing service $taskName"}}
$taskHashLine=$taskRuntime.Config.Env | Where-Object { $_.StartsWith('ADMIN_PASSWORD_HASH=') }
if(-not $taskHashLine){throw 'Current admin credential setting unavailable'}
$env:GAMES_RELEASE_ADMIN_HASH=$taskHashLine.Substring('ADMIN_PASSWORD_HASH='.Length)
try {
  $taskOverride=if($Phase.StartsWith('Rollback')){'rollback.override.yml'}else{'release.override.yml'}
  $taskArgs=@('compose','-p','indian-ott-tracker','--project-directory',$taskRoot,
    '-f',(Join-Path $taskRoot 'docker-compose.yml'),
    '-f',(Join-Path $taskRoot 'ops/final-production-repair-20261004/api.override.yml'),
    '-f',(Join-Path $taskRoot 'ops/final-production-repair-20261004/background-pins.override.yml'),
    '-f',(Join-Path $taskRoot 'ops/reminder-ui-20261004/frontend.override.yml'),
    '-f',(Join-Path $PSScriptRoot $taskOverride))
  $taskConfig=(& docker @taskArgs config --format json | ConvertFrom-Json)
  if($LASTEXITCODE -ne 0){throw 'Compose validation failed'}
  $taskLiveMap=@{}
  foreach($taskItem in $taskRuntime.Config.Env){$taskPair=$taskItem.Split('=',2);$taskLiveMap[$taskPair[0]]=$taskPair[1]}
  foreach($taskSetting in $taskConfig.services.api.environment.PSObject.Properties){
    # `compose config` escapes dollars for round-trip YAML/JSON rendering.
    $taskResolvedValue=([string]$taskSetting.Value).Replace('$$','$')
    if($taskLiveMap[$taskSetting.Name] -cne $taskResolvedValue){throw "Unexpected API environment change: $($taskSetting.Name)"}
  }
  if(($taskConfig.services.api.command -join ' ') -ne 'uvicorn app.main:app --host 0.0.0.0 --port 8000 --proxy-headers --forwarded-allow-ips=*'){throw 'Unsafe API startup command'}
  foreach($taskMount in $taskConfig.services.api.volumes){
    if($taskMount.target -eq '/app/media' -and $taskConfig.volumes.ott_media_data.name -ne 'indian-ott-tracker_ott_media_data'){throw 'Wrong media volume'}
    if($taskMount.target -eq '/app/private_uploads' -and $taskConfig.volumes.ott_private_uploads.name -ne 'indian-ott-tracker_ott_private_uploads'){throw 'Wrong private volume'}
  }
  Write-Output 'PASS: live environment preserved, canonical storage, direct API startup, explicit production project.'
  if($taskConfig.volumes.ott_postgres_data.name -ne 'indian-ott-tracker_ott_postgres_data'){throw 'Wrong original database volume'}
  if($Phase -ne 'Validate'){
    $taskService=if($Phase.EndsWith('Api')){'api'}else{'frontend'}
    & docker @taskArgs up -d --no-deps --no-build --pull never --wait --wait-timeout 120 $taskService
    if($LASTEXITCODE -ne 0){throw "Targeted $taskService release failed; inspect and use reviewed rollback if needed"}
    foreach($taskName in $taskOtherNames){if((docker inspect $taskName --format '{{.Id}}') -ne $taskOtherIds[$taskName]){throw "Unexpected service recreation: $taskName"}}
    Write-Output 'PASS: all five data/background/tunnel service identities unchanged.'
  }
} finally {Remove-Item Env:GAMES_RELEASE_ADMIN_HASH -ErrorAction SilentlyContinue}
