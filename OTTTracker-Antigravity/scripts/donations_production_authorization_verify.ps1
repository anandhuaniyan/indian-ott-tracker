# Manual remaining API checks. Uses an existing normal account; never creates accounts.
# Password is entered locally, never printed or saved. No deployment operations.
$ErrorActionPreference = 'Stop'
$verificationOrigin = 'https://otttracker.in'
$verificationRecordFile = Join-Path $PSScriptRoot '../tmp/donation-production-test-record-private.json'
$verificationRecord = @(Get-Content -LiteralPath $verificationRecordFile -Raw | ConvertFrom-Json)
if ($verificationRecord.Count -ne 1) { throw 'The private record of the deleted test transaction is required.' }
$verificationTargetId = [int]$verificationRecord[0].user_id
$verificationTransactionId = [string]$verificationRecord[0].public_id
$verificationEmail = Read-Host 'Existing normal-user email'
$verificationPassword = Read-Host 'Existing normal-user password' -AsSecureString
$verificationCredential = [System.Net.NetworkCredential]::new('', $verificationPassword)
$verificationSession = [Microsoft.PowerShell.Commands.WebRequestSession]::new()
$verificationLoginBody = @{ email=$verificationEmail; password=$verificationCredential.Password } | ConvertTo-Json -Compress
try {
    $verificationLogin = Invoke-WebRequest -Uri "$verificationOrigin/api/v1/auth/login" -Method Post -WebSession $verificationSession -ContentType 'application/json' -Body $verificationLoginBody -Headers @{Origin=$verificationOrigin} -SkipHttpErrorCheck
    if ($verificationLogin.StatusCode -ne 200) { throw 'Normal-user login failed; no authorization probes were sent.' }
} finally {
    $verificationLoginBody = $null
    $verificationCredential = $null
    $verificationPassword.Dispose()
}
$verificationIdentity = Invoke-RestMethod -Uri "$verificationOrigin/api/v1/auth/me" -WebSession $verificationSession
if ($verificationIdentity.role -ne 'USER') { throw 'An existing normal USER account is required; no probes were sent.' }
Write-Host 'NORMAL USER ROLE CONFIRMED: YES'
$verificationHistory = Invoke-RestMethod -Uri "$verificationOrigin/api/v1/support/donations/me" -WebSession $verificationSession
$verificationAlternate = Invoke-RestMethod -Uri "$verificationOrigin/api/v1/support/donations/me?user_id=$verificationTargetId" -WebSession $verificationSession
$verificationIsolation = ($verificationHistory | ConvertTo-Json -Depth 12 -Compress) -eq ($verificationAlternate | ConvertTo-Json -Depth 12 -Compress)
$verificationResults = @()
$verificationDate = [TimeZoneInfo]::ConvertTimeBySystemTimeZoneId([DateTimeOffset]::Now, 'Singapore Standard Time').ToString('yyyy-MM-dd')
$verificationCreateBody = @{amount='0.01';currency='SGD';payment_date="${verificationDate}T00:00:00+08:00";payment_method='PayNow';status='CONFIRMED';reference='PRODUCTION-DONATION-WORKFLOW-20261003-ADMIN-001';admin_note='PRODUCTION DONATION WORKFLOW TEST - DELETE AFTER VERIFICATION'} | ConvertTo-Json -Compress
$verificationProbes = @(
    @{Name='Admin listing';Method='Get';Path='/api/v1/admin/support/contributions';Body=$null;Expected=403},
    @{Name='Create denied';Method='Post';Path="/api/v1/admin/support/users/$verificationTargetId/contributions";Body=$verificationCreateBody;Expected=403},
    @{Name='Edit denied (deleted test ID only)';Method='Patch';Path="/api/v1/admin/support/contributions/$verificationTransactionId";Body='{"amount":"0.01"}';Expected=403},
    @{Name='Delete denied (deleted test ID only)';Method='Delete';Path="/api/v1/admin/support/contributions/$verificationTransactionId";Body=$null;Expected=403},
    @{Name='Other-user history route absent';Method='Get';Path="/api/v1/support/donations/$verificationTargetId";Body=$null;Expected=404}
)
foreach ($verificationProbe in $verificationProbes) {
    $verificationArguments = @{Uri=$verificationOrigin+$verificationProbe.Path;Method=$verificationProbe.Method;WebSession=$verificationSession;Headers=@{Origin=$verificationOrigin};SkipHttpErrorCheck=$true}
    if ($verificationProbe.Body) { $verificationArguments.ContentType='application/json'; $verificationArguments.Body=$verificationProbe.Body }
    $verificationResponse = Invoke-WebRequest @verificationArguments
    $verificationResults += [pscustomobject]@{Check=$verificationProbe.Name;HTTP=$verificationResponse.StatusCode;Passed=$verificationResponse.StatusCode -eq $verificationProbe.Expected}
    Write-Host ($verificationProbe.Name + ': HTTP ' + $verificationResponse.StatusCode)
    if ($verificationProbe.Method -eq 'Post' -and $verificationResponse.StatusCode -ge 200 -and $verificationResponse.StatusCode -lt 300) {
        $verificationResponse.Content | Set-Content -LiteralPath (Join-Path $PSScriptRoot '../tmp/donation-authorization-unexpected-record-private.json')
        throw 'Unexpected donation creation: STOP. Admin must delete only the marked S$0.01 test record. Private response saved under tmp; genuine donations were not targeted.'
    }
    if ($verificationProbe.Path.StartsWith('/api/v1/admin/') -and $verificationResponse.StatusCode -ge 200 -and $verificationResponse.StatusCode -lt 300) {
        throw 'Unauthorized admin operation succeeded: STOP. No additional probes will be sent.'
    }
    if ($verificationResponse.StatusCode -ne $verificationProbe.Expected) { throw 'Unexpected authorization result: STOP. Release gate failed.' }
}
$verificationResults += [pscustomobject]@{Check='Another user ID cannot change own history';HTTP=200;Passed=$verificationIsolation}
$verificationResults += [pscustomobject]@{Check='Own donation history accessible';HTTP=200;Passed=$true}
$verificationResults | Format-Table -AutoSize
@{normal_user_role_confirmed=$true;results=$verificationResults} | ConvertTo-Json -Depth 8 | Set-Content -LiteralPath (Join-Path $PSScriptRoot '../tmp/donation-production-authorization-results.json')
if (-not $verificationIsolation) { throw 'History isolation failed: STOP. Release gate failed.' }
# Session remains in memory only until this process exits. No tokens/credentials are output.
