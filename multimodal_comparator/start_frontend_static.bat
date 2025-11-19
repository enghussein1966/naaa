@echo off
title Multimodal Comparator - Static Frontend Server
color 0B

echo.
echo ================================================================================
echo                   📱 STATIC FRONTEND SERVER (NO NODE.JS REQUIRED)
echo ================================================================================
echo.

REM Set working directory
cd /d "%~dp0"

REM Check if static build exists
if not exist "static\dist\index.html" (
    echo ❌ ERROR: Static frontend build not found!
    echo.
    echo To create the static build:
    echo 1. Install Node.js and npm
    echo 2. Run: npm install
    echo 3. Run: npm run build
    echo 4. Run this script again
    echo.
    pause
    exit /b 1
)

echo ✅ Static frontend build found

REM Check if virtual environment should be activated
if exist ".venv\Scripts\activate.bat" (
    echo 🔧 Activating virtual environment...
    call .venv\Scripts\activate.bat
)

REM Start backend server which will serve static files
echo.
echo 🚀 Starting backend server with static file serving...
echo.

python main.py

echo.
echo ================================================================================
echo                              🎉 SERVER STARTED! 🎉
echo ================================================================================
echo.
echo 🌐 Access Points:
echo    • Main App:     http://localhost:8000
echo    • API Docs:     http://localhost:8000/docs
echo    • Health Check: http://localhost:8000/api/health
echo.
echo 💡 This runs WITHOUT Node.js - perfect for end users!
echo.
echo ================================================================================