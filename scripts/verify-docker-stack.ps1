# PathWise: docker compose up + HTTP health probes (Windows PowerShell).
# Usage: .\scripts\verify-docker-stack.ps1
# Env: $env:BASE = "http://127.0.0.1"   $env:WAIT_SECS = "90"

$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent (Split-Path -Parent $MyInvocation.MyCommand.Path)
Set-Location $Root

$ComposeFile = if ($env:COMPOSE_FILE) { $env:COMPOSE_FILE } else { "docker-compose.yml" }
$Base = if ($env:BASE) { $env:BASE } else { "http://127.0.0.1" }
$WaitSecs = if ($env:WAIT_SECS) { [int]$env:WAIT_SECS } else { 90 }

if (-not (Get-Command docker -ErrorAction SilentlyContinue)) {
    Write-Error "docker not found. Install Docker Desktop and ensure 'docker' is on PATH, then re-run."
}

if (-not (Test-Path ".env")) {
    Write-Warning "No .env in repo root — copy env.template to .env for production."
}

Write-Host "=== docker compose -f $ComposeFile up -d --build ==="
docker compose -f $ComposeFile up -d --build

Write-Host "=== waiting up to ${WaitSecs}s for nginx ($Base/health) ==="
$deadline = [DateTime]::UtcNow.AddSeconds($WaitSecs)
$ok = $false
while ([DateTime]::UtcNow -lt $deadline) {
    try {
        $r = Invoke-WebRequest -Uri "$Base/health" -UseBasicParsing -TimeoutSec 5
        if ($r.StatusCode -eq 200) { $ok = $true; break }
    } catch {}
    Start-Sleep -Seconds 2
}
if (-not $ok) {
    Write-Error "nginx did not respond 200 at $Base/health — run: docker compose -f $ComposeFile ps"
}

function Probe([string]$Url, [string]$Name) {
    try {
        $r = Invoke-WebRequest -Uri $Url -UseBasicParsing -TimeoutSec 15
        $c = [int]$r.StatusCode
        if ($c -ge 200 -and $c -lt 300) {
            Write-Host "OK  $Name  ($c)  $Url"
            return $true
        }
        Write-Host "FAIL $Name  ($c)  $Url"
        return $false
    } catch {
        Write-Host "FAIL $Name  (error)  $Url"
        return $false
    }
}

$fail = $false
Write-Host "=== probing services through nginx ==="
if (-not (Probe "$Base/api/health" "auth")) { $fail = $true }
if (-not (Probe "$Base/api/roadmap/health" "roadmap")) { $fail = $true }
if (-not (Probe "$Base/api/chatbot/health" "chatbot")) { $fail = $true }
if (-not (Probe "$Base/api/jobs/health" "jobs")) { $fail = $true }
if (-not (Probe "$Base/api/mentors/health" "mentors")) { $fail = $true }
if (-not (Probe "$Base/api/projects/health" "projects")) { $fail = $true }
if (-not (Probe "$Base/api/resume/health" "resume")) { $fail = $true }
if (-not (Probe "$Base/api/subscription/health" "subscription")) { $fail = $true }
if (-not (Probe "$Base/api/resources/health" "resources")) { $fail = $true }
if (-not (Probe "$Base/api/microlearning/health" "microlearning-via-nginx")) { $fail = $true }

Write-Host "=== microlearning :8008 ==="
if (-not (Probe "http://127.0.0.1:8008/health" "microlearning-container")) { $fail = $true }

if ($fail) {
    Write-Error "One or more probes failed. Check: docker compose -f $ComposeFile logs --tail=100"
}

Write-Host ""
Write-Host "All probes passed."
