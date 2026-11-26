param([ValidateSet('Validate','Api','Frontend','RollbackApi','RollbackFrontend')] [string]$Phase='Validate')
$ErrorActionPreference='Stop'
$taskRoot='C:/Users/anadh/Development/indian-ott-tracker'
if ((Resolve-Path -LiteralPath (Join-Path $PSScriptRoot '../..')).Path -ne (Resolve-Path -LiteralPath $taskRoot).Path) {throw 'Wrong release repository'}
$taskRuntime=(docker inspect indian_ott_api | ConvertFrom-Json)[0]
if($LASTEXITCODE -ne 0){throw 'Cannot inspect live API'}
$taskAllowed=@('sha256:35f021291d797a66a707211428f621ecb0ad59bb0785c4a4f860e5177b94c72c','sha256:bf724f52eedfaa158bd81029b8c69a260e1bfc4056c5fe7ebe65e4705bd0d8e8')
if ($taskRuntime.Image -notin $taskAllowed) {throw 'API image drift detected: stop and reconcile'}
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
  if($Phase -ne 'Validate'){
    $taskService=if($Phase.EndsWith('Api')){'api'}else{'frontend'}
    & docker @taskArgs up -d --no-deps --no-build --pull never --wait --wait-timeout 120 $taskService
    if($LASTEXITCODE -ne 0){throw "Targeted $taskService release failed; inspect and use reviewed rollback if needed"}
  }
} finally {Remove-Item Env:GAMES_RELEASE_ADMIN_HASH -ErrorAction SilentlyContinue}
