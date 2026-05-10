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

# Set environment variables (no .env file needed)
$env:PAYMENT_GATEWAY_NAME = "PathWisePay"
$env:PAYMENT_GATEWAY_KEY = "pwp_test_123456789"
$env:MONGODB_URL = "mongodb://localhost:27017"
$env:FRONTEND_URL = "http://localhost:5173"

# Start the service
Write-Host "Starting Subscription Service on port 8006..." -ForegroundColor Green
python main.py
