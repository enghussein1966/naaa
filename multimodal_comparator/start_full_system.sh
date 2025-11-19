#!/bin/bash

echo "========================================"
echo "Starting Full Training Dashboard System"
echo "========================================"

# Activate virtual environment if it exists
if [ -d "venv" ]; then
    source venv/bin/activate
    echo "✓ Activated virtual environment"
else
    echo "⚠ Virtual environment not found - using system Python"
fi

# Start Redis (if not running)
echo ""
echo "Starting Redis server..."
redis-server --daemonize yes 2>/dev/null
if [ $? -ne 0 ]; then
    echo "⚠ Redis not found or already running"
    echo "  Please ensure Redis is installed and running on localhost:6379"
fi

# Initialize database
echo ""
echo "Initializing database..."
python database/migrations.py --all

# Start Celery worker in background
echo ""
echo "Starting Celery worker..."
celery -A training.celery_app worker --loglevel=info --detach --pidfile=celery_worker.pid

# Start Celery Beat scheduler in background
echo "Starting Celery Beat scheduler..."
celery -A training.celery_app beat --loglevel=info --detach --pidfile=celery_beat.pid

# Start monitoring dashboard in background (if available)
if [ -f "run_training_monitor.py" ]; then
    echo "Starting training monitor..."
    python run_training_monitor.py &
    echo $! > training_monitor.pid
fi

# Start the main API server
echo ""
echo "========================================"
echo "Starting API server on http://localhost:8000"
echo "========================================"
echo ""
echo "Available endpoints:"
echo "  • API Documentation: http://localhost:8000/docs"
echo "  • Health Check: http://localhost:8000/health"
echo "  • Training Monitor: http://localhost:8080 (if available)"
echo ""
echo "Press Ctrl+C to stop all services"
echo "========================================"

# Function to handle cleanup on exit
cleanup() {
    echo ""
    echo "Shutting down services..."
    
    # Stop Celery workers
    if [ -f "celery_worker.pid" ]; then
        kill $(cat celery_worker.pid) 2>/dev/null
        rm celery_worker.pid
    fi
    
    # Stop Celery Beat
    if [ -f "celery_beat.pid" ]; then
        kill $(cat celery_beat.pid) 2>/dev/null
        rm celery_beat.pid
    fi
    
    # Stop training monitor
    if [ -f "training_monitor.pid" ]; then
        kill $(cat training_monitor.pid) 2>/dev/null
        rm training_monitor.pid
    fi
    
    echo "System stopped."
    exit 0
}

# Set up signal handlers
trap cleanup SIGINT SIGTERM

# Start the API server
python -m uvicorn api.main:app --host 0.0.0.0 --port 8000 --reload

# This will only be reached if uvicorn exits normally
cleanup