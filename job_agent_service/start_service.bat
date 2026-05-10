@echo off
echo ============================================================
echo PathWise Job Agent Service - Starting...
echo ============================================================
echo.

cd /d "%~dp0"

echo Checking configuration...
echo.

if exist ".env" (
    findstr "SERPER_API_KEY" .env >nul 2>&1
    if errorlevel 1 (
        echo [!] SERPER_API_KEY: Not found
    ) else (
        echo [OK] SERPER_API_KEY: Configured
    )
    
    findstr "GROQ_API_KEY" .env >nul 2>&1
    if errorlevel 1 (
        echo [!] GROQ_API_KEY: Not found
    ) else (
        echo [OK] GROQ_API_KEY: Configured
    )
    echo.
) else (
    echo [WARNING] No .env file found!
    echo.
)

echo ============================================================
echo Starting Job Agent Service on http://localhost:5007
echo ============================================================
echo.
echo API Health: http://localhost:5007/health
echo API Docs: http://localhost:5007/docs
echo Frontend Jobs: http://localhost:5173/jobs
echo.
echo Press Ctrl+C to stop
echo ============================================================
echo.

python main.py

