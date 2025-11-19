@echo off
REM Complete System Startup Script for Windows
echo 🚀 Starting Admin Training Dashboard ^& User Portal...

REM Check if virtual environment exists
if not exist "venv" (
    echo ❌ Virtual environment not found. Please run setup first.
    exit /b 1
)

REM Activate virtual environment
echo 📦 Activating virtual environment...
call venv\Scripts\activate

REM Check if Redis is running (assuming Redis is installed)
redis-cli ping >nul 2>&1
if errorlevel 1 (
    echo ⚠️  Redis not running. Please start Redis manually.
    echo You can download Redis from: https://redis.io/download
    pause
)

REM Start backend API server
echo 🖥️  Starting FastAPI backend server...
start "Backend API" cmd /k "python api_main.py"

REM Wait for backend to start
timeout /t 5 /nobreak >nul

REM Start Celery worker
echo ⚙️  Starting Celery worker...
start "Celery Worker" cmd /k "celery -A training.celery_app worker --loglevel=info"

REM Change to frontend directory and start React development server
echo 🎨 Starting React frontend development server...
cd web-dashboard

REM Check if node_modules exists
if not exist "node_modules" (
    echo 📦 Installing frontend dependencies...
    npm install
)

REM Start frontend development server
echo Starting frontend...
start "React Frontend" cmd /k "npm run dev"

echo.
echo ✅ All services started successfully!
echo.
echo 🌐 Frontend: http://localhost:3000
echo 🔧 Backend API: http://localhost:8000
echo 📚 API Docs: http://localhost:8000/api/docs
echo.
echo Press any key to exit...
pause >nul