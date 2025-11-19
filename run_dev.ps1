# Windows Development Environment Setup Script
Write-Host "🚀 Starting Medical AI System Development Environment..." -ForegroundColor Green

# Check if Python is installed
try {
    $pythonVersion = & python --version 2>&1
    Write-Host "✅ Python found: $pythonVersion" -ForegroundColor Green
} catch {
    Write-Host "❌ Python not found. Please install Python 3.8+ and try again." -ForegroundColor Red
    exit 1
}

# Check if Node.js is installed
try {
    $nodeVersion = & node --version 2>&1
    Write-Host "✅ Node.js found: $nodeVersion" -ForegroundColor Green
} catch {
    Write-Host "❌ Node.js not found. Please install Node.js 16+ and try again." -ForegroundColor Red
    exit 1
}

# Setup backend
Write-Host "🔧 Setting up backend environment..." -ForegroundColor Yellow

# Create virtual environment if it doesn't exist
if (!(Test-Path ".venv")) {
    Write-Host "Creating virtual environment..." -ForegroundColor Cyan
    python -m venv .venv
}

# Activate virtual environment
Write-Host "Activating virtual environment..." -ForegroundColor Cyan
& .\.venv\Scripts\Activate.ps1

# Upgrade pip
Write-Host "Upgrading pip..." -ForegroundColor Cyan
python -m pip install --upgrade pip

# Install backend dependencies
Write-Host "Installing backend dependencies..." -ForegroundColor Cyan
pip install -r backend/requirements.txt

# Setup frontend
Write-Host "🔧 Setting up frontend environment..." -ForegroundColor Yellow

# Install frontend dependencies
Write-Host "Installing frontend dependencies..." -ForegroundColor Cyan
npm install

# Create .env file if it doesn't exist
if (!(Test-Path ".env")) {
    Write-Host "Creating .env file from .env.example..." -ForegroundColor Cyan
    Copy-Item ".env.example" ".env"
    Write-Host "⚠️  Please update the .env file with your actual configuration values!" -ForegroundColor Yellow
}

# Start all services
Write-Host "🚀 Starting all services..." -ForegroundColor Green
Write-Host "Frontend will be available at http://localhost:8080" -ForegroundColor Blue
Write-Host "Backend API will be available at http://localhost:5000" -ForegroundColor Blue
Write-Host "Redis server for task queue" -ForegroundColor Blue
Write-Host "RQ workers for background tasks" -ForegroundColor Blue

# Start services in background processes
Write-Host "Starting Redis server..." -ForegroundColor Cyan
Start-Process -NoNewWindow -FilePath "python" -ArgumentList "run_redis.py"

Write-Host "Starting RQ workers..." -ForegroundColor Cyan
Start-Process -NoNewWindow -FilePath "python" -ArgumentList "run_workers.py"

Write-Host "Starting backend server..." -ForegroundColor Cyan
Start-Process -NoNewWindow -FilePath "python" -ArgumentList "run_fastapi.py", "--reload"

# Start frontend
Write-Host "Starting frontend development server..." -ForegroundColor Cyan
npm run dev