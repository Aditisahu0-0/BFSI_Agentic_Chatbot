@echo off
echo ========================================
echo  Tata Capital AI Chatbot - Quick Start
echo ========================================
echo.

echo [1/4] Setting up Backend...
cd backend

echo [2/4] Creating virtual environment...
if not exist venv (
    python -m venv venv
    echo Virtual environment created.
) else (
    echo Virtual environment already exists.
)

echo [3/4] Activating virtual environment and installing dependencies...
call venv\Scripts\activate
pip install -r requirements.txt

echo.
echo [4/4] Starting Backend Server...
echo Backend will run at http://localhost:8000
echo.
start cmd /k "cd /d %~dp0backend && venv\Scripts\activate && uvicorn main:app --reload"

timeout /t 3 /nobreak >nul

echo.
echo ========================================
echo  Starting Frontend...
echo ========================================
cd ..\frontend

echo Installing frontend dependencies...
if not exist node_modules (
    call npm install
)

echo.
echo Starting Frontend Server...
echo Frontend will run at http://localhost:5173
echo.
start cmd /k "cd /d %~dp0frontend && npm run dev"

echo.
echo ========================================
echo  Setup Complete!
echo ========================================
echo.
echo Backend:  http://localhost:8000
echo Frontend: http://localhost:5173
echo.
echo Both servers are running in separate windows.
echo Press any key to exit this setup script...
pause >nul
