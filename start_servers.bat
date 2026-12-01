@echo off
echo ========================================
echo  RAG Test Generator - Starting Servers
echo ========================================
echo.

REM Start Backend API Server
echo [1/2] Starting Backend API Server (Port 5000)...
start "Backend API" cmd /k ".venv\Scripts\python.exe backend_server.py"

REM Wait a bit for backend to initialize
timeout /t 3 /nobreak > nul

REM Start Frontend Dev Server
echo [2/2] Starting Frontend Dev Server (Port 4000)...
start "Frontend UI" cmd /k "npm run dev"

echo.
echo ========================================
echo  Servers Started Successfully!
echo ========================================
echo.
echo  Backend API:  http://localhost:5000
echo  API Docs:     http://localhost:5000/docs
echo  Frontend UI:  http://localhost:4000
echo.
echo  Press any key to check server status...
pause > nul

REM Check if servers are running
echo.
echo Checking backend status...
curl -s http://localhost:5000/health | findstr "healthy" && echo Backend: OK || echo Backend: NOT RUNNING

echo.
echo Checking frontend status...
curl -s http://localhost:3000 > nul && echo Frontend: OK || echo Frontend: NOT RUNNING

echo.
echo Press any key to exit...
pause > nul
