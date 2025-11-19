# Medical AI System - Production Deployment Guide

## 🎯 Overview

This is a comprehensive, production-ready medical AI system that integrates multiple services:

- **Frontend**: React-based user interface with TypeScript
- **API Gateway**: Unified entry point for all API requests
- **Flask Backend**: Traditional REST API service
- **FastAPI Clinical System**: Modern clinical data management
- **ML Models Service**: Machine learning prediction engine
- **Database**: PostgreSQL with Redis caching
- **Monitoring**: Prometheus + Grafana

## 🚀 Quick Start

### Prerequisites

Ensure you have the following installed:

```bash
# Required software
- Python 3.8+
- Node.js 16+
- Docker & Docker Compose
- Git

# Check installations
python --version
node --version
docker --version
docker-compose --version
```

### Option 1: Automated Production Deployment

```bash
# Clone the repository
git clone <repository-url>
cd azzoz

# Run automated production deployment
python production_deployment.py

# Or check prerequisites only
python production_deployment.py --check-only
```

### Option 2: Manual Production Startup

```bash
# Setup environment
python start_production.py

# This will:
# 1. Check all dependencies
# 2. Setup environment variables
# 3. Start all services in correct order
# 4. Run connectivity tests
# 5. Keep services running
```

### Option 3: Docker Compose Deployment

```bash
# Build and start all services
docker-compose up -d

# View logs
docker-compose logs -f

# Stop services
docker-compose down
```

## 📋 Service Architecture

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Frontend      │    │   API Gateway   │    │   Flask Backend │
│   (React)       │◄──►│   (Flask)       │◄──►│   (Flask)       │
│   Port: 5173    │    │   Port: 8080    │    │   Port: 5000    │
└─────────────────┘    └─────────────────┘    └─────────────────┘
                                │
                                ▼
                       ┌─────────────────┐    ┌─────────────────┐
                       │ FastAPI Clinical│    │  ML Models      │
                       │ (FastAPI)       │    │  Service        │
                       │ Port: 8000      │    │  Port: 5001     │
                       └─────────────────┘    └─────────────────┘
                                │                       │
                                ▼                       ▼
                       ┌─────────────────┐    ┌─────────────────┐
                       │   PostgreSQL    │    │     Redis       │
                       │   Port: 5432    │    │   Port: 6379    │
                       └─────────────────┘    └─────────────────┘
```

## 🌐 Access URLs

Once deployed, access the system at:

| Service | URL | Description |
|---------|-----|-------------|
| **Frontend** | http://localhost:5173 | Main user interface |
| **API Gateway** | http://localhost:8080 | Unified API endpoint |
| **Flask Backend** | http://localhost:5000 | Traditional REST API |
| **FastAPI Clinical** | http://localhost:8000 | Clinical system API |
| **ML Models** | http://localhost:5001 | ML prediction service |
| **Prometheus** | http://localhost:9090 | Metrics monitoring |
| **Grafana** | http://localhost:3001 | Visualization dashboard |

## 🔐 Default Credentials

```
Admin User:
- Email: admin@medicalai.com
- Password: admin123

Test User:
- Email: test@example.com
- Password: TestPassword123!
```

## 📚 API Documentation

### API Gateway Endpoints

All API requests should go through the API Gateway at `http://localhost:8080/api/`

#### Authentication
```bash
# Login
POST /api/auth/login
{
  "email": "user@example.com",
  "password": "password"
}

# Register
POST /api/auth/register
{
  "email": "user@example.com",
  "password": "password",
  "name": "User Name"
}
```

#### Predictions
```bash
# Medical prediction
POST /api/predict
{
  "features": {
    "age": 45,
    "gender": 1,
    "glucose": 120,
    "bmi": 25.5,
    "blood_pressure": 140,
    "smoking": 0,
    "family_history": 1,
    "exercise_frequency": 2
  },
  "model": "logistic_regression"
}

# Clinical prediction
POST /api/predict/clinical
{
  "patient_data": {
    "age": 45,
    "symptoms": ["fever", "cough"],
    "medical_history": ["diabetes"]
  }
}
```

#### Patient Management
```bash
# Get all patients
GET /api/patients

# Get specific patient
GET /api/patients/{patient_id}

# Get model performance
GET /api/model/performance

# Get analytics
GET /api/analytics/statistics
```

## 🛠️ Management Commands

### Service Management

```bash
# Start all services
python start_production.py

# Stop all services (Ctrl+C in the startup script)

# Check service health
python service_connectivity.py

# View logs
tail -f production.log
tail -f logs/medical_ai.log

# Docker management
docker-compose up -d          # Start services
docker-compose down           # Stop services
docker-compose restart        # Restart services
docker-compose logs -f        # View logs
```

### Database Management

```bash
# Connect to PostgreSQL
psql -h localhost -U postgres -d medical_ai

# Backup database
pg_dump -h localhost -U postgres medical_ai > backup.sql

# Restore database
psql -h localhost -U postgres medical_ai < backup.sql
```

### Monitoring

```bash
# Check Prometheus metrics
curl http://localhost:9090/api/v1/query?query=up

# Access Grafana dashboard
# Open http://localhost:3001 in browser
# Default credentials: admin/admin
```

## 🔧 Configuration

### Environment Variables

Create a `.env` file in the root directory:

```env
# Database Configuration
DATABASE_URL=postgresql://postgres:password@localhost:5432/medical_ai
POSTGRES_DB=medical_ai
POSTGRES_USER=postgres
POSTGRES_PASSWORD=password

# Redis Configuration
REDIS_HOST=localhost
REDIS_PORT=6379
REDIS_PASSWORD=

# Security
SECRET_KEY=your-super-secret-production-key-change-this
JWT_SECRET_KEY=your-jwt-secret-production-key-change-this

# API Configuration
API_BASE_URL=http://localhost:8080/api
CORS_ORIGINS=["http://localhost:5173","http://localhost:3000"]

# ML Models Configuration
ML_MODELS_PATH=./models
DEFAULT_MODEL=logistic_regression

# Monitoring
PROMETHEUS_ENABLED=true
GRAFANA_PASSWORD=admin

# Logging
LOG_LEVEL=INFO
LOG_FILE=logs/medical_ai.log
```

### Service Configuration

Each service has its own configuration:

- **API Gateway**: `config.py`
- **Flask Backend**: `app.py` configuration section
- **FastAPI Clinical**: `clinical_system/app.py`
- **ML Models**: `ml_models_service.py`

## 🧪 Testing

### Integration Tests

```bash
# Run comprehensive integration tests
python final_integration.py

# Run connectivity tests
python service_connectivity.py

# Run API tests
python test_api.py

# Run full system tests
python test_full_integration.py
```

### Manual Testing

```bash
# Test API Gateway health
curl http://localhost:8080/api/health

# Test authentication
curl -X POST http://localhost:8080/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"admin@medicalai.com","password":"admin123"}'

# Test prediction
curl -X POST http://localhost:8080/api/predict \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -d '{"features":{"age":45,"gender":1,"glucose":120,"bmi":25.5,"blood_pressure":140,"smoking":0,"family_history":1,"exercise_frequency":2},"model":"logistic_regression"}'
```

## 📊 Monitoring & Logging

### Log Files

- `production.log` - Production startup and management logs
- `logs/medical_ai.log` - Application logs
- `deployment.log` - Deployment process logs
- `connectivity_results.json` - Connectivity test results

### Metrics

The system exposes metrics for monitoring:

- **Prometheus**: http://localhost:9090
- **Grafana**: http://localhost:3001
- **Health Checks**: Each service has a `/health` endpoint

### Key Metrics

- API response times
- Database connection status
- ML model prediction accuracy
- Service uptime
- Error rates

## 🔒 Security

### Production Security Checklist

- [ ] Change default passwords
- [ ] Use strong SECRET_KEY
- [ ] Enable HTTPS with proper certificates
- [ ] Configure firewall rules
- [ ] Set up proper CORS origins
- [ ] Enable rate limiting
- [ ] Configure logging levels
- [ ] Set up backup procedures

### Security Headers

The system includes security headers:

- X-Frame-Options: SAMEORIGIN
- X-XSS-Protection: 1; mode=block
- X-Content-Type-Options: nosniff
- Content-Security-Policy: default-src 'self'

## 🚨 Troubleshooting

### Common Issues

1. **Services not starting**
   ```bash
   # Check dependencies
   python production_deployment.py --check-only
   
   # Check logs
   tail -f production.log
   ```

2. **Database connection issues**
   ```bash
   # Check PostgreSQL status
   pg_isready -h localhost -p 5432
   
   # Check connection string
   echo $DATABASE_URL
   ```

3. **Port conflicts**
   ```bash
   # Check what's using ports
   netstat -tulpn | grep :8080
   lsof -i :5000
   ```

4. **Frontend not loading**
   ```bash
   # Check Node.js dependencies
   cd my-app
   npm install
   npm run dev
   ```

### Debug Mode

Enable debug mode by setting:

```env
LOG_LEVEL=DEBUG
FLASK_ENV=development
```

### Health Checks

```bash
# Check all services
python service_connectivity.py

# Individual service checks
curl http://localhost:8080/api/health
curl http://localhost:5000/api/health
curl http://localhost:8000/health
curl http://localhost:5001/health
```

## 📈 Scaling

### Horizontal Scaling

To scale the system:

1. **Load Balancer**: Add nginx or HAProxy
2. **Database**: Use read replicas
3. **Caching**: Add Redis clusters
4. **ML Models**: Deploy multiple instances

### Performance Optimization

- Enable Redis caching
- Use database connection pooling
- Implement request rate limiting
- Optimize ML model loading
- Use CDN for static assets

## 📞 Support

For issues and questions:

1. Check the troubleshooting section
2. Review logs in `logs/` directory
3. Run connectivity tests
4. Check service health endpoints

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

---

**🎉 Congratulations!** Your Medical AI System is now fully deployed and ready for production use. 