#!/bin/bash

echo "========================================"
echo " RAG Test Generator - Starting Servers"
echo "========================================"
echo ""

# Start Backend API Server
echo "[1/2] Starting Backend API Server (Port 8000)..."
python3 backend_server.py &
BACKEND_PID=$!

# Wait for backend to initialize
sleep 3

# Start Frontend Dev Server  
echo "[2/2] Starting Frontend Dev Server (Port 3000)..."
npm run dev &
FRONTEND_PID=$!

echo ""
echo "========================================"
echo " Servers Started Successfully!"
echo "========================================"
echo ""
echo "  Backend API:  http://localhost:8000"
echo "  API Docs:     http://localhost:8000/docs"
echo "  Frontend UI:  http://localhost:3000"
echo ""
echo "  Backend PID:  $BACKEND_PID"
echo "  Frontend PID: $FRONTEND_PID"
echo ""
echo "Press Ctrl+C to stop all servers..."

# Wait for Ctrl+C
trap "kill $BACKEND_PID $FRONTEND_PID; exit" INT
wait
