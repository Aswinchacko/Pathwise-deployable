# Run PathWise Selenium tests and capture screenshots (requires live stack + valid user)
param(
  [string]$Email = $env:PATHWISE_TEST_EMAIL,
  [string]$Password = $env:PATHWISE_TEST_PASSWORD,
  [string]$BaseUrl = "http://localhost:5173"
)
$ErrorActionPreference = "Stop"
if (-not $Email -or -not $Password) {
  Write-Host "Usage: set PATHWISE_TEST_EMAIL and PATHWISE_TEST_PASSWORD, or pass -Email -Password"
  exit 1
}
$env:PATHWISE_BASE_URL = $BaseUrl
$env:PATHWISE_TEST_EMAIL = $Email
$env:PATHWISE_TEST_PASSWORD = $Password
Set-Location $PSScriptRoot
mvn test
Write-Host "Screenshots: $PSScriptRoot\screenshots\"
