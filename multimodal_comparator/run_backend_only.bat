@echo off
echo 🏥 Medical AI System - Backend Only
echo ===================================

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Python is not installed or not in PATH
    echo Please install Python 3.8+ from https://python.org
    pause
    exit /b 1
)

echo ✅ Python found
echo.

REM Check if requirements are installed
echo 🔍 Checking requirements...
python -c "import flask, fastapi, sqlalchemy" >nul 2>&1
if errorlevel 1 (
    echo ⚠️ Some requirements are missing
    echo 📦 Installing requirements...
    pip install -r requirements_complete.txt
    if errorlevel 1 (
        echo ❌ Failed to install requirements
        pause
        exit /b 1
    )
    echo ✅ Requirements installed
) else (
    echo ✅ Requirements OK
)

echo.
echo 🚀 Starting Backend System...
echo.

REM Run backend only
python run_backend_only.py
if errorlevel 1 (
    echo ❌ Backend system failed
    pause
    exit /b 1
)

echo.
echo ✅ Backend system completed
pause
