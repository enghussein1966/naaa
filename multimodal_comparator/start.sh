#!/bin/bash
echo "🚀 Starting Multimodal Comparator..."

# Check if virtual environment exists, create if not
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate

# Install/update dependencies
echo "Installing dependencies..."
cd backend
pip install -r requirements.txt

# Check if .env exists, copy from example if not
if [ ! -f "../.env" ]; then
    echo "Creating .env file from example..."
    cp "../.env.example" "../.env"
    echo "Please edit .env file with your configuration"
fi

# Run database migrations
echo "Running database migrations..."
python -c "from core.database import create_database; create_database()"

# Start the FastAPI server
echo "Starting FastAPI server..."
uvicorn api_main:app --host 0.0.0.0 --port 8000 --reload