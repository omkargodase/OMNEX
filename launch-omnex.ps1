[CmdletBinding()]
param(
    [switch]$SelfTest
)

$ErrorActionPreference = 'Stop'
$ProjectDirectory = Split-Path -Parent $MyInvocation.MyCommand.Path
$DashboardUrl = 'http://localhost:3000/'
$ApiHealthUrl = 'http://localhost:8000/health'
$FrontendHealthUrl = 'http://localhost:3000/api/health'
$ComposeBase = @('compose', '--project-directory', $ProjectDirectory)

function Get-DockerCli {
    $fromPath = Get-Command docker -ErrorAction SilentlyContinue
    if ($fromPath) { return $fromPath.Source }

    $candidates = @(
        (Join-Path $env:LOCALAPPDATA 'Programs\DockerDesktop\resources\bin\docker.exe'),
        (Join-Path $env:ProgramFiles 'Docker\Docker\resources\bin\docker.exe'),
        (Join-Path ${env:ProgramFiles(x86)} 'Docker\Docker\resources\bin\docker.exe')
    ) | Where-Object { $_ -and (Test-Path -LiteralPath $_ -PathType Leaf) }

    if ($candidates) { return [string]($candidates | Select-Object -First 1) }
    throw 'Docker CLI was not found. Install or repair Docker Desktop, then try again.'
}

function Get-DockerDesktopExecutable {
    $candidates = @(
        (Join-Path $env:ProgramFiles 'Docker\Docker\Docker Desktop.exe'),
        (Join-Path $env:LOCALAPPDATA 'Programs\DockerDesktop\Docker Desktop.exe')
    ) | Where-Object { $_ -and (Test-Path -LiteralPath $_ -PathType Leaf) }

    if ($candidates) { return [string]($candidates | Select-Object -First 1) }
    throw 'Docker Desktop was not found in its standard installation locations.'
}

function Invoke-DockerCli {
    param([Parameter(Mandatory = $true)][string[]]$Arguments)

    $previousErrorActionPreference = $ErrorActionPreference
    $ErrorActionPreference = 'Continue'
    try {
        $output = @(& $script:DockerExe @Arguments 2>&1)
        $exitCode = $LASTEXITCODE
    } finally {
        $ErrorActionPreference = $previousErrorActionPreference
    }
    $text = ($output | ForEach-Object { "$_" }) -join "`n"
    return [pscustomobject]@{ ExitCode = $exitCode; Output = $text }
}

function Invoke-Compose {
    param([Parameter(Mandatory = $true)][string[]]$Arguments)
    return Invoke-DockerCli -Arguments ($script:ComposeBase + $Arguments)
}

function Get-MigrationHeads {
    $versionsDirectory = Join-Path $script:ProjectDirectory 'apps\api\alembic\versions'
    $files = @(Get-ChildItem -LiteralPath $versionsDirectory -Filter '*.py' -File)
    if (-not $files) { throw "No Alembic revision files were found in $versionsDirectory" }

    $revisions = New-Object 'System.Collections.Generic.HashSet[string]'
    $parents = New-Object 'System.Collections.Generic.HashSet[string]'
    foreach ($file in $files) {
        $source = Get-Content -LiteralPath $file.FullName -Raw
        $revisionMatch = [regex]::Match($source, '(?m)^revision\s*:\s*str\s*=\s*["'']([^"'']+)["'']')
        $parentMatch = [regex]::Match($source, '(?m)^down_revision\s*:[^=]+?=\s*(?:["'']([^"'']+)["'']|None)')
        if (-not $revisionMatch.Success -or -not $parentMatch.Success) {
            throw "Could not safely read Alembic revision metadata from $($file.Name). Refusing to guess whether migrations are current."
        }
        [void]$revisions.Add($revisionMatch.Groups[1].Value)
        if ($parentMatch.Groups[1].Success) { [void]$parents.Add($parentMatch.Groups[1].Value) }
    }

    $heads = @($revisions | Where-Object { -not $parents.Contains($_) } | Sort-Object)
    if (-not $heads) { throw 'Could not determine an Alembic head from the checked-in migration files.' }
    return $heads
}

function Test-HealthResponse {
    param([Parameter(Mandatory = $true)][string]$Uri)
    try {
        $response = Invoke-RestMethod -Uri $Uri -TimeoutSec 5
        return ($response.status -eq 'ok' -and
            $response.backend -eq 'CONNECTED' -and
            $response.database -eq 'CONNECTED')
    } catch {
        return $false
    }
}

function Show-StartupError {
    param([Parameter(Mandatory = $true)][string]$Message)
    Write-Host "`nOMNEX could not start: $Message" -ForegroundColor Red
    try {
        Add-Type -AssemblyName System.Windows.Forms
        [void][System.Windows.Forms.MessageBox]::Show(
            "OMNEX could not start.`r`n`r`n$Message`r`n`r`nSee the launcher window for details.",
            'OMNEX startup error',
            [System.Windows.Forms.MessageBoxButtons]::OK,
            [System.Windows.Forms.MessageBoxIcon]::Error
        )
    } catch {
        # The console still contains the full error if Windows Forms is unavailable.
    }
}

try {
    if (-not (Test-Path -LiteralPath (Join-Path $ProjectDirectory 'docker-compose.yml') -PathType Leaf)) {
        throw "docker-compose.yml was not found in the launcher directory: $ProjectDirectory"
    }

    $script:DockerExe = Get-DockerCli
    $desktopExe = Get-DockerDesktopExecutable

    if ($SelfTest) {
        $heads = @(Get-MigrationHeads)
        if ($heads.Count -ne 1) { throw "Expected the approved single Alembic head; found $($heads -join ', ')." }
        $dockerVersion = Invoke-DockerCli -Arguments @('--version')
        if ($dockerVersion.ExitCode -ne 0) { throw "Docker CLI self-check failed. $($dockerVersion.Output)" }
        "Launcher self-test passed. $($dockerVersion.Output.Trim()); migration head: $($heads[0]); project: $ProjectDirectory"
        exit 0
    }

    $envFile = Join-Path $ProjectDirectory '.env'
    if (-not (Test-Path -LiteralPath $envFile -PathType Leaf)) {
        throw "The local .env file is missing. Create it from .env.example and set local development values; the launcher will not create or overwrite it."
    }

    $engineCheck = Invoke-DockerCli -Arguments @('info', '--format', '{{.ServerVersion}}')
    if ($engineCheck.ExitCode -ne 0) {
        $runningDesktop = Get-Process -Name 'Docker Desktop' -ErrorAction SilentlyContinue
        if (-not $runningDesktop) {
            Write-Host 'Starting Docker Desktop...' -ForegroundColor Cyan
            Start-Process -FilePath $desktopExe | Out-Null
        } else {
            Write-Host 'Docker Desktop is open; waiting for its engine...' -ForegroundColor Cyan
        }

        $engineReady = $false
        for ($attempt = 1; $attempt -le 90; $attempt++) {
            Start-Sleep -Seconds 2
            $engineCheck = Invoke-DockerCli -Arguments @('info', '--format', '{{.ServerVersion}}')
            if ($engineCheck.ExitCode -eq 0) { $engineReady = $true; break }
            if (($attempt % 10) -eq 0) { Write-Host 'Still waiting for Docker Desktop...' -ForegroundColor DarkCyan }
        }
        if (-not $engineReady) {
            $detail = ($engineCheck.Output -split "`n" | Select-Object -Last 1).Trim()
            throw "Docker engine did not become ready within 3 minutes. $detail"
        }
    }

    Write-Host 'Checking the local Compose configuration...' -ForegroundColor Cyan
    $configCheck = Invoke-Compose -Arguments @('config', '--quiet')
    if ($configCheck.ExitCode -ne 0) { throw "Compose configuration check failed. $($configCheck.Output)" }

    Write-Host 'Starting or reusing the OMNEX PostgreSQL service...' -ForegroundColor Cyan
    $dbStart = Invoke-Compose -Arguments @('up', '-d', '--no-recreate', 'postgres')
    if ($dbStart.ExitCode -ne 0) { throw "PostgreSQL service could not start. $($dbStart.Output)" }

    $databaseReady = $false
    for ($attempt = 1; $attempt -le 60; $attempt++) {
        $dbCheck = Invoke-Compose -Arguments @('exec', '-T', 'postgres', 'pg_isready', '-U', 'postgres', '-d', 'omnex')
        if ($dbCheck.ExitCode -eq 0) { $databaseReady = $true; break }
        Start-Sleep -Seconds 2
    }
    if (-not $databaseReady) { throw 'PostgreSQL did not become ready within 2 minutes. Check Docker Desktop and the postgres service logs.' }

    $migrationHeads = @(Get-MigrationHeads)
    $revisionQuery = "SELECT version_num FROM alembic_version ORDER BY version_num;"
    $revisionResult = Invoke-Compose -Arguments @('exec', '-T', 'postgres', 'psql', '-U', 'postgres', '-d', 'omnex', '-Atqc', $revisionQuery)
    $currentRevisions = @()
    if ($revisionResult.ExitCode -eq 0) {
        $currentRevisions = @($revisionResult.Output -split "`r?`n" | ForEach-Object { $_.Trim() } | Where-Object { $_ })
    }

    if ($currentRevisions.Count -gt 0) {
        $revisionFiles = @(Get-ChildItem -LiteralPath (Join-Path $ProjectDirectory 'apps\api\alembic\versions') -Filter '*.py' -File)
        $knownRevisions = @()
        foreach ($file in $revisionFiles) {
            $source = Get-Content -LiteralPath $file.FullName -Raw
            $match = [regex]::Match($source, '(?m)^revision\s*:\s*str\s*=\s*["'']([^"'']+)["'']')
            if (-not $match.Success) { throw "Could not safely read the revision identifier from $($file.Name). Refusing to run migrations." }
            $knownRevisions += $match.Groups[1].Value
        }
        $unknownRevisions = @($currentRevisions | Where-Object { $_ -notin $knownRevisions })
        if ($unknownRevisions) {
            throw "The database contains Alembic revision(s) unknown to this project ($($unknownRevisions -join ', ')). No migration was run; review migration history before continuing."
        }
    }

    $migrationNeeded = ($revisionResult.ExitCode -ne 0) -or
        (($currentRevisions -join ',') -ne ($migrationHeads -join ','))

    if ($migrationNeeded) {
        Write-Host 'Applying required Alembic migrations...' -ForegroundColor Cyan
        $migration = Invoke-Compose -Arguments @('run', '--build', '--rm', '--no-deps', 'migrate', 'alembic', 'upgrade', 'head')
        if ($migration.ExitCode -ne 0) { throw "Required database migration failed. No database was reset. $($migration.Output)" }
    } else {
        Write-Host 'Database schema is already at the checked-in Alembic head; skipping migrations.' -ForegroundColor Green
    }

    Write-Host 'Starting or reusing the OMNEX API and frontend...' -ForegroundColor Cyan
    $appStart = Invoke-Compose -Arguments @('up', '-d', '--no-deps', 'api', 'web')
    if ($appStart.ExitCode -ne 0) { throw "The API or frontend service could not start. $($appStart.Output)" }

    Write-Host 'Waiting for the API, database check, and frontend health route...' -ForegroundColor Cyan
    $servicesReady = $false
    for ($attempt = 1; $attempt -le 60; $attempt++) {
        $apiReady = Test-HealthResponse -Uri $ApiHealthUrl
        $webReady = Test-HealthResponse -Uri $FrontendHealthUrl
        if ($apiReady -and $webReady) {
            try {
                $page = Invoke-WebRequest -Uri $DashboardUrl -TimeoutSec 5 -UseBasicParsing
                if ([int]$page.StatusCode -eq 200) { $servicesReady = $true; break }
            } catch { }
        }
        Start-Sleep -Seconds 2
    }
    if (-not $servicesReady) { throw 'Frontend and backend did not become healthy within 2 minutes. Check the api and web service logs.' }

    Start-Process $DashboardUrl
    Write-Host "OMNEX is ready at $DashboardUrl" -ForegroundColor Green
} catch {
    Show-StartupError -Message $_.Exception.Message
    exit 1
}
