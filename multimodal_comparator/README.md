# Multimodal Comparator

🚀 **Advanced Multimodal Content Comparison System** - A production-ready web application for comparing and analyzing multimedia content using cutting-edge AI technologies.

[![Python 3.9+](https://img.shields.io/badge/python-3.9+-blue.svg)](https://www.python.org/downloads/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.104+-green.svg)](https://fastapi.tiangolo.com/)
[![React 18](https://img.shields.io/badge/React-18.2+-blue.svg)](https://reactjs.org/)
[![TypeScript](https://img.shields.io/badge/TypeScript-5.2+-blue.svg)](https://www.typescriptlang.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

## 🌟 Features

### 🎯 Core Capabilities
- **🖼️ Image Analysis**: Advanced computer vision for image similarity detection
- **🎥 Video Processing**: Frame-by-frame video content analysis
- **🎵 Audio Comparison**: Spectral analysis and audio fingerprinting
- **📄 Text Analysis**: NLP-powered semantic text comparison
- **🔍 Cross-Modal Search**: Find similar content across different media types

### 🛠️ Technical Features
- **⚡ Real-time Processing**: Asynchronous processing with WebSocket updates
- **🔐 Secure Authentication**: JWT-based auth with role-based access control
- **📊 Interactive Dashboard**: Real-time analytics and comparison results
- **🐳 Docker Ready**: Full containerization with Docker Compose
- **📱 Responsive UI**: Modern React frontend with TypeScript
- **🗄️ Scalable Database**: SQLAlchemy with Alembic migrations
- **🚀 Production Ready**: Comprehensive logging, monitoring, and error handling

## 🏗️ Architecture

### 🎨 Frontend (React + TypeScript)
```
frontend/
├── src/
│   ├── components/     # Reusable UI components
│   ├── pages/          # Application pages
│   ├── stores/         # Zustand state management
│   ├── services/       # API communication
│   ├── hooks/          # Custom React hooks
│   └── utils/          # Helper functions
├── public/             # Static assets
└── dist/              # Production build
```

### ⚙️ Backend (FastAPI + Python)
```
backend/
├── api/
│   ├── routers/        # API route handlers
│   └── main.py         # FastAPI application
├── core/
│   ├── config.py       # Configuration management
│   ├── database/       # Database setup
│   └── security.py     # Authentication & authorization
├── database/
│   └── models.py       # SQLAlchemy models
├── services/           # Business logic
└── tests/             # Unit and integration tests
```

### 🗄️ Database Schema
- **Users & Authentication**: Role-based access control
- **File Management**: Metadata, versioning, and storage
- **Comparison Jobs**: Processing status and results
- **Training Pipeline**: ML model management
- **Audit Logging**: Complete activity tracking

## 🚀 Quick Start

### 📋 Prerequisites
- **Python 3.9+**
- **Node.js 18+**
- **Git**
- **Docker** (optional, recommended)

### 🔧 Installation

#### 1️⃣ Clone the Repository
```bash
git clone https://github.com/yourusername/multimodal-comparator.git
cd multimodal-comparator
```

#### 2️⃣ Environment Setup
```bash
# Copy environment template
cp .env.example .env

# Edit .env file with your configuration
# Set DATABASE_URL, SECRET_KEY, etc.
```

#### 3️⃣ Backend Setup
```bash
# Install Python dependencies
cd backend
pip install -r requirements.txt

# Initialize database
alembic upgrade head

# Start backend server
python -m api_main
```

#### 4️⃣ Frontend Setup
```bash
# Install Node.js dependencies
cd frontend
npm install

# Start development server
npm run dev

# Or build for production
npm run build
```

### 🐳 Docker Deployment (Recommended)

```bash
# Start all services
docker-compose up -d

# View logs
docker-compose logs -f

# Stop services
docker-compose down
```

## 📖 API Documentation

Once the backend is running, visit:
- **Interactive API Docs**: http://localhost:8000/api/docs
- **Alternative Docs**: http://localhost:8000/api/redoc
- **Health Check**: http://localhost:8000/api/health

### 🔑 Authentication Endpoints
```
POST /api/auth/register     # User registration
POST /api/auth/login        # User login
POST /api/auth/refresh      # Token refresh
GET  /api/auth/me          # Current user info
```

### 📁 File Management Endpoints
```
POST /api/files/upload      # Upload files
GET  /api/files            # List user files
GET  /api/files/{id}       # Get file details
DELETE /api/files/{id}     # Delete file
```

### 🔍 Comparison Endpoints
```
POST /api/comparisons      # Create comparison job
GET  /api/comparisons      # List comparisons
GET  /api/comparisons/{id} # Get comparison results
```

## 🎨 Frontend Features

### 📊 Dashboard
- **Real-time Statistics**: File uploads, comparison jobs, system health
- **Recent Activity**: Latest comparisons and uploads
- **Quick Actions**: Upload files, start comparisons

### 🔍 Comparison Interface
- **Drag & Drop Upload**: Intuitive file upload experience
- **Progress Tracking**: Real-time job progress with WebSocket updates
- **Result Visualization**: Interactive charts and similarity matrices
- **Export Options**: Download results in multiple formats

### 👤 User Management
- **Profile Management**: Update personal information
- **Security Settings**: Change password, manage sessions
- **Admin Panel**: User management (admin only)

## 🧪 Testing

### Backend Tests
```bash
cd backend
pytest tests/
```

### Frontend Tests
```bash
cd frontend
npm test
```

### Integration Tests
```bash
# Run full test suite
python -m pytest tests/integration/
```

## 🔧 Configuration

### Environment Variables
```bash
# Database
DATABASE_URL=sqlite:///data/multimodal_comparator.db

# Security
SECRET_KEY=your-super-secret-key
ACCESS_TOKEN_EXPIRE_MINUTES=30

# API Configuration
HOST=0.0.0.0
PORT=8000
DEBUG=true

# CORS
CORS_ORIGINS=http://localhost:3000,http://localhost:5173

# File Upload
MAX_FILE_SIZE=524288000  # 500MB
UPLOAD_DIR=uploads
```

### Database Configuration
- **Development**: SQLite (default)
- **Production**: PostgreSQL (recommended)
- **Migration**: Alembic for database versioning

## 🚀 Deployment

### 🐳 Docker Production
```bash
# Build and deploy
docker-compose -f docker-compose.prod.yml up -d

# Scale services
docker-compose -f docker-compose.prod.yml up -d --scale api=3
```

### ☁️ Cloud Deployment
- **AWS**: ECS, RDS, S3 integration ready
- **Azure**: Container Instances, SQL Database
- **GCP**: Cloud Run, Cloud SQL
- **Heroku**: Procfile included

## 🤝 Contributing

We welcome contributions! Please follow these steps:

1. **Fork** the repository
2. **Create** a feature branch (`git checkout -b feature/amazing-feature`)
3. **Commit** your changes (`git commit -m 'Add amazing feature'`)
4. **Push** to the branch (`git push origin feature/amazing-feature`)
5. **Open** a Pull Request

### 📝 Development Guidelines
- Follow PEP 8 for Python code
- Use ESLint/Prettier for TypeScript/React
- Write tests for new features
- Update documentation as needed

## 📚 Documentation

- **[API Reference](docs/api.md)**: Complete API documentation
- **[Development Guide](docs/development.md)**: Setup and development workflow
- **[Deployment Guide](docs/deployment.md)**: Production deployment instructions
- **[Architecture Overview](docs/architecture.md)**: System design and components

## 🛡️ Security

- **Authentication**: JWT with refresh tokens
- **Authorization**: Role-based access control (RBAC)
- **Input Validation**: Comprehensive request validation
- **Rate Limiting**: API endpoint protection
- **CORS**: Configurable cross-origin resource sharing
- **File Upload**: Secure file handling with type validation

## 📈 Performance

- **Async Processing**: Non-blocking file processing
- **Database Optimization**: Indexed queries and connection pooling
- **Caching**: Redis integration for improved performance
- **CDN Ready**: Static asset optimization
- **Monitoring**: Built-in health checks and metrics

## 🔧 Troubleshooting

### Common Issues

#### Backend Won't Start
```bash
# Check Python version
python --version

# Install dependencies
pip install -r backend/requirements.txt

# Check database connection
python -c "from backend.core.database import engine; print('DB OK')"
```

#### Frontend Build Fails
```bash
# Clear cache
npm cache clean --force

# Reinstall dependencies
rm -rf node_modules package-lock.json
npm install
```

#### Docker Issues
```bash
# Rebuild containers
docker-compose down
docker-compose build --no-cache
docker-compose up -d
```

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- **FastAPI**: High-performance Python web framework
- **React**: User interface library
- **SQLAlchemy**: Python SQL toolkit
- **Vite**: Next-generation frontend tooling
- **Docker**: Containerization platform

## 📞 Support

- **Issues**: [GitHub Issues](https://github.com/yourusername/multimodal-comparator/issues)
- **Discussions**: [GitHub Discussions](https://github.com/yourusername/multimodal-comparator/discussions)
- **Email**: support@multimodal-comparator.com

---

<div align="center">

**⭐ Star this repository if you find it helpful!**

Made with ❤️ by [Your Name](https://github.com/yourusername)

</div>