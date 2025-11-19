@echo off
title Multimodal Comparator - Starting Application
color 0A

echo.
echo  ███╗   ███╗██╗   ██╗██╗  ████████╗██╗███╗   ███╗ ██████╗ ██████╗  █████╗ ██╗     
echo  ████╗ ████║██║   ██║██║  ╚══██╔══╝██║████╗ ████║██╔═══██╗██╔══██╗██╔══██╗██║     
echo  ██╔████╔██║██║   ██║██║     ██║   ██║██╔████╔██║██║   ██║██║  ██║███████║██║     
echo  ██║╚██╔╝██║██║   ██║██║     ██║   ██║██║╚██╔╝██║██║   ██║██║  ██║██╔══██║██║     
echo  ██║ ╚═╝ ██║╚██████╔╝███████╗██║   ██║██║ ╚═╝ ██║╚██████╔╝██████╔╝██║  ██║███████╗
echo  ╚═╝     ╚═╝ ╚═════╝ ╚══════╝╚═╝   ╚═╝╚═╝     ╚═╝ ╚═════╝ ╚═════╝ ╚═╝  ╚═╝╚══════╝
echo.
echo  ██████╗ ██████╗ ███╗   ███╗██████╗  █████╗ ██████╗  █████╗ ████████╗ ██████╗ ██████╗ 
echo  ██╔════╝██╔═══██╗████╗ ████║██╔══██╗██╔══██╗██╔══██╗██╔══██╗╚══██╔══╝██╔═══██╗██╔══██╗
echo  ██║     ██║   ██║██╔████╔██║██████╔╝███████║██████╔╝███████║   ██║   ██║   ██║██████╔╝
echo  ██║     ██║   ██║██║╚██╔╝██║██╔═══╝ ██╔══██║██╔══██╗██╔══██║   ██║   ██║   ██║██╔══██╗
echo  ╚██████╗╚██████╔╝██║ ╚═╝ ██║██║     ██║  ██║██║  ██║██║  ██║   ██║   ╚██████╔╝██║  ██║
echo   ╚═════╝ ╚═════╝ ╚═╝     ╚═╝╚═╝     ╚═╝  ╚═╝╚═╝  ╚═╝╚═╝  ╚═╝   ╚═╝    ╚═════╝ ╚═╝  ╚═╝
echo.
echo ================================================================================
echo                           FULL-STACK APPLICATION LAUNCHER
echo ================================================================================
echo.

REM Check system requirements
echo [1/6] Checking system requirements...

REM Check Python
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ ERROR: Python is not installed!
    echo    Please install Python 3.8+ from https://python.org
    echo.
    pause
    exit /b 1
) else (
    echo ✅ Python found
)

REM Check Node.js
node --version >nul 2>&1
if errorlevel 1 (
    echo ❌ ERROR: Node.js is not installed!
    echo    Please install Node.js from https://nodejs.org
    echo.
    pause
    exit /b 1
) else (
    echo ✅ Node.js found
)

REM Check npm
npm --version >nul 2>&1
if errorlevel 1 (
    echo ❌ ERROR: npm is not installed!
    echo    Please install npm (comes with Node.js)
    echo.
    pause
    exit /b 1
) else (
    echo ✅ npm found
)

echo.
echo [2/6] Installing frontend dependencies...
call npm install
if errorlevel 1 (
    echo ❌ ERROR: Failed to install frontend dependencies
    pause
    exit /b 1
) else (
    echo ✅ Frontend dependencies installed
)

echo.
echo [3/6] Installing backend dependencies...
cd backend
call pip install -r requirements.txt
if errorlevel 1 (
    echo ❌ ERROR: Failed to install backend dependencies
    echo    Trying with --user flag...
    call pip install --user -r requirements.txt
    if errorlevel 1 (
        echo ❌ ERROR: Still failed to install backend dependencies
        pause
        exit /b 1
    )
)
echo ✅ Backend dependencies installed

echo.
echo [4/6] Setting up database...
call python -c "from app import app, db; app.app_context().push(); db.create_all(); print('Database initialized successfully')"
if errorlevel 1 (
    echo ⚠️  WARNING: Database initialization failed, but continuing...
) else (
    echo ✅ Database initialized
)

cd ..

echo.
echo [5/6] Starting backend server...
start "🔧 Backend Server (Port 5000)" cmd /k "cd backend && echo Starting Flask backend server... && python app.py"

REM Wait for backend to start
echo    Waiting for backend to initialize...
timeout /t 5 /nobreak >nul

echo.
echo [6/6] Starting frontend server...
start "⚛️  Frontend Server (Port 3000)" cmd /k "echo Starting React frontend server... && npm run dev"

echo.
echo ================================================================================
echo                              🎉 APPLICATION STARTED! 🎉
echo ================================================================================
echo.
echo 📱 Frontend:  http://localhost:3000
echo 🔧 Backend:   http://localhost:5000
echo 📊 API Docs:  http://localhost:5000/api/health
echo.
echo 💡 TIP: Check the opened command windows for server logs
echo 💡 TIP: Press Ctrl+C in the server windows to stop them
echo.
echo ================================================================================
echo.

REM Wait a moment then open browser
echo Opening application in your default browser...
timeout /t 3 /nobreak >nul
start http://localhost:3000

echo.
echo Press any key to close this launcher (servers will keep running)...
pause >nul
