@echo off
echo ================================================
echo PathWise - Running Selenium Tests (JavaScript)
echo ================================================
echo.

cd /d "%~dp0"

echo Checking if node_modules exists...
if not exist "node_modules\" (
    echo Installing dependencies...
    npm install
)

echo.
echo ================================================
echo Running Google Login Tests
echo ================================================
echo.

npm run test:google

pause

