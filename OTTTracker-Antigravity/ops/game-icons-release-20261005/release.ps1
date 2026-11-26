param([ValidateSet('Validate','Deploy','Rollback')] [string]$Phase='Validate')
$ErrorActionPreference='Stop'
$taskRoot='C:/Users/anadh/Development/indian-ott-tracker'
if((Resolve-Path -LiteralPath (Join-Path $PSScriptRoot '../..')).Path -ne (Resolve-Path -LiteralPath $taskRoot).Path){throw 'Wrong release repository'}
$taskApi=(docker inspect indian_ott_api | ConvertFrom-Json)[0]
if($LASTEXITCODE -ne 0 -or $taskApi.Image -ne 'sha256:bf724f52eedfaa158bd81029b8c69a260e1bfc4056c5fe7ebe65e4705bd0d8e8'){throw 'API drift: stop and reconcile'}
$taskFrontend=(docker inspect indian-ott-tracker-frontend-1 | ConvertFrom-Json)[0]
if($LASTEXITCODE -ne 0 -or $taskFrontend.Image -notin @('sha256:a65889a3b228ad039a72c99a034db8d41c8936f7d141280567a3ae3ae912f1fa','sha256:31ac9a73564b5fb9c3c0c7936fdde0127400eda0d1b32a5112db43481f644f60')){throw 'Frontend drift: stop and reconcile'}
$taskOtherNames=@('indian_ott_api','indian_ott_postgres','indian_ott_redis','indian-ott-tracker-worker-1','indian-ott-tracker-beat-1','indian_ott_cloudflared')
$taskOtherIds=@{}
foreach($taskName in $taskOtherNames){$taskOtherIds[$taskName]=docker inspect $taskName --format '{{.Id}}';if($LASTEXITCODE -ne 0){throw "Missing service $taskName"}}
$taskHashLine=$taskApi.Config.Env | Where-Object {$_.StartsWith('ADMIN_PASSWORD_HASH=')}
if(-not $taskHashLine){throw 'Cannot preserve current API credential setting'}
$env:GAMES_RELEASE_ADMIN_HASH=$taskHashLine.Substring('ADMIN_PASSWORD_HASH='.Length)
try {
  $taskOverride=if($Phase -eq 'Rollback'){'rollback.override.yml'}else{'release.override.yml'}
  $taskArgs=@('compose','-p','indian-ott-tracker','--project-directory',$taskRoot,
    '-f',(Join-Path $taskRoot 'docker-compose.yml'),
    '-f',(Join-Path $taskRoot 'ops/final-production-repair-20261004/api.override.yml'),
    '-f',(Join-Path $taskRoot 'ops/final-production-repair-20261004/background-pins.override.yml'),
    '-f',(Join-Path $taskRoot 'ops/reminder-ui-20261004/frontend.override.yml'),
    '-f',(Join-Path $taskRoot 'ops/games-release-20261005/release.override.yml'),
    '-f',(Join-Path $PSScriptRoot $taskOverride))
  $taskConfig=(& docker @taskArgs config --format json | ConvertFrom-Json)
  if($LASTEXITCODE -ne 0){throw 'Composition validation failed'}
  if($taskConfig.services.api.image -ne $taskApi.Image){throw 'Resolved API image differs from live'}
  $taskLiveMap=@{}
  foreach($taskItem in $taskApi.Config.Env){$taskPair=$taskItem.Split('=',2);$taskLiveMap[$taskPair[0]]=$taskPair[1]}
  foreach($taskSetting in $taskConfig.services.api.environment.PSObject.Properties){
    if($taskLiveMap[$taskSetting.Name] -cne ([string]$taskSetting.Value).Replace('$$','$')){throw "Unexpected API environment change: $($taskSetting.Name)"}
  }
  if(($taskConfig.services.api.command -join ' ') -ne 'uvicorn app.main:app --host 0.0.0.0 --port 8000 --proxy-headers --forwarded-allow-ips=*'){throw 'Unsafe API startup command'}
  Write-Output 'PASS: reviewed icon image, canonical composition, existing API settings preserved.'
  if($Phase -ne 'Validate') {
    & docker @taskArgs up -d --no-deps --no-build --pull never --wait --wait-timeout 120 frontend
    if($LASTEXITCODE -ne 0){throw 'Frontend deployment failed; inspect before using reviewed rollback'}
    foreach($taskName in $taskOtherNames){
      $taskActual=docker inspect $taskName --format '{{.Id}}'
      if($LASTEXITCODE -ne 0 -or $taskActual -ne $taskOtherIds[$taskName]){throw "Unexpected service recreation: $taskName"}
    }
    Write-Output 'PASS: frontend healthy; all six non-frontend container IDs unchanged.'
  }
} finally {Remove-Item Env:GAMES_RELEASE_ADMIN_HASH -ErrorAction SilentlyContinue}
