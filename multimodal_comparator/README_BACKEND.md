# 🧬 Medical AI Logistic Regression - Backend System

A comprehensive Python backend system for medical AI logistic regression with database connectivity, API endpoints, and machine learning functionality.

## 📁 Project Structure

```
medical-ai-backend/
├── app.py                    # Main Flask application
├── config.py                 # Configuration settings
├── database_manager.py       # Database management utilities
├── data_generator.py         # Synthetic data generation
├── run_backend.py           # Startup script
├── requirements_backend.txt  # Python dependencies
├── README_BACKEND.md        # This documentation
└── medical_ai.db           # SQLite database (created automatically)
```

## 🚀 Quick Start

### 1. Install Dependencies
```bash
pip install -r requirements_backend.txt
```

### 2. Run the Backend
```bash
python run_backend.py
```

This will:
- ✅ Check and install dependencies
- 🗄️ Initialize the database
- 📊 Generate sample data
- 🤖 Train the logistic regression model
- 🚀 Start the Flask server

### 3. Access the API
- **Server**: http://localhost:5000
- **Health Check**: http://localhost:5000/api/health
- **API Documentation**: Available endpoints listed below

## 🗄️ Database Schema

### Patients Table
```sql
CREATE TABLE patients (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    patient_id TEXT UNIQUE NOT NULL,
    age INTEGER NOT NULL,
    glucose REAL NOT NULL,
    bmi REAL NOT NULL,
    blood_pressure REAL NOT NULL,
    smoking BOOLEAN NOT NULL,
    family_history BOOLEAN NOT NULL,
    diabetes_probability REAL NOT NULL,
    risk_level TEXT NOT NULL,
    prediction_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

### Model Performance Table
```sql
CREATE TABLE model_performance (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    model_version TEXT NOT NULL,
    accuracy REAL NOT NULL,
    precision REAL NOT NULL,
    recall REAL NOT NULL,
    f1_score REAL NOT NULL,
    auc_score REAL NOT NULL,
    training_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

### Model Coefficients Table
```sql
CREATE TABLE model_coefficients (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    model_version TEXT NOT NULL,
    feature_name TEXT NOT NULL,
    coefficient REAL NOT NULL,
    odds_ratio REAL NOT NULL
);
```

### Audit Log Table
```sql
CREATE TABLE audit_log (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    action TEXT NOT NULL,
    details TEXT,
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

## 🔌 API Endpoints

### Health Check
```http
GET /api/health
```
**Response:**
```json
{
    "status": "healthy",
    "model_trained": true,
    "database_connected": true
}
```

### Train Model
```http
POST /api/train-model
```
**Response:**
```json
{
    "success": true,
    "message": "Model trained successfully",
    "metrics": {
        "accuracy": 0.852,
        "precision": 0.821,
        "recall": 0.887,
        "f1_score": 0.853,
        "auc_score": 0.891
    }
}
```

### Predict Diabetes Risk
```http
POST /api/predict
Content-Type: application/json

{
    "age": 55,
    "glucose": 180,
    "bmi": 28,
    "blood_pressure": 145,
    "smoking": true,
    "family_history": true
}
```
**Response:**
```json
{
    "success": true,
    "patient_id": "P202312011234",
    "prediction": {
        "probability": 0.87,
        "risk_level": "HIGH RISK",
        "recommendation": "Immediate medical consultation recommended..."
    }
}
```

### Get All Patients
```http
GET /api/patients
```
**Response:**
```json
{
    "success": true,
    "patients": [
        {
            "id": 1,
            "patient_id": "P202312011234",
            "age": 55,
            "glucose": 180.0,
            "bmi": 28.0,
            "blood_pressure": 145.0,
            "smoking": true,
            "family_history": true,
            "diabetes_probability": 0.87,
            "risk_level": "HIGH RISK",
            "prediction_date": "2023-12-01T12:34:56"
        }
    ]
}
```

### Get Specific Patient
```http
GET /api/patients/P202312011234
```

### Get Model Coefficients
```http
GET /api/model/coefficients
```
**Response:**
```json
{
    "success": true,
    "coefficients": {
        "intercept": {
            "coefficient": -8.5,
            "odds_ratio": 0.0002,
            "interpretation": "Base risk level"
        },
        "features": {
            "Age": {
                "coefficient": 0.05,
                "odds_ratio": 1.051,
                "interpretation": "Each unit increase multiplies risk by 1.05x"
            }
        }
    }
}
```

### Get Model Performance
```http
GET /api/model/performance
```

### Get Statistics
```http
GET /api/statistics
```
**Response:**
```json
{
    "success": true,
    "statistics": {
        "total_patients": 150,
        "high_risk_patients": 25,
        "medium_risk_patients": 45,
        "low_risk_patients": 80,
        "average_probability": 0.42,
        "average_age": 54.2,
        "average_glucose": 125.8
    }
}
```

## 🤖 Machine Learning Model

### Logistic Regression Implementation
The system uses scikit-learn's LogisticRegression with the following features:
- **Age**: Patient age in years
- **Glucose**: Blood glucose level (mg/dL)
- **BMI**: Body Mass Index
- **Blood Pressure**: Systolic blood pressure (mmHg)
- **Smoking**: Boolean (true/false)
- **Family History**: Boolean (true/false)

### Model Training
```python
# Features used for training
feature_names = ['Age', 'Glucose', 'BMI', 'Blood_Pressure', 'Smoking', 'Family_History']

# Risk calculation
risk_score = (
    0.05 * age + 
    0.02 * glucose + 
    0.08 * bmi + 
    0.01 * blood_pressure + 
    0.5 * smoking + 
    0.8 * family_history - 8.5
)

# Probability calculation using sigmoid function
probability = 1 / (1 + np.exp(-risk_score))
```

### Risk Level Classification
- **HIGH RISK**: probability ≥ 0.7
- **MEDIUM RISK**: 0.4 ≤ probability < 0.7
- **LOW RISK**: probability < 0.4

## 🗄️ Database Management

### Database Manager Usage
```python
from database_manager import DatabaseManager

# Initialize database manager
db_manager = DatabaseManager()

# Connect to database
db_manager.connect()

# Get all patients
patients = db_manager.get_patients()

# Get statistics
stats = db_manager.get_statistics()

# Export data to CSV
db_manager.export_data('patients', 'patients_export.csv')

# Backup database
db_manager.backup_database('backup_20231201.db')

# Clean up old data (older than 90 days)
db_manager.cleanup_old_data(90)

# Disconnect
db_manager.disconnect()
```

### Data Generation
```python
from data_generator import MedicalDataGenerator

# Initialize generator
generator = MedicalDataGenerator()

# Generate sample data
generator.run_full_generation(200)  # Generate 200 patients
```

## 🔧 Configuration

### Environment Variables
```bash
# Flask configuration
export FLASK_ENV=development
export SECRET_KEY=your-secret-key
export DATABASE_URL=sqlite:///medical_ai.db

# Model configuration
export MODEL_VERSION=v1.0
```

### Configuration Classes
- **DevelopmentConfig**: Development settings with debug enabled
- **TestingConfig**: Testing settings with test database
- **ProductionConfig**: Production settings with security features

## 📊 Data Analysis

### Sample Queries
```sql
-- Get patients by risk level
SELECT risk_level, COUNT(*) as count
FROM patients 
GROUP BY risk_level;

-- Get average metrics by risk level
SELECT 
    risk_level,
    AVG(age) as avg_age,
    AVG(glucose) as avg_glucose,
    AVG(bmi) as avg_bmi
FROM patients 
GROUP BY risk_level;

-- Get recent predictions
SELECT * FROM patients 
WHERE prediction_date >= datetime('now', '-7 days')
ORDER BY prediction_date DESC;
```

## 🧪 Testing

### Manual Testing
```bash
# Test health endpoint
curl http://localhost:5000/api/health

# Test prediction endpoint
curl -X POST http://localhost:5000/api/predict \
  -H "Content-Type: application/json" \
  -d '{
    "age": 55,
    "glucose": 180,
    "bmi": 28,
    "blood_pressure": 145,
    "smoking": true,
    "family_history": true
  }'

# Test statistics endpoint
curl http://localhost:5000/api/statistics
```

### Automated Testing
```python
import requests
import json

# Test prediction
def test_prediction():
    url = "http://localhost:5000/api/predict"
    data = {
        "age": 55,
        "glucose": 180,
        "bmi": 28,
        "blood_pressure": 145,
        "smoking": True,
        "family_history": True
    }
    
    response = requests.post(url, json=data)
    result = response.json()
    
    assert result['success'] == True
    assert 'patient_id' in result
    assert 'prediction' in result
    print("✅ Prediction test passed!")

test_prediction()
```

## 🔒 Security Considerations

### Production Security
1. **Environment Variables**: Use environment variables for sensitive data
2. **HTTPS**: Enable HTTPS in production
3. **Rate Limiting**: Implement rate limiting for API endpoints
4. **Input Validation**: Validate all input data
5. **SQL Injection**: Use parameterized queries (already implemented)
6. **CORS**: Configure CORS properly for production

### Data Privacy
- Patient data is stored securely in SQLite database
- No sensitive data is logged
- Audit trail for all database operations
- Data export capabilities for compliance

## 📈 Performance Monitoring

### Key Metrics
- **Model Accuracy**: Tracked in model_performance table
- **API Response Time**: Monitor endpoint performance
- **Database Performance**: Query optimization
- **Memory Usage**: Monitor application memory usage

### Logging
```python
import logging

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
```

## 🚀 Deployment

### Development
```bash
python run_backend.py
```

### Production
```bash
# Set environment
export FLASK_ENV=production

# Install dependencies
pip install -r requirements_backend.txt

# Initialize database
python -c "from app import app, db; app.app_context().push(); db.create_all()"

# Run with gunicorn
gunicorn -w 4 -b 0.0.0.0:5000 app:app
```

### Docker Deployment
```dockerfile
FROM python:3.9-slim

WORKDIR /app
COPY requirements_backend.txt .
RUN pip install -r requirements_backend.txt

COPY . .
EXPOSE 5000

CMD ["python", "run_backend.py"]
```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License.

## 🏥 Medical Disclaimer

This system is for educational and research purposes only. It should not be used for actual medical diagnosis or treatment decisions. Always consult with qualified healthcare professionals for medical advice.

---

**Built with ❤️ for the medical AI community** 