@echo off
echo Starting PathWise Resources Service on port 8006...

cd resources_service

echo Installing dependencies...
call npm install

echo Starting Resources Service...
call npm start

pause