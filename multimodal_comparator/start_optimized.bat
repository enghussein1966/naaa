@echo off
title Multimodal Comparator - Optimized Launcher
color 0A

echo.
echo ================================================================================
echo                    🚀 MULTIMODAL COMPARATOR - FAST STARTUP
echo ================================================================================
echo.

REM Set working directory
cd /d "%~dp0"

REM Check if virtual environment should be activated
if exist ".venv\Scripts\activate.bat" (
    echo 🔧 Activating virtual environment...
    call .venv\Scripts\activate.bat
)

REM Quick system check (no dependency installation)
echo [1/3] Quick system check...
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ ERROR: Python is not installed!
    pause
    exit /b 1
) else (
    echo ✅ Python found
)

REM Start backend server
echo.
echo [2/3] Starting FastAPI backend server...
start "🔧 FastAPI Backend (Port 8000)" cmd /k "echo Starting FastAPI backend server... && python main.py"

REM Wait for backend to start
echo    Waiting for backend to initialize...
timeout /t 3 /nobreak >nul

REM Check if static frontend exists
if exist "static\dist\index.html" (
    echo [3/3] Static frontend found - Backend will serve it automatically
    echo ✅ Frontend available at: http://localhost:8000
) else (
    echo [3/3] Starting development frontend...
    start "⚛️ React Frontend (Port 3000)" cmd /k "echo Starting React development server... && npm run dev"
    echo ✅ Frontend available at: http://localhost:3000
)

echo.
echo ================================================================================
echo                              🎉 APPLICATION READY! 🎉
echo ================================================================================
echo.
echo 🌐 Access Points:
echo    • Main App:     http://localhost:8000
echo    • API Docs:     http://localhost:8000/docs
echo    • Health Check: http://localhost:8000/api/health
echo    • Metrics:      http://localhost:8000/metrics
if not exist "static\dist\index.html" (
    echo    • Dev Frontend: http://localhost:3000
)
echo.
echo 💡 TIP: Check the opened command windows for server logs
echo 💡 TIP: Press Ctrl+C in the server windows to stop them
echo.
echo ================================================================================

REM Open browser
timeout /t 2 /nobreak >nul
start http://localhost:8000

echo.
echo Press any key to close this launcher (servers will keep running)...
pause >nul