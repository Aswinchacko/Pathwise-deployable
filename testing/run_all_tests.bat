@echo off
echo ================================================
echo PathWise - Running All Selenium Tests
echo ================================================
echo.

cd /d "%~dp0"

echo Checking if virtual environment exists...
if not exist "venv\" (
    echo Creating virtual environment...
    python -m venv venv
)

echo Activating virtual environment...
call venv\Scripts\activate.bat

echo Installing dependencies...
pip install -r requirements.txt

echo.
echo ================================================
echo Running Test Suite
echo ================================================
echo.

pytest -v -s --html=report_all_tests.html --self-contained-html

pause

