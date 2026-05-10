Write-Host "Starting PathWise Resources Service (Python) on port 8006..." -ForegroundColor Green

Set-Location resources_service_python

Write-Host "Installing Python dependencies..." -ForegroundColor Yellow
pip install -r requirements.txt

Write-Host "Starting Python Resources Service..." -ForegroundColor Green
python app.py
