<#
.SYNOPSIS
    Registers the 6-hour OTTTracker Pinterest Catalogue Export task in Windows Task Scheduler.
.DESCRIPTION
    Creates a recurring Windows Scheduled Task that executes export_scheduler.py every 6 hours
    aligned with UTC schedule intervals (00:00, 06:00, 12:00, 18:00 UTC).
    Zero database mutation, atomic manifest writing, read-only guarantees.
#>

[CmdletBinding()]
param(
    [string]$TaskName = "OTTTracker_Pinterest_Catalogue_Export",
    [string]$ProjectRoot = "C:\Users\anadh\Development\indian-ott-tracker-worktree",
    [string]$PythonExe = "python.exe",
    [int]$IntervalHours = 6
)

$ErrorActionPreference = "Stop"

Write-Host "=== OTTTracker Pinterest Catalogue Exporter Task Setup ===" -ForegroundColor Cyan
Write-Host "Task Name:     $TaskName"
Write-Host "Project Root:  $ProjectRoot"
Write-Host "Interval:      Every $IntervalHours hours"

# 1. Validate paths
$ScriptRel = "app\mock_pinterest\export_scheduler.py"
$FullScriptPath = Join-Path $ProjectRoot $ScriptRel

if (-not (Test-Path $FullScriptPath)) {
    Write-Error "Catalogue exporter script not found at: $FullScriptPath"
    exit 1
}

$LogDirectory = Join-Path $ProjectRoot "media\mock_pinterest\logs"
if (-not (Test-Path $LogDirectory)) {
    New-Item -ItemType Directory -Path $LogDirectory -Force | Out-Null
    Write-Host "Created log directory: $LogDirectory"
}
$LogFile = Join-Path $LogDirectory "catalogue_export_task.log"

# 2. Define Task Action
$Action = New-ScheduledTaskAction `
    -Execute "cmd.exe" `
    -Argument "/c `"`"$PythonExe`" -u `"$FullScriptPath`" >> `"$LogFile`" 2>&1`"" `
    -WorkingDirectory $ProjectRoot

# 3. Define Recurring 6-Hour Trigger
$Trigger = New-ScheduledTaskTrigger `
    -Once `
    -At "00:00" `
    -RepetitionInterval (New-TimeSpan -Hours $IntervalHours) `
    -RepetitionDuration (New-TimeSpan -Days 3650)

# 4. Settings
$Settings = New-ScheduledTaskSettingsSet `
    -AllowStartIfOnBatteries `
    -DontStopIfGoingOnBatteries `
    -StartWhenAvailable `
    -ExecutionTimeLimit (New-TimeSpan -Minutes 15) `
    -RestartCount 3 `
    -RestartInterval (New-TimeSpan -Minutes 5)

# 5. Idempotent Registration
try {
    Unregister-ScheduledTask -TaskName $TaskName -Confirm:$false -ErrorAction SilentlyContinue
    Register-ScheduledTask `
        -TaskName $TaskName `
        -Action $Action `
        -Trigger $Trigger `
        -Settings $Settings `
        -Description "OTTTracker Pinterest Catalogue Read-Only Exporter (Every $IntervalHours hours)" | Out-Null

    Write-Host "Successfully registered task '$TaskName'." -ForegroundColor Green
    Get-ScheduledTask -TaskName $TaskName | Get-ScheduledTaskInfo
}
catch {
    Write-Error "Failed to register scheduled task: $_"
    exit 1
}

