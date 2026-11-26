# PRECHECK ONLY. Never builds, deploys, restarts, migrates or changes data.
[CmdletBinding()]
param()

$ErrorActionPreference = 'Stop'
Set-StrictMode -Version Latest
$expectedPath = 'C:\Users\anadh\Development\indian-ott-tracker'
$expectedProject = 'indian-ott-tracker'
$expectedNetwork = 'indian_ott_network'
$expectedNetworkId = '6196bfb9e1ecb4c48c3c7145446ed63aba34df74fecb82550a2214a415ac7947'
$expectedDatabaseVolume = 'indian-ott-tracker_ott_postgres_data'
$expectedRedisVolume = '15b98648ea4df261b525740a3fdb3f4341c6f97a40a3dad1697f2241ac7c3416'
$expectedRevision = 'f1a4c8d20501'
$checks = [System.Collections.Generic.List[string]]::new()

function Confirm-Safety([bool]$Condition, [string]$Name) {
    if (-not $Condition) { throw "Safety check failed: $Name" }
    $checks.Add($Name)
    Write-Output ("PASS: " + $Name)
}

function Read-Property($Object, [string]$Name) {
    if ($null -eq $Object) { return $null }
    $property = $Object.PSObject.Properties[$Name]
    if ($null -ne $property) { return $property.Value }
    return $null
}

function Invoke-ReadOnlyDocker([string[]]$Arguments, [string]$InputText = '') {
    # Each call below is inspection/config/PING/SELECT-only. Raw inspect/config
    # environment values and database connection errors are never printed.
    if ($InputText) { $output = $InputText | & docker @Arguments 2>&1 }
    else { $output = & docker @Arguments 2>&1 }
    if ($LASTEXITCODE -ne 0) {
        throw ("Read-only Docker check failed: " + $Arguments[0] + "; details withheld to protect credentials")
    }
    return ($output | Out-String).Trim()
}

function Service-Snapshot($Containers) {
    return @($Containers | ForEach-Object {
        $health = Read-Property $_.State 'Health'
        [pscustomobject]@{
            name = $_.Name.TrimStart('/')
            id = $_.Id
            image = $_.Image
            status = $_.State.Status
            health = $(if ($null -ne $health) { $health.Status } else { 'no-healthcheck' })
            restartCount = $_.RestartCount
            startedAt = $_.State.StartedAt
        }
    } | Sort-Object name)
}

try {
    Confirm-Safety ((Get-Location).Path.TrimEnd('\') -ieq $expectedPath) 'Exact canonical working directory'
    $gitRoot = (& git rev-parse --show-toplevel 2>&1 | Out-String).Trim()
    Confirm-Safety ($LASTEXITCODE -eq 0 -and $gitRoot.Replace('/', '\').TrimEnd('\') -ieq $expectedPath) 'Exact Git root'
    $gitSha = (& git rev-parse HEAD 2>&1 | Out-String).Trim()
    Confirm-Safety ($LASTEXITCODE -eq 0 -and $gitSha -match '^[a-f0-9]{40}$') 'Git SHA readable'
    Write-Output "GIT_SHA: $gitSha"

    # Explicit project/directory. Compose config is read-only, secrets unresolved.
    $composeArguments = @('compose', '--project-directory', $expectedPath, '-p', $expectedProject,
        '-f', (Join-Path $expectedPath 'docker-compose.yml'))
    $compose = Invoke-ReadOnlyDocker ($composeArguments + @('config', '--no-interpolate', '--no-env-resolution', '--format', 'json')) | ConvertFrom-Json
    Confirm-Safety ($compose.name -eq $expectedProject -and $compose.name -ne 'project') 'Expected Compose project identity (not project)'
    Confirm-Safety ($compose.services.PSObject.Properties.Name -contains 'api' -and
        $compose.services.PSObject.Properties.Name -contains 'frontend' -and
        $compose.services.PSObject.Properties.Name -contains 'postgres' -and
        $compose.services.PSObject.Properties.Name -contains 'redis') 'Required Compose services present'
    $projects = @(Invoke-ReadOnlyDocker @('compose', 'ls', '--format', 'json') | ConvertFrom-Json)
    Confirm-Safety (@($projects | Where-Object { $_.Name -eq $expectedProject }).Count -eq 1) 'Exactly one active production Compose project'
    $duplicateProjects = @($projects | Where-Object { $_.Name -ne $expectedProject -and $_.Name -like '*ott*' })
    Confirm-Safety ($duplicateProjects.Count -eq 0) 'No duplicate OTT-named active Compose project'

    $runningIds = (Invoke-ReadOnlyDocker @('ps', '-q')) -split '\s+'
    Confirm-Safety ($runningIds.Count -gt 0 -and $runningIds[0] -ne '') 'Docker running-container inventory available'
    $running = @(Invoke-ReadOnlyDocker (@('inspect') + $runningIds) | ConvertFrom-Json)
    $production = @($running | Where-Object { (Read-Property $_.Config.Labels 'com.docker.compose.project') -eq $expectedProject })
    $expectedServices = [ordered]@{
        api = 'indian_ott_api'
        frontend = 'indian-ott-tracker-frontend-1'
        postgres = 'indian_ott_postgres'
        redis = 'indian_ott_redis'
        worker = 'indian-ott-tracker-worker-1'
        beat = 'indian-ott-tracker-beat-1'
        cloudflared = 'indian_ott_cloudflared'
    }
    Confirm-Safety ($production.Count -eq $expectedServices.Count) 'Exactly seven original production services running'
    foreach ($service in $expectedServices.Keys) {
        $instances = @($production | Where-Object { (Read-Property $_.Config.Labels 'com.docker.compose.service') -eq $service })
        Confirm-Safety ($instances.Count -eq 1 -and $instances[0].Name -eq ('/' + $expectedServices[$service])) "Single original $service container"
        $instance = $instances[0]
        $provenance = Read-Property $instance.Config.Labels 'com.docker.compose.project.working_dir'
        Confirm-Safety ([bool]$provenance -and (Test-Path -LiteralPath $provenance)) "$service Compose provenance exists"
        if ($provenance.TrimEnd('\') -ine $expectedPath) {
            $provenanceItem = Get-Item -LiteralPath $provenance -Force
            $targets = @(Read-Property $provenanceItem 'Target')
            Confirm-Safety ($targets.Count -eq 1 -and $targets[0].TrimEnd('\') -ieq $expectedPath) "$service historical directory resolves to canonical junction"
        }
        $health = Read-Property $instance.State 'Health'
        Confirm-Safety ($instance.State.Status -eq 'running' -and
            (($service -eq 'cloudflared' -and $null -eq $health) -or ($null -ne $health -and $health.Status -eq 'healthy'))) "$service health (cloudflared may lack healthcheck)"
        Confirm-Safety ($instance.RestartCount -eq 0) "$service no unexpected restart count"
    }

    # Detect differently named active projects from this repository or another
    # OTT directory as well as duplicate OTT-named projects above.
    $foreignOtt = @($running | Where-Object {
        $project = Read-Property $_.Config.Labels 'com.docker.compose.project'
        $workingDirectory = Read-Property $_.Config.Labels 'com.docker.compose.project.working_dir'
        $project -ne $expectedProject -and ($_.Name -match 'indian[-_]ott|ott[-_]tracker' -or
            ($workingDirectory -and $workingDirectory -match 'indian[-_]ott[-_]tracker'))
    })
    Confirm-Safety ($foreignOtt.Count -eq 0) 'No differently named running OTT stack from another directory'

    $network = @(Invoke-ReadOnlyDocker @('network', 'inspect', $expectedNetwork) | ConvertFrom-Json)[0]
    Confirm-Safety ($network.Id -eq $expectedNetworkId) 'Original production network ID'
    $networkInventory = Invoke-ReadOnlyDocker @('network', 'ls', '--format', '{{json .}}')
    $networks = @($networkInventory -split '\r?\n' | ForEach-Object { $_ | ConvertFrom-Json })
    $conflictingNetworks = @($networks | Where-Object { $_.Name -ne $expectedNetwork -and $_.Name -match 'indian[-_]ott|ott[-_]tracker' })
    Confirm-Safety ($conflictingNetworks.Count -eq 0) 'No conflicting OTT network names'
    $members = @($running | Where-Object { $null -ne (Read-Property $_.NetworkSettings.Networks $expectedNetwork) })
    Confirm-Safety (@($network.Containers.PSObject.Properties).Count -eq $members.Count) 'All production network endpoints accounted for'
    $reservedAliases = @($expectedServices.Keys) + @($expectedServices.Values)
    foreach ($service in $expectedServices.Keys) {
        $original = @($production | Where-Object { $_.Name -eq ('/' + $expectedServices[$service]) })[0]
        $connection = Read-Property $original.NetworkSettings.Networks $expectedNetwork
        Confirm-Safety ($null -ne $connection -and $connection.NetworkID -eq $expectedNetworkId) "$service attached to original network"
        $holders = @($members | Where-Object {
            $memberConnection = Read-Property $_.NetworkSettings.Networks $expectedNetwork
            @($memberConnection.Aliases) -contains $service
        })
        Confirm-Safety ($holders.Count -eq 1 -and $holders[0].Id -eq $original.Id) "Unique $service network alias"
        $nameHolders = @($members | Where-Object {
            $memberConnection = Read-Property $_.NetworkSettings.Networks $expectedNetwork
            @($memberConnection.Aliases) -contains $expectedServices[$service]
        })
        Confirm-Safety ($nameHolders.Count -eq 1 -and $nameHolders[0].Id -eq $original.Id) "Unique $service container-name alias"
    }
    foreach ($member in $members) {
        if ($production.Id -contains $member.Id) { continue }
        $memberConnection = Read-Property $member.NetworkSettings.Networks $expectedNetwork
        $collisions = @($memberConnection.Aliases | Where-Object { $reservedAliases -contains $_ })
        Confirm-Safety ($collisions.Count -eq 0) "No reserved alias collision: $($member.Name)"
        Write-Output "NETWORK_NON_OTT_MEMBER: $($member.Name)"
    }

    $expectedImages = @{
        api = 'sha256:d15aad0d72dc1e184d774dcb92dbf02df87b0f0e1e7bd5320fa98be2242d0142'
        frontend = 'sha256:91595a9467e80f961787a88a6be963a2da58ab1110288175da18644ebc48b8b1'
        postgres = 'sha256:33f923b05f64ca54ac4401c01126a6b92afe839a0aa0a52bc5aeb5cc958e5f20'
        redis = 'sha256:e7723ff73d963f5cc6d9c4643ea3d989527a402a319239054e9472a7fb9219a2'
    }
    foreach ($service in $expectedImages.Keys) {
        $instance = @($production | Where-Object { $_.Name -eq ('/' + $expectedServices[$service]) })[0]
        Confirm-Safety ($instance.Image -eq $expectedImages[$service]) "$service image matches reviewed production baseline"
    }
    $postgres = @($production | Where-Object { $_.Name -eq '/indian_ott_postgres' })[0]
    $redis = @($production | Where-Object { $_.Name -eq '/indian_ott_redis' })[0]
    $databaseMounts = @($postgres.Mounts | Where-Object { $_.Destination -eq '/var/lib/postgresql/data' })
    Confirm-Safety ($databaseMounts.Count -eq 1 -and $databaseMounts[0].Type -eq 'volume' -and
        $databaseMounts[0].Name -eq $expectedDatabaseVolume -and $databaseMounts[0].RW) 'Original PostgreSQL data volume attached'
    $databaseVolume = @(Invoke-ReadOnlyDocker @('volume', 'inspect', $expectedDatabaseVolume) | ConvertFrom-Json)[0]
    Confirm-Safety ($databaseVolume.Name -eq $expectedDatabaseVolume -and $databaseVolume.Driver -eq 'local' -and
        (Read-Property $databaseVolume.Labels 'com.docker.compose.project') -eq $expectedProject) 'PostgreSQL volume identity and owner'
    $redisMounts = @($redis.Mounts | Where-Object { $_.Destination -eq '/data' })
    Confirm-Safety ($redisMounts.Count -eq 1 -and $redisMounts[0].Type -eq 'volume' -and
        $redisMounts[0].Name -eq $expectedRedisVolume) 'Original Redis data volume attached'
    $ping = Invoke-ReadOnlyDocker @('exec', 'indian_ott_redis', 'redis-cli', 'ping')
    Confirm-Safety ($ping -eq 'PONG') 'Original Redis responds to read-only PING'

    # Actual API database, SELECT-only transaction; no ORM writes/create_all.
    $databaseProbe = @'
import json
from urllib.parse import urlparse
from sqlalchemy import text
from app.database.connection import SessionLocal
from app.config.settings import settings
redis_endpoint = urlparse(settings.REDIS_URL)
with SessionLocal() as db:
    db.execute(text("SET TRANSACTION READ ONLY"))
    db.execute(text("SET LOCAL statement_timeout = '10s'"))
    identity = dict(db.execute(text("SELECT current_database() AS database, inet_server_addr()::text AS server, inet_server_port() AS port")).mappings().one())
    tables = set(db.execute(text("SELECT tablename FROM pg_tables WHERE schemaname = current_schema()")).scalars())
    names = ['movies', 'users', 'game_scores', 'multiplayer_matches', 'support_contributions', 'movie_requests']
    counts = {name: db.execute(text('SELECT count(*) FROM ' + name)).scalar() for name in names if name in tables}
    revisions = list(db.execute(text('SELECT version_num FROM alembic_version')).scalars())
    print(json.dumps({'identity': identity, 'counts': counts, 'revisions': revisions,
        'redis_endpoint': {'scheme': redis_endpoint.scheme, 'host': redis_endpoint.hostname, 'port': redis_endpoint.port or 6379, 'database': redis_endpoint.path.strip('/') or '0'},
        'reader_tables': sorted(name for name in tables if name.startswith('reader_')),
        'chess_tables': sorted(name for name in tables if name.startswith('chess_'))}))
    db.rollback()
'@
    $database = Invoke-ReadOnlyDocker @('exec', '-i', 'indian_ott_api', 'python', '-') $databaseProbe | ConvertFrom-Json
    $postgresConnection = Read-Property $postgres.NetworkSettings.Networks $expectedNetwork
    Confirm-Safety ($database.identity.database -eq 'ott_tracker' -and
        $database.identity.server.Split('/')[0] -eq $postgresConnection.IPAddress -and
        $database.identity.port -eq 5432) 'API uses original PostgreSQL database and endpoint'
    Confirm-Safety ($database.revisions.Count -eq 1 -and $database.revisions[0] -eq $expectedRevision) 'Actual production Alembic revision f1a4c8d20501'
    $redisConnection = Read-Property $redis.NetworkSettings.Networks $expectedNetwork
    Confirm-Safety ($database.redis_endpoint.scheme -in @('redis', 'rediss') -and
        $database.redis_endpoint.host -in @('redis', 'indian_ott_redis', $redisConnection.IPAddress) -and
        $database.redis_endpoint.port -eq 6379 -and $database.redis_endpoint.database -eq '0') 'API uses original Redis endpoint/database'
    foreach ($table in @('movies', 'users', 'game_scores', 'multiplayer_matches', 'support_contributions', 'movie_requests')) {
        $count = Read-Property $database.counts $table
        Confirm-Safety ($null -ne $count -and $count -ge 0) "Expected existing $table table/count"
    }
    Confirm-Safety ($database.counts.movies -gt 0 -and $database.counts.users -gt 0) 'Existing movie/user data is nonempty (no empty/reset database)'
    Confirm-Safety ($database.reader_tables.Count -eq 0 -and $database.chess_tables.Count -eq 0) 'No unexpected Reader or pre-existing Chess tables before release'
    Write-Output ('DATABASE_READ_ONLY_RESULT: ' + ($database | ConvertTo-Json -Depth 5 -Compress))
    Write-Output "POSTGRESQL_VOLUME: $expectedDatabaseVolume"
    Write-Output "REDIS_VOLUME: $expectedRedisVolume"
    Write-Output "NETWORK_ID: $expectedNetworkId"
    Write-Output ('CONTAINERS: ' + ((Service-Snapshot $production) | ConvertTo-Json -Depth 4 -Compress))

    # Catch concurrent replacement/restarts. Bounded observation, not a lock.
    $after = @(Invoke-ReadOnlyDocker (@('inspect') + @($expectedServices.Values)) | ConvertFrom-Json)
    $beforeSnapshot = (Service-Snapshot $production) | ConvertTo-Json -Depth 4 -Compress
    $afterSnapshot = (Service-Snapshot $after) | ConvertTo-Json -Depth 4 -Compress
    Confirm-Safety ($beforeSnapshot -ceq $afterSnapshot) 'No production identity/health/restart drift during precheck'
    Write-Output "CHECKS_PASSED: $($checks.Count)"
    Write-Output 'PRECHECK_ONLY: YES'
    Write-Output 'AUTOMATIC_REBUILD_REMOVED: YES'
    Write-Output 'AUTOMATIC_RESTART_REMOVED: YES'
    Write-Output 'AUTOMATIC_MIGRATION_REMOVED: YES'
    Write-Output 'PRODUCTION_PRECHECK: PASS'
    Write-Output 'PRODUCTION_MODIFIED: NO'
    Write-Output 'TOPOLOGY_SAFE_TO_RESUME_RELEASE_PREPARATION: YES'
    Write-Output 'DEPLOYMENT_EXECUTED: NO'
    exit 0
}
catch {
    $failureMessage = $_.Exception.Message
    if ($failureMessage -notmatch '^(Safety check failed:|Read-only Docker check failed:)') {
        $failureMessage = 'Precheck execution failed (' + $_.Exception.GetType().Name + '); raw details withheld to protect credentials'
    }
    Write-Output ('STOP: ' + $failureMessage)
    Write-Output "CHECKS_PASSED_BEFORE_STOP: $($checks.Count)"
    Write-Output 'PRECHECK_ONLY: YES'
    Write-Output 'PRODUCTION_PRECHECK: FAIL'
    Write-Output 'PRODUCTION_MODIFIED: NO'
    Write-Output 'DEPLOYMENT_EXECUTED: NO'
    exit 1
}
