@echo off
echo ========================================
echo  RAG Chatbot Assistant
echo ========================================
echo.

echo [INFO] Starting Chatbot Server on Port 5001...
echo.

".venv\Scripts\python.exe" chatbot_server.py

pause
