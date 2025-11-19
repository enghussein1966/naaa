# Medical AI System

## Project Overview

A comprehensive health tracking and medical data management system with AI-powered analysis capabilities.

## Prerequisites

- Python 3.8+
- Node.js 16+
- npm or yarn

## Setup Instructions

### Automated Setup (Recommended)

#### Windows
```powershell
# Run the development environment setup script
.\run_dev.ps1
```

#### macOS/Linux
```bash
# Make the script executable
chmod +x run_dev.sh

# Run the development environment setup script
./run_dev.sh
```

### Manual Setup

1. **Backend Setup**
```bash
# Create virtual environment
python -m venv .venv

# Activate virtual environment
# Windows:
.venv\Scripts\Activate.ps1
# macOS/Linux:
source .venv/bin/activate

# Install backend dependencies
pip install -r backend/requirements.txt
```

2. **Frontend Setup**
```bash
# Install frontend dependencies
npm install

# Create .env file from example
cp .env.example .env
```

3. **Database Initialization**
```bash
# Initialize SQLite database (for development)
python database/init_db.py
```

4. **Running the Application**
```bash
# Terminal 1: Start backend
python backend/main.py

# Terminal 2: Start frontend
npm run dev
```

## Environment Configuration

Create a `.env` file based on `.env.example` with the following required variables:

- `VITE_API_URL` - Backend API URL (default: http://localhost:5000/api)
- `VITE_SUPABASE_URL` - Supabase project URL
- `VITE_SUPABASE_ANON_KEY` - Supabase anonymous key
- `DB_MODE` - Database mode (sqlite or supabase)

## Database Configuration

The application supports two database modes:

1. **SQLite (Development)** - Local file-based database
2. **Supabase (Production)** - Cloud-based PostgreSQL database

Set `DB_MODE` in your `.env` file to switch between modes.

## Security

All sensitive configuration should be stored in environment variables.
See [SECURITY.md](SECURITY.md) for detailed security guidelines.

## Technologies Used

### Frontend
- Vite
- TypeScript
- React
- shadcn-ui
- Tailwind CSS
- React Router
- Axios

### Backend
- Python FastAPI
- TensorFlow
- Scikit-learn
- SQLAlchemy
- SQLite/Supabase

## Deployment

For production deployment, ensure you:
1. Set proper environment variables
2. Use a reverse proxy (Nginx/Caddy) for HTTPS termination
3. Configure CORS appropriately
4. Use a production-ready database (Supabase)

## API Documentation

API endpoints are available at:
- `/api/models/info` - List available AI models
- `/api/analyze/basic` - Basic medical data analysis
- `/api/analyze/image` - Medical image analysis
- `/api/analyze/timeseries` - Time series data analysis
- `/api/analyze/anomaly` - Anomaly detection
- `/health` - Health check endpoint

## Development Guidelines

- All API calls should use the configured `VITE_API_URL`
- Environment-specific configurations should be in `.env` files
- Database migrations should be handled through proper scripts
- Security best practices must be followed (see SECURITY.md)