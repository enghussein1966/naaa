@echo off
echo ========================================
echo Multimodal Comparator - Starting App
echo ========================================

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed or not in PATH
    echo Please install Python 3.8+ from https://python.org
    pause
    exit /b 1
)

REM Check if Node.js is installed
node --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Node.js is not installed or not in PATH
    echo Please install Node.js from https://nodejs.org
    pause
    exit /b 1
)

REM Check if npm is installed
npm --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: npm is not installed or not in PATH
    echo Please install npm (comes with Node.js)
    pause
    exit /b 1
)

echo.
echo Installing dependencies...

REM Install frontend dependencies
echo Installing frontend dependencies...
call npm install
if errorlevel 1 (
    echo ERROR: Failed to install frontend dependencies
    pause
    exit /b 1
)

REM Install backend dependencies
echo Installing backend dependencies...
cd backend
call pip install -r requirements.txt
if errorlevel 1 (
    echo ERROR: Failed to install backend dependencies
    pause
    exit /b 1
)

REM Initialize database
echo Initializing database...
call python -c "from app import app, db; app.app_context().push(); db.create_all()"
if errorlevel 1 (
    echo WARNING: Database initialization failed, continuing anyway...
)

cd ..

echo.
echo Starting servers...

REM Start backend in a new window
echo Starting backend server...
start "Backend Server" cmd /k "cd backend && python app.py"

REM Wait a moment for backend to start
timeout /t 3 /nobreak >nul

REM Start frontend in a new window
echo Starting frontend server...
start "Frontend Server" cmd /k "npm run dev"

echo.
echo ========================================
echo Application is starting up...
echo.
echo Frontend: http://localhost:3000
echo Backend:  http://localhost:5000
echo.
echo Press any key to open the application in your browser
echo ========================================
pause >nul

REM Open browser
start http://localhost:3000

echo.
echo Application started! Check the opened windows for server logs.
echo Press any key to exit this launcher...
pause >nul
