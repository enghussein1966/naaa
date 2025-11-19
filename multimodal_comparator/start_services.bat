@echo off
echo ========================================
echo    Medical AI System - Service Manager
echo ========================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed or not in PATH
    echo Please install Python 3.11+ and try again
    pause
    exit /b 1
)

REM Check if Node.js is installed
node --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Node.js is not installed or not in PATH
    echo Please install Node.js 18+ and try again
    pause
    exit /b 1
)

echo Starting Medical AI System...
echo.

REM Start services using Python script
python start_services.py start

echo.
echo Services started! Press any key to stop all services...
pause >nul

REM Stop all services
python start_services.py stop

echo.
echo All services stopped.
pause 