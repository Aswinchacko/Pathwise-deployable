@echo off
echo Starting PathWise Subscription Service...
cd /d "%~dp0\subscription_service"

REM Check if virtual environment exists
if not exist "venv\" (
    echo Creating virtual environment...
    python -m venv venv
)

REM Activate virtual environment
call venv\Scripts\activate

REM Install dependencies
echo Installing dependencies...
pip install -r requirements.txt

REM Set environment variables (no .env file needed)
set PAYMENT_GATEWAY_NAME=PathWisePay
set PAYMENT_GATEWAY_KEY=pwp_test_123456789
set MONGODB_URL=mongodb://localhost:27017
set FRONTEND_URL=http://localhost:5173

REM Start the service
echo Starting Subscription Service on port 8006...
python main.py

pause
