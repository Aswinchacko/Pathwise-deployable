@echo off
echo Starting PathWise Resources Service (Python) on port 8006...

cd resources_service_python

echo Installing Python dependencies...
pip install -r requirements.txt

echo Starting Python Resources Service...
python app.py

pause
