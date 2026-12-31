# Copyright 2026 OLO Labs
# SPDX-License-Identifier: Apache-2.0
<#
.SYNOPSIS
Start a local OLO page-testing installation using Docker, without a checkout.
.EXAMPLE
powershell -NoProfile -ExecutionPolicy Bypass -File .\start-olo-tester.ps1
#>
[CmdletBinding()]
param(
    [ValidatePattern('^[a-zA-Z0-9][a-zA-Z0-9_.-]+$')]
    [string]$ContainerName = 'olo-tester',
    [ValidatePattern('^[a-zA-Z0-9][a-zA-Z0-9_.-]+$')]
    [string]$DataVolume = 'olo-tester-data',
    [ValidateRange(1024, 65535)][int]$HttpPort = 18090,
    [ValidateRange(1024, 65535)][int]$HttpsPort = 18450,
    [ValidatePattern('^[^-\s]\S*$')][string]$Image = 'ololab/olo-toolgate-quickstart:dev',
    [ValidateRange(1, 1800)][int]$StartupTimeoutSeconds = 240,
    [switch]$NoBrowser
)

$ErrorActionPreference = 'Stop'

function Invoke-OloDocker {
    param([string[]]$DockerArguments)
    $output = & docker @DockerArguments
    if ($LASTEXITCODE -ne 0) {
        throw "Docker command failed ($LASTEXITCODE). Existing containers and data have been retained."
    }
    return $output
}

if ($HttpPort -eq $HttpsPort) { throw 'HTTP and HTTPS need different host ports.' }
if (-not (Get-Command docker -ErrorAction SilentlyContinue)) {
    throw 'Install and start Docker Desktop with Linux containers, then run this script again.'
}
$engine = Invoke-OloDocker -DockerArguments @('info', '--format', '{{.OSType}}')
if (($engine -join '').Trim() -ne 'linux') {
    throw 'OLO requires the Docker Linux engine. Switch Docker to Linux containers and retry.'
}

$existing = Invoke-OloDocker -DockerArguments @(
    'container', 'ls', '--all', '--filter', "name=^/$ContainerName$", '--format', '{{.Names}}'
)
if (@($existing) -contains $ContainerName) {
    $record = @(ConvertFrom-Json ((Invoke-OloDocker -DockerArguments @('inspect', $ContainerName)) -join "`n"))[0]
    $owned = $record.Config.Labels.'io.ololabs.manual-testing' -eq 'true'
    $volumeMatches = @($record.Mounts | Where-Object {
        $_.Type -eq 'volume' -and $_.Name -eq $DataVolume -and $_.Destination -eq '/data'
    }).Count -eq 1
    $http = @($record.HostConfig.PortBindings.'8080/tcp')
    $https = @($record.HostConfig.PortBindings.'8443/tcp')
    $portsMatch = $http.Count -eq 1 -and $https.Count -eq 1 -and
        $http[0].HostIp -eq '127.0.0.1' -and $http[0].HostPort -eq [string]$HttpPort -and
        $https[0].HostIp -eq '127.0.0.1' -and $https[0].HostPort -eq [string]$HttpsPort
    if (-not ($owned -and $volumeMatches -and $portsMatch -and $record.Config.Image -eq $Image)) {
        throw "Container '$ContainerName' does not match this tester setup. Choose another -ContainerName and -DataVolume with unused ports, or inspect the existing installation. Nothing has been replaced."
    }
    Write-Host "Reusing $ContainerName and $DataVolume; no image update or data reset."
    if (-not $record.State.Running) {
        $null = Invoke-OloDocker -DockerArguments @('start', $ContainerName)
    }
} else {
    Write-Host 'Downloading the Quickstart image and starting the local test installation...'
    $null = Invoke-OloDocker -DockerArguments @(
        'run', '-d', '--name', $ContainerName, '--pull', 'always',
        '--label', 'io.ololabs.manual-testing=true', '--read-only', '--cap-drop', 'ALL',
        '--security-opt', 'no-new-privileges:true',
        '--tmpfs', '/tmp:rw,noexec,nosuid,size=128m,uid=65532,gid=65532',
        '--memory', '1536m', '--cpus', '2', '--stop-timeout', '35',
        '-p', "127.0.0.1:${HttpPort}:8080", '-p', "127.0.0.1:${HttpsPort}:8443",
        '-v', "${DataVolume}:/data", $Image
    )
}

Write-Host 'Waiting for Docker health readiness...'
$deadline = [DateTime]::UtcNow.AddSeconds($StartupTimeoutSeconds)
while ($true) {
    $record = @(ConvertFrom-Json ((Invoke-OloDocker -DockerArguments @('inspect', $ContainerName)) -join "`n"))[0]
    if (-not $record.State.Running) {
        throw "Container stopped before readiness. Inspect 'docker logs --tail 100 $ContainerName' privately; do not share raw logs. Data is retained."
    }
    if ($record.State.Health.Status -eq 'healthy') { break }
    if ($record.State.Health.Status -eq 'unhealthy' -or [DateTime]::UtcNow -ge $deadline) {
        throw "Readiness failed or timed out. Inspect 'docker logs --tail 100 $ContainerName' privately. The container and data are retained; no retry or reset was performed."
    }
    Start-Sleep -Seconds 2
}

$consoleUrl = "http://127.0.0.1:$HttpPort/console/"
Write-Host "Console ready: $consoleUrl"
Write-Host 'Sign in as admin. Read the initial password privately with:'
Write-Host "  docker exec $ContainerName cat /data/bootstrap-password"
Write-Host 'After a password change, use your current password. Do not share credentials.'
Write-Host 'Open About and record the complete Version and separate Build values.'
Write-Host "Stop and retain data: docker stop $ContainerName"
Write-Host "Resume later: docker start $ContainerName"
Write-Host 'Ready means the health check passed, not that your page checks passed.'
if (-not $NoBrowser) {
    try { Start-Process $consoleUrl }
    catch { Write-Warning "Could not open a browser. Open $consoleUrl manually." }
}
