$taskName = "OTTTracker_Instagram_Automation_Worker"

$action = New-ScheduledTaskAction `
    -Execute "C:\Users\anadh\Development\Omnivideo\.venv-comfy\Scripts\python.exe" `
    -Argument "-u scripts/instagram_worker.py --daemon" `
    -WorkingDirectory "C:\Users\anadh\Development\indian-ott-tracker-worktree"

$triggerLogon = New-ScheduledTaskTrigger -AtLogOn -User $env:USERNAME
$triggerDaily = New-ScheduledTaskTrigger -Daily -At "00:05"
$triggerDaily.Repetition.Interval = "PT2H"
$triggerDaily.Repetition.Duration = "P1D"

$settings = New-ScheduledTaskSettingsSet `
    -AllowStartIfOnBatteries `
    -DontStopIfGoingOnBatteries `
    -StartWhenAvailable `
    -MultipleInstances IgnoreNew `
    -ExecutionTimeLimit (New-TimeSpan -Seconds 0) `
    -RestartCount 3 `
    -RestartInterval (New-TimeSpan -Minutes 5)

$principal = New-ScheduledTaskPrincipal -UserId $env:USERNAME -LogonType Interactive

Register-ScheduledTask `
    -TaskName $taskName `
    -Action $action `
    -Trigger @($triggerLogon, $triggerDaily) `
    -Settings $settings `
    -Principal $principal `
    -Description "OTTTracker Instagram Autonomous Background Publishing Worker" `
    -Force

Write-Host "Task registered successfully."
