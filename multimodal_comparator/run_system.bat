@echo off
echo 🏥 Medical AI System - Windows Launcher
echo ======================================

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
echo 🚀 Starting Medical AI System...
echo.

REM Run simple test first
echo 🧪 Running system test...
python run_simple_test.py
if errorlevel 1 (
    echo ❌ System test failed
    pause
    exit /b 1
)

echo.
echo 🎉 System test passed!
echo.

REM Ask user what to run
echo What would you like to run?
echo 1. Complete System Integration
echo 2. Interactive Mode with Services
echo 3. Daemon Mode
echo 4. Exit
echo.
set /p choice="Enter your choice (1-4): "

if "%choice%"=="1" (
    echo 🚀 Starting Complete System Integration...
    python complete_system_integration_final.py
) else if "%choice%"=="2" (
    echo 🚀 Starting Interactive Mode...
    python run_complete_system.py --mode interactive --start-services
) else if "%choice%"=="3" (
    echo 🚀 Starting Daemon Mode...
    python run_complete_system.py --mode daemon --start-services
) else if "%choice%"=="4" (
    echo 👋 Goodbye!
    exit /b 0
) else (
    echo ❌ Invalid choice
    pause
    exit /b 1
)

echo.
echo ✅ System finished
pause
