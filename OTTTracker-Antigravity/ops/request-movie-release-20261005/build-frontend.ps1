param([ValidateSet('Baseline','Release')] [string]$Phase='Baseline')
$ErrorActionPreference='Stop'
$taskRoot='C:/Users/anadh/Development/indian-ott-tracker'
$taskStage=Join-Path $taskRoot 'tmp/request-movie-release-20261005/stage-frontend'
$taskKeys=@('VITE_API_URL','VITE_SITE_URL','VITE_GA_MEASUREMENT_ID','VITE_ADSENSE_CLIENT_ID','VITE_ADSENSE_SLOT_ID','VITE_ENABLE_OTT_UPDATES','VITE_SITE_CONTACT_EMAIL','VITE_GOOGLE_SITE_VERIFICATION')
$taskOld=@{}
foreach($taskKey in $taskKeys){$taskOld[$taskKey]=[Environment]::GetEnvironmentVariable($taskKey,'Process');[Environment]::SetEnvironmentVariable($taskKey,'','Process')}
try {
  foreach($taskLine in Get-Content -LiteralPath (Join-Path $taskRoot '.env')) {
    if($taskLine -match '^([A-Z_]+)=(.*)$') {
      $taskKey=$Matches[1];$taskValue=$Matches[2]
      if($taskKey -eq 'SITE_CONTACT_EMAIL'){$taskKey='VITE_SITE_CONTACT_EMAIL'}
      if($taskKey -eq 'GOOGLE_SITE_VERIFICATION'){$taskKey='VITE_GOOGLE_SITE_VERIFICATION'}
      if($taskKey -in $taskKeys){[Environment]::SetEnvironmentVariable($taskKey,$taskValue,'Process')}
    }
  }
  Push-Location $taskStage
  try {
    if($Phase -eq 'Release') { & npm test -- --run; if($LASTEXITCODE -ne 0){throw 'Isolated frontend tests failed'} }
    & npm run build
    if($LASTEXITCODE -ne 0){throw 'Isolated frontend build failed'}
    $taskHtml=Get-Content -LiteralPath 'dist/index.html' -Raw
    if($taskHtml -notmatch '/assets/(index-[^"\s]+\.js)'){throw 'Entry bundle missing'}
    $taskEntry=$Matches[1]
    if($Phase -eq 'Baseline' -and $taskEntry -ne 'index-_hgcs_0I.js'){throw "Production source reproduction failed: $taskEntry"}
    Write-Output "PASS: $Phase build entry $taskEntry"
  } finally {Pop-Location}
} finally {
  foreach($taskKey in $taskKeys){[Environment]::SetEnvironmentVariable($taskKey,$taskOld[$taskKey],'Process')}
}

