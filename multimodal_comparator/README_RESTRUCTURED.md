# 🚀 Multimodal Comparator - Clean Architecture

A modern, production-ready multimodal AI comparison platform with a clean layered architecture.

## 📋 Architecture Overview

### ✅ **Frontend Layer** (React + TypeScript)
```
frontend/
├── src/
│   ├── components/     # UI components (Button, Input, Layout, Modal)
│   ├── pages/          # Page components (Dashboard, Login, Files)
│   ├── services/       # API clients (auth, files, comparisons)
│   ├── stores/         # Zustand state management
│   ├── hooks/          # Custom React hooks
│   ├── utils/          # Utility functions
│   ├── types/          # TypeScript definitions
│   ├── constants/      # Application constants
│   └── assets/         # Static resources
├── package.json
├── vite.config.ts
└── tsconfig.json
```

### ✅ **Backend Layer** (FastAPI + Clean Architecture)
```
backend/
├── api_main.py         # FastAPI entry point
├── core/               # Core utilities
│   ├── config/         # Settings and environment
│   ├── security/       # JWT, RBAC, permissions
│   └── database/       # ORM session management
├── api/                # API routers
│   └── routers/        # Auth, users, files, comparisons, training
├── database/           # Database models
│   └── models.py       # SQLAlchemy models
├── services/           # Business logic
└── requirements.txt    # Python dependencies
```

### ✅ **Database Layer** (SQLAlchemy + Modern Models)
- **Users & Roles**: Authentication and RBAC system
- **Files & Comparisons**: Media file management and analysis
- **Training Jobs & Models**: ML model training and deployment
- **Audit Logs**: Comprehensive activity tracking

## 🚀 Quick Start

### 1. **Development Setup**
```bash
# Clone and navigate
git clone <repository>
cd multimodal_comparator

# Start backend (Windows)
start.bat

# Start backend (Linux/Mac)
chmod +x start.sh
./start.sh
```

### 2. **Build Frontend for Production**
```bash
# Windows
build_frontend.bat

# Linux/Mac
chmod +x build_frontend.sh
./build_frontend.sh
```

### 3. **Access Application**
- **Frontend**: http://localhost:8000 (served by backend)
- **API Docs**: http://localhost:8000/api/docs
- **Health Check**: http://localhost:8000/api/health

## 🐳 Production Deployment

### Docker Compose
```bash
# Build and start all services
docker-compose up -d

# With Nginx (production)
docker-compose --profile production up -d

# Stop services
docker-compose down
```

### Services:
- **API**: FastAPI backend (port 8000)
- **Database**: PostgreSQL (port 5432)
- **Cache**: Redis (port 6379)
- **Proxy**: Nginx (ports 80/443) - production only

## 🔧 Configuration

### Environment Variables (.env)
```bash
# Copy example configuration
cp .env.example .env

# Edit configuration
nano .env
```

### Key Settings:
- `DATABASE_URL`: Database connection string
- `SECRET_KEY`: JWT signing key (change in production!)
- `CORS_ORIGINS`: Allowed frontend URLs
- `UPLOAD_DIR`: File upload directory
- `DEBUG`: Enable/disable debug mode

## 🏗️ Technical Stack

### Frontend
- **React 18** with TypeScript
- **Vite** for build tooling
- **Tailwind CSS** for styling
- **Zustand** for state management
- **React Query** for data fetching
- **React Router** for navigation

### Backend
- **FastAPI** with Python 3.9+
- **SQLAlchemy 2.0** ORM
- **Alembic** for migrations
- **JWT** authentication
- **RBAC** permissions system
- **Pydantic** for validation

### Database
- **PostgreSQL** (production)
- **SQLite** (development)
- **Redis** (caching)

### DevOps
- **Docker** containerization
- **Nginx** reverse proxy
- **Uvicorn** ASGI server

## 🔐 Security Features

- **JWT Access & Refresh Tokens**
- **Role-Based Access Control (RBAC)**
- **Password Hashing** (bcrypt)
- **CORS Protection**
- **Rate Limiting** (Nginx)
- **Security Headers**
- **Input Validation**
- **Audit Logging**

## 📊 Key Features

### User Management
- User registration and authentication
- Role-based permissions (Admin, Moderator, User, Viewer)
- Profile management
- Activity audit logs

### File Management
- Multi-format file upload (images, videos, audio, text)
- File processing and validation
- Metadata extraction
- Thumbnail generation
- Progress tracking

### AI Comparisons
- Multiple comparison algorithms
- Batch processing
- Real-time progress updates
- Results visualization
- Export capabilities

### Model Training
- Custom model training jobs
- Progress monitoring
- Metrics tracking
- Model versioning
- Deployment management

## 🚦 API Endpoints

### Authentication
- `POST /api/auth/register` - User registration
- `POST /api/auth/login` - User login
- `POST /api/auth/refresh` - Token refresh
- `GET /api/auth/me` - Current user info

### Files
- `GET /api/files` - List files
- `POST /api/files/upload` - Upload file
- `GET /api/files/{id}` - Get file details
- `DELETE /api/files/{id}` - Delete file

### Users (Admin)
- `GET /api/users` - List all users
- `GET /api/users/{id}` - Get user details
- `PUT /api/users/{id}` - Update user
- `DELETE /api/users/{id}` - Delete user

### Health
- `GET /api/health` - Basic health check
- `GET /api/health/detailed` - Detailed system info

## 🧪 Development

### Backend Development
```bash
cd backend

# Install dependencies
pip install -r requirements.txt

# Run development server
uvicorn api_main:app --reload

# Run tests
pytest
```

### Frontend Development
```bash
cd frontend

# Install dependencies
npm install

# Run development server
npm run dev

# Build for production
npm run build

# Type checking
npm run type-check
```

## 📁 Project Structure Benefits

### ✅ **Clean Separation**
- Frontend and backend are completely decoupled
- Clear responsibility boundaries
- Independent deployment capabilities

### ✅ **Scalability**
- Microservice-ready architecture
- Horizontal scaling support
- Load balancer friendly

### ✅ **Maintainability**
- Modular component structure
- Consistent coding patterns
- Comprehensive documentation

### ✅ **Security**
- JWT-based authentication
- Role-based access control
- Input validation at all layers
- Audit trail for all actions

### ✅ **Developer Experience**
- Fast development setup
- Hot reload for both frontend and backend
- Comprehensive error handling
- API documentation with OpenAPI/Swagger

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

---

**Built with ❤️ using modern web technologies and clean architecture principles.**