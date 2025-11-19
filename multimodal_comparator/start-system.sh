#!/bin/bash

echo "========================================"
echo "Medical AI System Startup Script"
echo "========================================"

# Check if XAMPP MySQL is running
echo "Checking XAMPP MySQL service..."
if ! netstat -tuln | grep -q :3306; then
    echo "ERROR: XAMPP MySQL is not running on port 3306"
    echo "Please start XAMPP and ensure MySQL is running"
    exit 1
fi

# Check if Redis is available
echo "Checking Redis service..."
if ! netstat -tuln | grep -q :6379; then
    echo "WARNING: Redis is not running on port 6379"
    echo "Starting Redis via Docker..."
    docker run -d --name medical-ai-redis -p 6379:6379 redis:7-alpine
    if [ $? -ne 0 ]; then
        echo "ERROR: Failed to start Redis"
        exit 1
    fi
fi

# Create database if it doesn't exist
echo "Creating database if it doesn't exist..."
mysql -u root -e "CREATE DATABASE IF NOT EXISTS medical_ai_system CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;"

# Copy environment files
echo "Setting up environment files..."
if [ ! -f "my-app/my-app-backend/.env" ]; then
    cp "config/env.laravel.production.example" "my-app/my-app-backend/.env"
    echo "Created Laravel .env file"
fi

if [ ! -f "medfusionnet/.env" ]; then
    cp "config/env.fastapi.production.example" "medfusionnet/.env"
    echo "Created FastAPI .env file"
fi

if [ ! -f "frontend/.env" ]; then
    cp "config/env.react.production.example" "frontend/.env"
    echo "Created React .env file"
fi

# Install dependencies
echo "Installing dependencies..."
cd my-app/my-app-backend
if [ ! -d "vendor" ]; then
    composer install --no-dev --optimize-autoloader
fi
cd ../..

cd frontend
if [ ! -d "node_modules" ]; then
    npm install
fi
cd ..

# Run Laravel migrations
echo "Running Laravel migrations..."
cd my-app/my-app-backend
php artisan migrate --force
php artisan db:seed --force
cd ../..

# Build and start services
echo "Building and starting services..."
docker-compose -f docker-compose-xampp.yml up --build -d

# Wait for services to start
echo "Waiting for services to start..."
sleep 30

# Check service health
echo "Checking service health..."
if curl -s http://localhost:8000/api/health > /dev/null; then
    echo "✓ Laravel Backend is healthy"
else
    echo "✗ Laravel Backend is not responding"
fi

if curl -s http://localhost:9000/health > /dev/null; then
    echo "✓ ML Service is healthy"
else
    echo "✗ ML Service is not responding"
fi

if curl -s http://localhost:3000 > /dev/null; then
    echo "✓ React Frontend is healthy"
else
    echo "✗ React Frontend is not responding"
fi

echo ""
echo "========================================"
echo "System Status"
echo "========================================"
echo "Backend API: http://localhost:8000"
echo "ML Service: http://localhost:9000"
echo "Frontend: http://localhost:3000"
echo "Prometheus: http://localhost:9090"
echo "Grafana: http://localhost:3001"
echo ""
echo "Database: XAMPP MySQL (localhost:3306)"
echo "Redis: localhost:6379"
echo ""
echo "To stop the system, run: ./stop-system.sh"
echo "========================================"