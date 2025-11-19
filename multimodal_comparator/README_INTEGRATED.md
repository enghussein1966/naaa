# 🏥 Medical AI Integrated System

A comprehensive medical AI platform that integrates frontend, backend, and machine learning modules with RESTful APIs for seamless communication.

## 🏗️ System Architecture

### **Service Components**

| Service | Port | Description | Technology |
|---------|------|-------------|------------|
| **API Gateway** | 8080 | Main entry point, routes requests | Flask |
| **ML Models Service** | 5001 | MedFusionNet & ML models | Flask + scikit-learn |
| **Flask Backend** | 5000 | Original backend service | Flask + SQLAlchemy |
| **FastAPI Clinical** | 8000 | Clinical system | FastAPI + PostgreSQL |
| **Frontend** | 3000 | React/Vite application | React + TypeScript |
| **PostgreSQL** | 5432 | Primary database | PostgreSQL |
| **Redis** | 6379 | Caching & sessions | Redis |

### **API Endpoints**

#### **Authentication**
- `POST /api/auth/login` - User login
- `POST /api/auth/register` - User registration

#### **Predictions**
- `POST /api/predict` - ML model predictions
- `POST /api/predict/clinical` - Clinical predictions

#### **Patient Management**
- `GET /api/patients` - Get all patients
- `GET /api/patients/{id}` - Get specific patient

#### **Model Management**
- `GET /api/model/performance` - Model performance metrics
- `POST /api/model/retrain` - Retrain models

#### **Analytics**
- `GET /api/analytics/statistics` - System statistics

#### **Health Check**
- `GET /api/health` - System health status

## 🚀 Quick Start

### **Prerequisites**
- Python 3.11+
- Node.js 18+
- Docker & Docker Compose
- PostgreSQL (optional, SQLite used by default)

### **Option 1: Docker Compose (Recommended)**

```bash
# Clone the repository
git clone <repository-url>
cd medical-ai-system

# Set environment variables
export SECRET_KEY="your-secret-key-here"
export REDIS_PASSWORD="your-redis-password"

# Start all services
docker-compose up -d

# Check service status
docker-compose ps
```

### **Option 2: Manual Setup**

```bash
# Install Python dependencies
pip install -r requirements_integrated.txt

# Install Node.js dependencies
cd my-app
npm install

# Start services using the service manager
python start_services.py start
```

### **Option 3: Individual Service Start**

```bash
# Start Flask Backend
python app.py

# Start FastAPI Clinical System
cd clinical_system
uvicorn app:app --host 0.0.0.0 --port 8000

# Start ML Models Service
python ml_models_service.py

# Start API Gateway
python api_gateway.py

# Start Frontend (in another terminal)
cd my-app
npm run dev
```

## 📊 Service Management

### **Using the Service Manager**

```bash
# Interactive mode
python start_services.py

# Start all services
python start_services.py start

# Check service status
python start_services.py status

# Check health
python start_services.py health

# Stop all services
python start_services.py stop
```

### **Using Docker Compose**

```bash
# Start all services
docker-compose up -d

# View logs
docker-compose logs -f

# Stop all services
docker-compose down

# Restart specific service
docker-compose restart api-gateway
```

## 🔧 Configuration

### **Environment Variables**

Create a `.env` file in the root directory:

```env
# Security
SECRET_KEY=your-secret-key-here

# Database
DATABASE_URL=postgresql://postgres:password@localhost:5432/medical_ai

# Redis
REDIS_HOST=localhost
REDIS_PORT=6379
REDIS_PASSWORD=your-redis-password

# API URLs
FLASK_BACKEND_URL=http://localhost:5000
FASTAPI_CLINICAL_URL=http://localhost:8000
ML_MODELS_URL=http://localhost:5001

# Frontend
VITE_API_URL=http://localhost:8080/api
```

### **Service Configuration**

Each service can be configured independently:

- **API Gateway**: `api_gateway.py` - Service routing and authentication
- **ML Models**: `ml_models_service.py` - Model configuration and training
- **Flask Backend**: `app.py` - Database models and endpoints
- **FastAPI Clinical**: `clinical_system/app.py` - Clinical system endpoints

## 🧪 Testing the Integration

### **Health Check**

```bash
# Check all services
curl http://localhost:8080/api/health
```

### **Authentication Test**

```bash
# Register a user
curl -X POST http://localhost:8080/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{"email": "test@example.com", "password": "password123", "name": "Test User"}'

# Login
curl -X POST http://localhost:8080/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email": "test@example.com", "password": "password123"}'
```

### **Prediction Test**

```bash
# Get token from login response
TOKEN="your-jwt-token-here"

# Make prediction
curl -X POST http://localhost:8080/api/predict \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $TOKEN" \
  -d '{
    "features": {
      "age": 45,
      "glucose": 120,
      "bmi": 28.5,
      "blood_pressure": 140,
      "smoking": false,
      "family_history": true,
      "gender": 1,
      "exercise_frequency": 2
    },
    "model": "logistic_regression"
  }'
```

## 📈 Monitoring

### **Prometheus Metrics**

- **API Gateway**: `http://localhost:8080/metrics`
- **ML Models**: `http://localhost:5001/metrics`
- **FastAPI Clinical**: `http://localhost:8000/metrics`

### **Grafana Dashboard**

Access Grafana at `http://localhost:3001` with:
- Username: `admin`
- Password: `admin` (or set via `GRAFANA_PASSWORD`)

### **Service Logs**

```bash
# Docker logs
docker-compose logs -f [service-name]

# Direct logs (if running manually)
tail -f logs/[service-name].log
```

## 🔒 Security

### **Authentication**

- JWT-based authentication
- Token expiration and refresh
- Role-based access control (RBAC)

### **Data Protection**

- HTTPS/TLS encryption
- Database encryption
- Secure session management

### **API Security**

- Rate limiting
- Input validation
- CORS configuration
- SQL injection prevention

## 🚀 Deployment

### **Production Deployment**

```bash
# Build production images
docker-compose -f docker-compose.prod.yml build

# Deploy with production settings
docker-compose -f docker-compose.prod.yml up -d
```

### **Kubernetes Deployment**

```bash
# Apply Kubernetes manifests
kubectl apply -f k8s/

# Check deployment status
kubectl get pods -n medical-ai
```

## 🐛 Troubleshooting

### **Common Issues**

1. **Service won't start**
   - Check port availability
   - Verify dependencies are installed
   - Check log files

2. **Database connection issues**
   - Verify database is running
   - Check connection string
   - Ensure database exists

3. **Authentication problems**
   - Verify JWT secret key
   - Check token expiration
   - Validate user credentials

### **Debug Mode**

```bash
# Enable debug logging
export LOG_LEVEL=DEBUG

# Start services with debug
python start_services.py start --debug
```

## 📚 API Documentation

### **Interactive Documentation**

- **FastAPI Clinical**: `http://localhost:8000/docs`
- **API Gateway**: `http://localhost:8080/docs` (if enabled)

### **OpenAPI Specification**

- **FastAPI Clinical**: `http://localhost:8000/openapi.json`
- **API Gateway**: `http://localhost:8080/openapi.json`

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🆘 Support

For support and questions:
- Create an issue on GitHub
- Check the documentation
- Review the troubleshooting guide 