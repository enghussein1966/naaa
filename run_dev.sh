#!/bin/bash

# macOS/Linux Development Environment Setup Script
echo -e "\033[0;32m🚀 Starting Medical AI System Development Environment...\033[0m"

# Check if Python is installed
if ! command -v python3 &> /dev/null
then
    echo -e "\033[0;31m❌ Python not found. Please install Python 3.8+ and try again.\033[0m"
    exit 1
else
    PYTHON_VERSION=$(python3 --version)
    echo -e "\033[0;32m✅ Python found: $PYTHON_VERSION\033[0m"
fi

# Check if Node.js is installed
if ! command -v node &> /dev/null
then
    echo -e "\033[0;31m❌ Node.js not found. Please install Node.js 16+ and try again.\033[0m"
    exit 1
else
    NODE_VERSION=$(node --version)
    echo -e "\033[0;32m✅ Node.js found: $NODE_VERSION\033[0m"
fi

# Setup backend
echo -e "\033[1;33m🔧 Setting up backend environment...\033[0m"

# Create virtual environment if it doesn't exist
if [ ! -d ".venv" ]; then
    echo -e "\033[0;36mCreating virtual environment...\033[0m"
    python3 -m venv .venv
fi

# Activate virtual environment
echo -e "\033[0;36mActivating virtual environment...\033[0m"
source .venv/bin/activate

# Upgrade pip
echo -e "\033[0;36mUpgrading pip...\033[0m"
pip install --upgrade pip

# Install backend dependencies
echo -e "\033[0;36mInstalling backend dependencies...\033[0m"
pip install -r backend/requirements.txt

# Setup frontend
echo -e "\033[1;33m🔧 Setting up frontend environment...\033[0m"

# Install frontend dependencies
echo -e "\033[0;36mInstalling frontend dependencies...\033[0m"
npm install

# Create .env file if it doesn't exist
if [ ! -f ".env" ]; then
    echo -e "\033[0;36mCreating .env file from .env.example...\033[0m"
    cp .env.example .env
    echo -e "\033[1;33m⚠️  Please update the .env file with your actual configuration values!\033[0m"
fi

# Start all services
echo -e "\033[0;32m🚀 Starting all services...\033[0m"
echo -e "\033[0;34mFrontend will be available at http://localhost:8080\033[0m"
echo -e "\033[0;34mBackend API will be available at http://localhost:5000\033[0m"
echo -e "\033[0;34mRedis server for task queue\033[0m"
echo -e "\033[0;34mRQ workers for background tasks\033[0m"

# Start services in background processes
echo -e "\033[0;36mStarting Redis server...\033[0m"
python3 run_redis.py &

echo -e "\033[0;36mStarting RQ workers...\033[0m"
python3 run_workers.py &

echo -e "\033[0;36mStarting backend server...\033[0m"
python3 run_fastapi.py --reload &

# Start frontend
echo -e "\033[0;36mStarting frontend development server...\033[0m"
npm run dev