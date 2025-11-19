@echo off
echo 🚀 Starting Multimodal Comparator...

:: Check if virtual environment exists, create if not
if not exist "venv" (
    echo Creating virtual environment...
    python -m venv venv
)

:: Activate virtual environment
echo Activating virtual environment...
call venv\Scripts\activate

:: Install/update dependencies
echo Installing dependencies...
cd backend
pip install -r requirements.txt

:: Check if .env exists, copy from example if not
if not exist "../.env" (
    echo Creating .env file from example...
    copy "..\\.env.example" "..\\.env"
    echo Please edit .env file with your configuration
)

:: Run database migrations
echo Running database migrations...
python -c "from core.database import create_database; create_database()"

:: Start the FastAPI server
echo Starting FastAPI server...
uvicorn api_main:app --host 0.0.0.0 --port 8000 --reload

pause