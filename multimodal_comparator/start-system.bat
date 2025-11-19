@echo off
echo ========================================
echo Medical AI System Startup Script
echo ========================================

REM Check if XAMPP is running
echo Checking XAMPP MySQL service...
netstat -an | findstr :3306 >nul
if %errorlevel% neq 0 (
    echo ERROR: XAMPP MySQL is not running on port 3306
    echo Please start XAMPP and ensure MySQL is running
    pause
    exit /b 1
)

REM Check if Redis is available
echo Checking Redis service...
netstat -an | findstr :6379 >nul
if %errorlevel% neq 0 (
    echo WARNING: Redis is not running on port 6379
    echo Starting Redis via Docker...
    docker run -d --name medical-ai-redis -p 6379:6379 redis:7-alpine
    if %errorlevel% neq 0 (
        echo ERROR: Failed to start Redis
        pause
        exit /b 1
    )
)

REM Create database if it doesn't exist
echo Creating database if it doesn't exist...
mysql -u root -e "CREATE DATABASE IF NOT EXISTS medical_ai_system CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;"

REM Copy environment files
echo Setting up environment files...
if not exist "my-app\my-app-backend\.env" (
    copy "config\env.laravel.production.example" "my-app\my-app-backend\.env"
    echo Created Laravel .env file
)

if not exist "medfusionnet\.env" (
    copy "config\env.fastapi.production.example" "medfusionnet\.env"
    echo Created FastAPI .env file
)

if not exist "frontend\.env" (
    copy "config\env.react.production.example" "frontend\.env"
    echo Created React .env file
)

REM Install dependencies
echo Installing dependencies...
cd my-app\my-app-backend
if not exist "vendor" (
    composer install --no-dev --optimize-autoloader
)
cd ..\..

cd frontend
if not exist "node_modules" (
    npm install
)
cd ..

REM Run Laravel migrations
echo Running Laravel migrations...
cd my-app\my-app-backend
php artisan migrate --force
php artisan db:seed --force
cd ..\..

REM Build and start services
echo Building and starting services...
docker-compose -f docker-compose-xampp.yml up --build -d

REM Wait for services to start
echo Waiting for services to start...
timeout /t 30 /nobreak >nul

REM Check service health
echo Checking service health...
curl -s http://localhost:8000/api/health >nul
if %errorlevel% equ 0 (
    echo ✓ Laravel Backend is healthy
) else (
    echo ✗ Laravel Backend is not responding
)

curl -s http://localhost:9000/health >nul
if %errorlevel% equ 0 (
    echo ✓ ML Service is healthy
) else (
    echo ✗ ML Service is not responding
)

curl -s http://localhost:3000 >nul
if %errorlevel% equ 0 (
    echo ✓ React Frontend is healthy
) else (
    echo ✗ React Frontend is not responding
)

echo.
echo ========================================
echo System Status
echo ========================================
echo Backend API: http://localhost:8000
echo ML Service: http://localhost:9000
echo Frontend: http://localhost:3000
echo Prometheus: http://localhost:9090
echo Grafana: http://localhost:3001
echo.
echo Database: XAMPP MySQL (localhost:3306)
echo Redis: localhost:6379
echo.
echo To stop the system, run: stop-system.bat
echo ========================================

pause