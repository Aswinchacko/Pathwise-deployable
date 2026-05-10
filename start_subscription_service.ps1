Write-Host "Starting PathWise Subscription Service..." -ForegroundColor Green
Set-Location -Path "$PSScriptRoot\subscription_service"

# Check if virtual environment exists
if (-not (Test-Path "venv\")) {
    Write-Host "Creating virtual environment..." -ForegroundColor Yellow
    python -m venv venv
}

# Activate virtual environment
Write-Host "Activating virtual environment..." -ForegroundColor Yellow
& ".\venv\Scripts\Activate.ps1"

# Install dependencies
Write-Host "Installing dependencies..." -ForegroundColor Yellow
pip install -r requirements.txt

# Start the service
Write-Host "Starting Subscription Service on port 8005..." -ForegroundColor Green
python main.py
