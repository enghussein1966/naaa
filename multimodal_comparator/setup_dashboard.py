"""
Setup script for the Admin Training Dashboard & User Portal system.
Initializes all components including database, directory structure, and dependencies.
"""

import os
import sys
import argparse
import subprocess
from pathlib import Path
import logging

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def install_dependencies():
    """Install required Python packages"""
    logger.info("Installing Python dependencies...")
    
    requirements = [
        # FastAPI and web framework
        "fastapi>=0.104.0",
        "uvicorn[standard]>=0.24.0",
        "python-multipart>=0.0.6",
        
        # Database
        "sqlalchemy>=2.0.0",
        "alembic>=1.12.0",
        "psycopg2-binary>=2.9.0",  # PostgreSQL
        
        # Authentication & Security
        "python-jose[cryptography]>=3.3.0",
        "passlib[bcrypt]>=1.7.4",
        "python-multipart>=0.0.6",
        
        # Background tasks
        "celery>=5.3.0",
        "redis>=5.0.0",
        
        # Media processing
        "Pillow>=10.0.0",
        "librosa>=0.10.0",
        "opencv-python>=4.8.0",
        "python-magic>=0.4.27",
        
        # Machine Learning
        "torch>=2.1.0",
        "torchvision>=0.16.0",
        "transformers>=4.35.0",
        "scikit-learn>=1.3.0",
        
        # Data processing
        "pandas>=2.1.0",
        "numpy>=1.24.0",
        
        # Monitoring & Logging
        "prometheus-client>=0.18.0",
        "structlog>=23.2.0",
        
        # Development tools
        "pytest>=7.4.0",
        "pytest-asyncio>=0.21.0",
        "black>=23.9.0",
        "flake8>=6.1.0"
    ]
    
    for requirement in requirements:
        try:
            subprocess.check_call([sys.executable, "-m", "pip", "install", requirement])
            logger.info(f"✓ Installed {requirement}")
        except subprocess.CalledProcessError as e:
            logger.error(f"✗ Failed to install {requirement}: {e}")
            return False
    
    return True

def create_directory_structure():
    """Create the complete directory structure"""
    logger.info("Creating directory structure...")
    
    directories = [
        # Training data structure
        "training_data/images/train/internal_organs",
        "training_data/images/train/external_body", 
        "training_data/images/val/internal_organs",
        "training_data/images/val/external_body",
        "training_data/images/test/internal_organs",
        "training_data/images/test/external_body",
        
        "training_data/text/train/internal_organs",
        "training_data/text/train/external_body",
        "training_data/text/val/internal_organs", 
        "training_data/text/val/external_body",
        "training_data/text/test/internal_organs",
        "training_data/text/test/external_body",
        
        "training_data/audio/train/internal_organs",
        "training_data/audio/train/external_body",
        "training_data/audio/val/internal_organs",
        "training_data/audio/val/external_body", 
        "training_data/audio/test/internal_organs",
        "training_data/audio/test/external_body",
        
        "training_data/video/train/internal_organs",
        "training_data/video/train/external_body",
        "training_data/video/val/internal_organs",
        "training_data/video/val/external_body",
        "training_data/video/test/internal_organs",
        "training_data/video/test/external_body",
        
        # Model storage
        "models/trained",
        "models/checkpoints",
        "models/artifacts",
        
        # Logs and monitoring
        "logs/training",
        "logs/api",
        "logs/system",
        
        # Configuration
        "config",
        "config/environments",
        
        # Uploads and temporary files
        "uploads/temp",
        "uploads/processed",
        
        # Static files and templates
        "static/css",
        "static/js", 
        "static/images",
        "templates",
        
        # Data splits and backups
        "training_data/_splits",
        "config/backups",
        
        # Frontend directories
        "frontend/admin",
        "frontend/user-portal",
        "frontend/shared",
        
        # Tests
        "tests/unit",
        "tests/integration",
        "tests/e2e"
    ]
    
    # Create organ-specific subdirectories
    organs = [
        "heart", "lungs", "liver", "kidney", "brain", "pancreas", 
        "stomach", "intestine", "spleen", "gallbladder"
    ]
    
    body_parts = [
        "skin", "eye", "ear", "nose", "mouth", "hand", 
        "foot", "hair", "nail", "face"
    ]
    
    # Extend directories with specific organ/body part folders
    extended_dirs = []
    for directory in directories:
        if "internal_organs" in directory:
            for organ in organs:
                extended_dirs.append(directory.replace("internal_organs", f"internal_organs/{organ}"))
        elif "external_body" in directory:
            for part in body_parts:
                extended_dirs.append(directory.replace("external_body", f"external_body/{part}"))
        else:
            extended_dirs.append(directory)
    
    # Create all directories
    for directory in extended_dirs:
        Path(directory).mkdir(parents=True, exist_ok=True)
    
    logger.info(f"✓ Created {len(extended_dirs)} directories")
    return True

def initialize_database():
    """Initialize the database with schema and seed data"""
    logger.info("Initializing database...")
    
    try:
        from database.migrations import DatabaseManager
        
        # Create database manager
        db_manager = DatabaseManager("sqlite:///./training_dashboard.db")
        
        # Create tables
        db_manager.create_database()
        
        # Seed initial data
        db_manager.seed_initial_data()
        
        # Create sample data for development
        db_manager.create_sample_data()
        
        logger.info("✓ Database initialized successfully")
        return True
    
    except Exception as e:
        logger.error(f"✗ Database initialization failed: {e}")
        return False

def create_taxonomy_file():
    """Create the taxonomy configuration file"""
    logger.info("Creating taxonomy file...")
    
    try:
        from database.migrations import create_taxonomy_file
        taxonomy_file = create_taxonomy_file()
        logger.info(f"✓ Created taxonomy file: {taxonomy_file}")
        return True
    
    except Exception as e:
        logger.error(f"✗ Taxonomy file creation failed: {e}")
        return False

def create_config_files():
    """Create configuration files"""
    logger.info("Creating configuration files...")
    
    configs = {
        # Environment configuration
        ".env": """# Admin Training Dashboard Configuration
DATABASE_URL=sqlite:///./training_dashboard.db
SECRET_KEY=your-secret-key-change-in-production
JWT_SECRET_KEY=your-jwt-secret-key
JWT_ALGORITHM=HS256
JWT_EXPIRY_HOURS=24

# Redis configuration (for Celery)
REDIS_URL=redis://localhost:6379/0

# File upload settings
MAX_FILE_SIZE_MB=1000
UPLOAD_DIR=uploads/temp

# Training settings
MAX_CONCURRENT_JOBS=5
DEFAULT_MODEL_TYPE=efficientnet_b0

# Monitoring
ENABLE_METRICS=true
METRICS_PORT=9090

# Development settings
DEBUG=true
LOG_LEVEL=INFO
""",
        
        # API configuration
        "config/api_config.json": """{
  "title": "Admin Training Dashboard API",
  "version": "1.0.0",
  "description": "REST API for multimodal machine learning training and dataset management",
  "cors": {
    "allowed_origins": ["http://localhost:3000", "http://localhost:8080"],
    "allow_credentials": true,
    "allowed_methods": ["*"],
    "allowed_headers": ["*"]
  },
  "rate_limiting": {
    "default": "100/minute",
    "upload": "10/minute",
    "training": "5/minute"
  },
  "security": {
    "jwt_expiry_hours": 24,
    "refresh_token_expiry_days": 7,
    "max_login_attempts": 5,
    "lockout_duration_minutes": 15
  }
}""",
        
        # Training configuration
        "config/training_config.json": """{
  "default_models": {
    "images": "efficientnet_b0",
    "text": "bert_base",
    "audio": "wav2vec2", 
    "video": "videomae"
  },
  "training_defaults": {
    "epochs": 20,
    "batch_size": 32,
    "learning_rate": 0.0003,
    "optimizer": "adam",
    "scheduler": "cosine",
    "early_stopping": true,
    "save_best": true
  },
  "data_splits": {
    "train": 0.8,
    "val": 0.1,
    "test": 0.1
  },
  "augmentation": {
    "images": {
      "rotation": 15,
      "flip": true,
      "brightness": 0.2,
      "contrast": 0.2
    },
    "audio": {
      "noise": 0.05,
      "time_shift": 0.1
    }
  }
}""",
        
        # Logging configuration
        "config/logging.json": """{
  "version": 1,
  "disable_existing_loggers": false,
  "formatters": {
    "default": {
      "format": "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    },
    "detailed": {
      "format": "%(asctime)s - %(name)s - %(levelname)s - %(module)s - %(funcName)s - %(message)s"
    }
  },
  "handlers": {
    "console": {
      "class": "logging.StreamHandler",
      "level": "INFO",
      "formatter": "default"
    },
    "file": {
      "class": "logging.handlers.RotatingFileHandler",
      "level": "DEBUG",
      "formatter": "detailed",
      "filename": "logs/system/app.log",
      "maxBytes": 10485760,
      "backupCount": 5
    }
  },
  "root": {
    "level": "INFO",
    "handlers": ["console", "file"]
  },
  "loggers": {
    "uvicorn": {
      "level": "INFO"
    },
    "sqlalchemy": {
      "level": "WARNING"
    }
  }
}"""
    }
    
    for file_path, content in configs.items():
        try:
            Path(file_path).parent.mkdir(parents=True, exist_ok=True)
            with open(file_path, 'w') as f:
                f.write(content)
            logger.info(f"✓ Created {file_path}")
        except Exception as e:
            logger.error(f"✗ Failed to create {file_path}: {e}")
            return False
    
    return True

def create_requirements_file():
    """Create requirements.txt file"""
    logger.info("Creating requirements.txt...")
    
    requirements_content = """# FastAPI and web framework
fastapi>=0.104.0
uvicorn[standard]>=0.24.0
python-multipart>=0.0.6
jinja2>=3.1.2

# Database
sqlalchemy>=2.0.0
alembic>=1.12.0
psycopg2-binary>=2.9.0

# Authentication & Security
python-jose[cryptography]>=3.3.0
passlib[bcrypt]>=1.7.4
python-multipart>=0.0.6

# Background tasks
celery>=5.3.0
redis>=5.0.0

# Media processing
Pillow>=10.0.0
librosa>=0.10.0
opencv-python>=4.8.0
python-magic>=0.4.27

# Machine Learning
torch>=2.1.0
torchvision>=0.16.0
transformers>=4.35.0
scikit-learn>=1.3.0

# Data processing
pandas>=2.1.0
numpy>=1.24.0

# Monitoring & Logging
prometheus-client>=0.18.0
structlog>=23.2.0

# Development tools
pytest>=7.4.0
pytest-asyncio>=0.21.0
black>=23.9.0
flake8>=6.1.0
"""
    
    try:
        with open("requirements.txt", 'w') as f:
            f.write(requirements_content)
        logger.info("✓ Created requirements.txt")
        return True
    except Exception as e:
        logger.error(f"✗ Failed to create requirements.txt: {e}")
        return False

def create_startup_scripts():
    """Create startup scripts for different platforms"""
    logger.info("Creating startup scripts...")
    
    scripts = {
        # Windows batch script
        "start_dashboard.bat": """@echo off
echo Starting Admin Training Dashboard...

REM Activate virtual environment if it exists
if exist venv\\Scripts\\activate.bat (
    call venv\\Scripts\\activate.bat
    echo Activated virtual environment
)

REM Start the API server
echo Starting API server on http://localhost:8000
python -m uvicorn api.main:app --host 0.0.0.0 --port 8000 --reload

pause
""",
        
        # Linux/macOS shell script
        "start_dashboard.sh": """#!/bin/bash
echo "Starting Admin Training Dashboard..."

# Activate virtual environment if it exists
if [ -d "venv" ]; then
    source venv/bin/activate
    echo "Activated virtual environment"
fi

# Start the API server
echo "Starting API server on http://localhost:8000"
python -m uvicorn api.main:app --host 0.0.0.0 --port 8000 --reload
""",
        
        # Development setup script
        "setup_dev.bat": """@echo off
echo Setting up development environment...

REM Create virtual environment
python -m venv venv
call venv\\Scripts\\activate.bat

REM Install dependencies
pip install --upgrade pip
pip install -r requirements.txt

REM Install Redis (if not installed)
echo.
echo Checking Redis installation...
redis-server --version >nul 2>&1
if %errorlevel% neq 0 (
    echo Redis not found. Please install Redis:
    echo   Download from: https://github.com/microsoftarchive/redis/releases
    echo   Or use chocolatey: choco install redis-64
    pause
)

REM Initialize database
python database\\migrations.py --all

echo.
echo Development environment setup complete!
echo.
echo Next steps:
echo   1. Start Redis: redis-server
echo   2. Run full system: start_full_system.bat
echo   3. Or start API only: start_dashboard.bat
pause
""",
        
        # Development setup script for Linux/macOS
        "setup_dev.sh": """#!/bin/bash
echo "Setting up development environment..."

# Create virtual environment
python -m venv venv
source venv/bin/activate

# Install dependencies
pip install --upgrade pip
pip install -r requirements.txt

# Check Redis installation
echo ""
echo "Checking Redis installation..."
if ! command -v redis-server &> /dev/null; then
    echo "Redis not found. Please install Redis:"
    echo "  Ubuntu/Debian: sudo apt install redis-server"
    echo "  macOS: brew install redis"
    echo "  CentOS/RHEL: sudo yum install redis"
    read -p "Press enter to continue..."
fi

# Initialize database
python database/migrations.py --all

echo ""
echo "Development environment setup complete!"
echo ""
echo "Next steps:"
echo "  1. Start Redis: redis-server"
echo "  2. Run full system: ./start_full_system.sh"
echo "  3. Or start API only: ./start_dashboard.sh"
""",
        
        # Docker Compose file
        "docker-compose.yml": """version: '3.8'

services:
  api:
    build: .
    ports:
      - "8000:8000"
    environment:
      - DATABASE_URL=postgresql://postgres:password@db:5432/training_dashboard
      - REDIS_URL=redis://redis:6379/0
    volumes:
      - ./training_data:/app/training_data
      - ./models:/app/models
      - ./logs:/app/logs
    depends_on:
      - db
      - redis

  db:
    image: postgres:15
    environment:
      - POSTGRES_DB=training_dashboard
      - POSTGRES_USER=postgres
      - POSTGRES_PASSWORD=password
    volumes:
      - postgres_data:/var/lib/postgresql/data
    ports:
      - "5432:5432"

  redis:
    image: redis:7-alpine
    ports:
      - "6379:6379"

  celery:
    build: .
    command: celery -A training.celery_app worker --loglevel=info
    environment:
      - DATABASE_URL=postgresql://postgres:password@db:5432/training_dashboard
      - REDIS_URL=redis://redis:6379/0
    volumes:
      - ./training_data:/app/training_data
      - ./models:/app/models
      - ./logs:/app/logs
    depends_on:
      - db
      - redis

volumes:
  postgres_data:
""",
        
        # Dockerfile
        "Dockerfile": """FROM python:3.11-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \\
    libgl1-mesa-glx \\
    libglib2.0-0 \\
    libsm6 \\
    libxext6 \\
    libxrender-dev \\
    libgomp1 \\
    libglib2.0-0 \\
    && rm -rf /var/lib/apt/lists/*

# Copy requirements and install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY . .

# Create necessary directories
RUN mkdir -p training_data models logs uploads config

# Expose port
EXPOSE 8000

# Run the application
CMD ["uvicorn", "api.main:app", "--host", "0.0.0.0", "--port", "8000"]
"""
    }
    
    for file_path, content in scripts.items():
        try:
            with open(file_path, 'w') as f:
                f.write(content)
            
            # Make shell scripts executable on Unix-like systems
            if file_path.endswith('.sh'):
                os.chmod(file_path, 0o755)
            
            logger.info(f"✓ Created {file_path}")
        except Exception as e:
            logger.error(f"✗ Failed to create {file_path}: {e}")
            return False
    
    return True

def create_readme():
    """Create comprehensive README file"""
    logger.info("Creating README.md...")
    
    readme_content = """# Admin Training Dashboard & User Portal

Enterprise-grade multimodal machine learning training and dataset management system with role-based access control and subscription management.

## 🚀 Features

### Admin Training Dashboard
- **File Upload & Routing**: Drag-and-drop interface with automatic media type detection
- **Dataset Management**: Create, organize, and manage multimodal datasets
- **Training Orchestration**: Launch and monitor training jobs with real-time progress
- **Taxonomy Management**: Versioned medical taxonomy with internal/external body classification
- **User Management**: Complete RBAC system with role and subscription management

### User Portal
- **Role-Based Access**: Different interfaces for Admin, Doctor, Student, and General users
- **Subscription Plans**: FREE, BASIC, PRO, and ENTERPRISE tiers with feature gating
- **Inference Tools**: Run inference on trained models with quota management
- **Training History**: View and manage training experiments and results

### Core Technologies
- **Backend**: FastAPI with SQLAlchemy ORM
- **Database**: PostgreSQL with SQLite support for development
- **Authentication**: JWT with role-based permissions
- **File Processing**: Automatic media type detection and routing
- **Training**: Integration with existing PyTorch training infrastructure
- **Monitoring**: Real-time training progress and system metrics

## 📋 Requirements

- Python 3.11+
- PostgreSQL (or SQLite for development)
- Redis (for background tasks)
- GPU support (optional, for training)

## 🛠️ Quick Start

### Option 1: Automated Setup

1. **Run the setup script**:
   ```bash
   python setup_dashboard.py --full-setup
   ```

2. **Start the development server**:
   ```bash
   # Windows
   start_dashboard.bat
   
   # Linux/macOS
   ./start_dashboard.sh
   ```

### Option 2: Manual Setup

1. **Clone and navigate to the project**:
   ```bash
   cd multimodal_comparator
   ```

2. **Create virtual environment**:
   ```bash
   python -m venv venv
   
   # Windows
   venv\\Scripts\\activate
   
   # Linux/macOS
   source venv/bin/activate
   ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Initialize database**:
   ```bash
   python database/migrations.py --all
   ```

5. **Start the API server**:
   ```bash
   uvicorn api.main:app --host 0.0.0.0 --port 8000 --reload
   ```

### Option 3: Docker

1. **Start with Docker Compose**:
   ```bash
   docker-compose up -d
   ```

## 🌐 API Endpoints

### Authentication
- `POST /auth/login` - User login
- `POST /auth/refresh` - Refresh access token

### User Management
- `GET /me` - Get current user info
- `GET /me/stats` - Get user statistics
- `GET /me/quotas` - Get quota status

### Dataset Management
- `POST /admin/datasets` - Create dataset
- `GET /admin/datasets` - List datasets
- `GET /admin/datasets/{id}` - Get dataset details
- `PUT /admin/datasets/{id}` - Update dataset
- `DELETE /admin/datasets/{id}` - Delete dataset

### File Upload & Routing
- `POST /admin/uploads` - Upload single file
- `POST /admin/route` - Batch route files

### Training Jobs
- `POST /admin/training/jobs` - Create training job
- `GET /admin/training/jobs` - List training jobs
- `GET /admin/training/jobs/{id}` - Get job details
- `PUT /admin/training/jobs/{id}` - Update job status
- `DELETE /admin/training/jobs/{id}` - Cancel job

### Taxonomy Management
- `GET /admin/taxonomy` - Get current taxonomy
- `PUT /admin/taxonomy` - Update taxonomy (admin only)
- `POST /admin/taxonomy/search` - Search taxonomy labels

## 📊 User Roles & Permissions

### ADMIN
- Full system access
- Manage users, datasets, and training jobs
- Configure taxonomy and system settings
- Access audit logs

### DOCTOR  
- Upload clinical data
- Create and manage own datasets
- Run inference and limited training
- Access medical data categories

### STUDENT
- View permitted datasets
- Run limited inference
- Access educational features
- No production training access

### USER
- Basic inference access only
- View public datasets
- Limited quotas

## 💰 Subscription Plans

### FREE
- 1 dataset, 100 files, 2 training jobs/month
- 100 inference requests/day
- 1 GB storage, 1 GPU hour/month

### BASIC ($29.99/month)
- 5 datasets, 1K files, 10 training jobs/month  
- 1K inference requests/day
- 10 GB storage, 10 GPU hours/month

### PRO ($99.99/month)
- 20 datasets, 10K files, 50 training jobs/month
- 10K inference requests/day
- 100 GB storage, 100 GPU hours/month
- Priority support, API access

### ENTERPRISE ($499.99/month)
- Unlimited access
- Custom models and integrations
- Dedicated support with SLA
- On-premise deployment options

## 🏗️ Architecture

```
multimodal_comparator/
├── api/                    # FastAPI application
│   ├── main.py            # Main API application
│   ├── schemas.py         # Pydantic models
│   └── dependencies.py    # API dependencies
├── core/                  # Core business logic
│   ├── taxonomy.py        # Taxonomy management
│   ├── file_router.py     # File routing and detection
│   ├── data_splitter.py   # Data splitting logic
│   └── rbac.py           # Role-based access control
├── database/              # Database layer
│   ├── models.py         # SQLAlchemy models
│   ├── config.py         # Database configuration
│   └── migrations.py     # Migration scripts
├── training_data/         # Organized training data
│   ├── images/           # Image datasets
│   ├── text/             # Text datasets
│   ├── audio/            # Audio datasets
│   └── video/            # Video datasets
└── models/               # Trained model artifacts
```

## 🔧 Configuration

Environment variables:
- `DATABASE_URL` - Database connection string
- `SECRET_KEY` - Application secret key
- `JWT_SECRET_KEY` - JWT signing key
- `REDIS_URL` - Redis connection for Celery
- `MAX_FILE_SIZE_MB` - Maximum upload file size

## 🧪 Testing

```bash
# Run all tests
pytest

# Run specific test categories
pytest tests/unit/
pytest tests/integration/
pytest tests/e2e/

# Run with coverage
pytest --cov=.
```

## 📚 API Documentation

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## 🔍 Monitoring

- **Health Check**: http://localhost:8000/health
- **Metrics**: http://localhost:9090/metrics (if enabled)
- **Training Monitor**: http://localhost:8080 (when running)

## 🚀 Deployment

### Development
```bash
uvicorn api.main:app --host 0.0.0.0 --port 8000 --reload
```

### Production
```bash
# With Gunicorn
gunicorn api.main:app -w 4 -k uvicorn.workers.UvicornWorker --bind 0.0.0.0:8000

# With Docker
docker-compose up -d --scale api=3
```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License.

## 🔗 Related Projects

- [Multimodal Training System](./TRAINING_GUIDE.md) - Core training infrastructure
- [Original Multimodal Comparator](./README_ORIGINAL.md) - Base comparison system

## 📞 Support

- Documentation: `/docs`
- Issues: GitHub Issues
- Enterprise Support: Available with PRO/ENTERPRISE plans

---

**Built with ❤️ for the medical AI community**
"""
    
    try:
        with open("README_DASHBOARD.md", 'w') as f:
            f.write(readme_content)
        logger.info("✓ Created README_DASHBOARD.md")
        return True
    except Exception as e:
        logger.error(f"✗ Failed to create README: {e}")
        return False

def main():
    """Main setup function"""
    parser = argparse.ArgumentParser(description='Setup Admin Training Dashboard')
    parser.add_argument('--deps', action='store_true', help='Install dependencies')
    parser.add_argument('--dirs', action='store_true', help='Create directory structure')
    parser.add_argument('--db', action='store_true', help='Initialize database')
    parser.add_argument('--config', action='store_true', help='Create configuration files')
    parser.add_argument('--scripts', action='store_true', help='Create startup scripts')
    parser.add_argument('--readme', action='store_true', help='Create README file')
    parser.add_argument('--full-setup', action='store_true', help='Perform complete setup')
    
    args = parser.parse_args()
    
    if args.full_setup:
        args.dirs = args.db = args.config = args.scripts = args.readme = True
        # Don't auto-install deps in full setup to avoid conflicts
    
    success = True
    
    try:
        logger.info("🚀 Starting Admin Training Dashboard setup...")
        
        if args.deps:
            success &= install_dependencies()
        
        if args.dirs:
            success &= create_directory_structure()
        
        if args.config:
            success &= create_config_files()
            success &= create_requirements_file()
        
        if args.scripts:
            success &= create_startup_scripts()
        
        if args.readme:
            success &= create_readme()
        
        if args.db:
            success &= create_taxonomy_file()
            success &= initialize_database()
        
        if success:
            logger.info("\n🎉 Setup completed successfully!")
            logger.info("\nNext steps:")
            logger.info("1. Install dependencies: pip install -r requirements.txt")
            logger.info("2. Configure environment: Edit .env file")
            logger.info("3. Start server: python -m uvicorn api.main:app --reload")
            logger.info("4. Visit: http://localhost:8000/docs")
        else:
            logger.error("\n❌ Setup completed with errors. Check logs above.")
            return 1
    
    except KeyboardInterrupt:
        logger.info("\n⏹️ Setup interrupted by user")
        return 1
    except Exception as e:
        logger.error(f"\n💥 Setup failed with error: {e}")
        return 1
    
    return 0

if __name__ == "__main__":
    exit(main())