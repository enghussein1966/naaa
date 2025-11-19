@echo off
echo ========================================
echo Starting Full Training Dashboard System
echo ========================================

REM Check if virtual environment exists
if exist venv\Scripts\activate.bat (
    call venv\Scripts\activate.bat
    echo ✓ Activated virtual environment
) else (
    echo ⚠ Virtual environment not found - using system Python
)

REM Start Redis (if not running)
echo.
echo Starting Redis server...
redis-server --daemonize yes 2>nul
if %errorlevel% neq 0 (
    echo ⚠ Redis not found or already running
    echo   Please ensure Redis is installed and running on localhost:6379
)

REM Initialize database
echo.
echo Initializing database...
python database\migrations.py --all

REM Start Celery worker in background
echo.
echo Starting Celery worker...
start "Celery Worker" /min cmd /c "celery -A training.celery_app worker --loglevel=info --pool=solo"

REM Wait a moment for worker to start
timeout /t 3 /nobreak >nul

REM Start Celery Beat scheduler in background
echo Starting Celery Beat scheduler...
start "Celery Beat" /min cmd /c "celery -A training.celery_app beat --loglevel=info"

REM Wait a moment for beat to start
timeout /t 2 /nobreak >nul

REM Start monitoring dashboard in background (if available)
if exist run_training_monitor.py (
    echo Starting training monitor...
    start "Training Monitor" /min cmd /c "python run_training_monitor.py"
)

REM Start the main API server
echo.
echo ========================================
echo Starting API server on http://localhost:8000
echo ========================================
echo.
echo Available endpoints:
echo   • API Documentation: http://localhost:8000/docs
echo   • Health Check: http://localhost:8000/health
echo   • Training Monitor: http://localhost:8080 (if available)
echo.
echo Press Ctrl+C to stop all services
echo ========================================

python -m uvicorn api.main:app --host 0.0.0.0 --port 8000 --reload

echo.
echo Shutting down services...
taskkill /f /im "celery.exe" 2>nul
echo System stopped.
pause