#!/bin/bash

# Complete System Startup Script
# This script starts all components of the Admin Training Dashboard

echo "🚀 Starting Admin Training Dashboard & User Portal..."

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "❌ Virtual environment not found. Please run setup first."
    exit 1
fi

# Activate virtual environment
echo "📦 Activating virtual environment..."
source venv/bin/activate

# Check if Redis is running
if ! redis-cli ping > /dev/null 2>&1; then
    echo "⚠️  Redis not running. Starting Redis..."
    # Attempt to start Redis (adjust command based on your system)
    if command -v brew > /dev/null; then
        brew services start redis
    elif command -v systemctl > /dev/null; then
        sudo systemctl start redis
    else
        echo "❌ Please start Redis manually"
        exit 1
    fi
fi

# Start backend API server in background
echo "🖥️  Starting FastAPI backend server..."
python api_main.py &
BACKEND_PID=$!

# Wait for backend to start
sleep 5

# Start Celery worker in background
echo "⚙️  Starting Celery worker..."
celery -A training.celery_app worker --loglevel=info &
CELERY_PID=$!

# Change to frontend directory and start React development server
echo "🎨 Starting React frontend development server..."
cd web-dashboard

# Check if node_modules exists
if [ ! -d "node_modules" ]; then
    echo "📦 Installing frontend dependencies..."
    npm install
fi

# Start frontend development server
npm run dev &
FRONTEND_PID=$!

# Wait for user input to stop all services
echo ""
echo "✅ All services started successfully!"
echo ""
echo "🌐 Frontend: http://localhost:3000"
echo "🔧 Backend API: http://localhost:8000"
echo "📚 API Docs: http://localhost:8000/api/docs"
echo ""
echo "Press Ctrl+C to stop all services..."

# Function to cleanup processes
cleanup() {
    echo ""
    echo "🛑 Stopping services..."
    kill $BACKEND_PID 2>/dev/null
    kill $CELERY_PID 2>/dev/null
    kill $FRONTEND_PID 2>/dev/null
    echo "✅ All services stopped."
    exit 0
}

# Set trap to cleanup on script exit
trap cleanup SIGINT SIGTERM

# Wait for services to run
wait