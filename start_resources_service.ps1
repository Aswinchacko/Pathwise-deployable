Write-Host "Starting PathWise Resources Service on port 8006..." -ForegroundColor Green

Set-Location resources_service

Write-Host "Installing dependencies..." -ForegroundColor Yellow
npm install

Write-Host "Starting Resources Service..." -ForegroundColor Green
npm start