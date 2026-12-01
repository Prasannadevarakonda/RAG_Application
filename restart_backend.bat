@echo off
echo Stopping existing backend server...
taskkill /F /IM python.exe /FI "WINDOWTITLE eq *backend*" 2>nul

echo.
echo Starting updated backend server...
start "Backend API" cmd /c ".venv\Scripts\python.exe backend_server.py"

timeout /t 3 /nobreak > nul

echo.
echo Backend restarted! Check http://localhost:8000/health
pause
