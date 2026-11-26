param([ValidateSet('Baseline','Release')] [string]$Phase='Baseline')
$ErrorActionPreference='Stop'
$taskRoot='C:/Users/anadh/Development/indian-ott-tracker'
$taskBaseline=Join-Path $taskRoot 'tmp/request-movie-release-20261005/stage-frontend'
$taskStage=Join-Path $taskRoot 'tmp/games-classic-release-20261006/stage-frontend'
if($Phase -eq 'Baseline') {
  if(Test-Path -LiteralPath $taskStage){throw 'Stage exists; inspect instead of overwriting'}
  New-Item -ItemType Directory -Path $taskStage | Out-Null
  Get-ChildItem -LiteralPath $taskBaseline -Force | Where-Object {$_.Name -notin @('node_modules','dist')} | ForEach-Object {Copy-Item -LiteralPath $_.FullName -Destination $taskStage -Recurse}
  New-Item -ItemType Junction -Path (Join-Path $taskStage 'node_modules') -Target (Join-Path $taskRoot 'frontend/node_modules') | Out-Null
} else {
  $taskFiles=@('cardEvents.js','cardEvents.test.js','cardIdentity.js','CardJourney.jsx','CardJourney.test.jsx','CardTable.jsx','FiveLines.jsx','game-stage.css','GameStage.jsx','GameStage.test.jsx','GameVisuals.jsx','kinetic-table.css','multiplayer.test.jsx','PropertyEmpire.jsx','RoomGame.jsx','table-motion.css','table-polish.css','TableArtwork.jsx','TableArtwork.test.jsx','TableMotion.jsx','TableMotion.test.jsx','useHandMotion.js','useHandMotion.test.jsx','classic-table.css')
  # Existing test-only normalisation: accessible names trim leading whitespace.
  $taskFiles+='CineGuess.test.jsx'
  foreach($taskFile in $taskFiles){Copy-Item -LiteralPath (Join-Path $taskRoot "frontend/src/games/$taskFile") -Destination (Join-Path $taskStage "src/games/$taskFile")}
  foreach($taskFile in Get-ChildItem -LiteralPath (Join-Path $taskBaseline 'src') -File -Recurse) {
    $taskRelative=[IO.Path]::GetRelativePath((Join-Path $taskBaseline 'src'),$taskFile.FullName)
    if($taskRelative.StartsWith('games\') -or $taskRelative.StartsWith('games/')){continue}
    if((Get-FileHash -LiteralPath $taskFile.FullName).Hash -ne (Get-FileHash -LiteralPath (Join-Path $taskStage "src/$taskRelative")).Hash){throw "Unrelated source drift: $taskRelative"}
  }
}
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
    if($Phase -eq 'Release'){& npm test; if($LASTEXITCODE -ne 0){throw 'Isolated release tests failed'}}
    & npm run build
    if($LASTEXITCODE -ne 0){throw 'Isolated build failed'}
    $taskHtml=Get-Content -LiteralPath 'dist/index.html' -Raw
    if($taskHtml -notmatch '/assets/(index-[^"\s]+\.js)'){throw 'Entry missing'}
    $taskEntry=$Matches[1]
    if($Phase -eq 'Baseline' -and $taskEntry -ne 'index-DFdpZ6k3.js'){throw "Live baseline reproduction failed: $taskEntry"}
    Write-Output "PASS: $Phase entry $taskEntry; non-Games source retained."
  } finally {Pop-Location}
} finally {foreach($taskKey in $taskKeys){[Environment]::SetEnvironmentVariable($taskKey,$taskOld[$taskKey],'Process')}}
