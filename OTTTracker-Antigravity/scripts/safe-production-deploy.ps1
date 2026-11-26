Continue = "Stop"

# 1. Verify exact repository path
 = "C:\Users\YOUR_USER\Development\indian-ott-tracker"
 = (Get-Location).Path
if ( -ne ) {
    Write-Error "Deployment aborted: Must run from $expectedPath (Current: $currentPath)"
    exit 1
}

# 2. Verify expected Compose project name
if ((docker compose config --quiet 2>&1) -match "name: project") {
    Write-Error "Deployment aborted: Incorrect compose project name 'project'"
    exit 1
}

# 3. Verify no duplicate stack exists
 = docker compose ls --format json | ConvertFrom-Json
 =  | Where-Object { $_.Name -ne "indian-ott-tracker" -and $_.Name -like "*ott*" }
if () {
    Write-Error "Deployment aborted: Duplicate OTT stack found running"
    exit 1
}

Write-Host "All safety checks passed. Proceeding with targeted deployment..." -ForegroundColor Green
docker compose up -d --build --no-deps api frontend worker beat
