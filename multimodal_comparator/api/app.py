#!/usr/bin/env python3
"""
Medical AI Logistic Regression Backend
Flask application with database connectivity and API endpoints
"""

from flask import Flask, request, jsonify, render_template, Response
from flask_sqlalchemy import SQLAlchemy
from flask_cors import CORS
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_curve, auc, classification_report
from sklearn.model_selection import train_test_split
import json
import os
import time
from datetime import datetime, timedelta
import logging
import jwt
from passlib.context import CryptContext
from functools import wraps

# Import monitoring
try:
    from monitoring.prometheus_config import (
        metrics_collector, get_metrics, start_metrics_collection,
        api_requests_total, api_request_duration
    )
    MONITORING_AVAILABLE = True
except ImportError:
    MONITORING_AVAILABLE = False
    logger.warning("Monitoring not available - metrics collection disabled")

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)

# Database Configuration
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///medical_ai.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['SECRET_KEY'] = 'your-secret-key-here'

# Initialize extensions
db = SQLAlchemy(app)
CORS(app)

# Password hashing
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# Database Models
class User(db.Model):
    """User database model"""
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(255), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    name = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(50), default='user')
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def to_dict(self):
        """Convert user record to dictionary"""
        return {
            'id': self.id,
            'email': self.email,
            'name': self.name,
            'role': self.role,
            'is_active': self.is_active,
            'created_at': self.created_at.isoformat()
        }

class Patient(db.Model):
    """Patient database model"""
    id = db.Column(db.Integer, primary_key=True)
    patient_id = db.Column(db.String(50), unique=True, nullable=False)
    age = db.Column(db.Integer, nullable=False)
    glucose = db.Column(db.Float, nullable=False)
    bmi = db.Column(db.Float, nullable=False)
    blood_pressure = db.Column(db.Float, nullable=False)
    smoking = db.Column(db.Boolean, nullable=False)
    family_history = db.Column(db.Boolean, nullable=False)
    diabetes_probability = db.Column(db.Float, nullable=False)
    risk_level = db.Column(db.String(20), nullable=False)
    prediction_date = db.Column(db.DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        """Convert patient record to dictionary"""
        return {
            'id': self.id,
            'patient_id': self.patient_id,
            'age': self.age,
            'glucose': self.glucose,
            'bmi': self.bmi,
            'blood_pressure': self.blood_pressure,
            'smoking': self.smoking,
            'family_history': self.family_history,
            'diabetes_probability': self.diabetes_probability,
            'risk_level': self.risk_level,
            'prediction_date': self.prediction_date.isoformat()
        }

class ModelPerformance(db.Model):
    """Model performance metrics database model"""
    id = db.Column(db.Integer, primary_key=True)
    model_version = db.Column(db.String(50), nullable=False)
    accuracy = db.Column(db.Float, nullable=False)
    precision = db.Column(db.Float, nullable=False)
    recall = db.Column(db.Float, nullable=False)
    f1_score = db.Column(db.Float, nullable=False)
    auc_score = db.Column(db.Float, nullable=False)
    training_date = db.Column(db.DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        """Convert performance record to dictionary"""
        return {
            'id': self.id,
            'model_version': self.model_version,
            'accuracy': self.accuracy,
            'precision': self.precision,
            'recall': self.recall,
            'f1_score': self.f1_score,
            'auc_score': self.auc_score,
            'training_date': self.training_date.isoformat()
        }

class ModelCoefficients(db.Model):
    """Model coefficients database model"""
    id = db.Column(db.Integer, primary_key=True)
    model_version = db.Column(db.String(50), nullable=False)
    feature_name = db.Column(db.String(50), nullable=False)
    coefficient = db.Column(db.Float, nullable=False)
    odds_ratio = db.Column(db.Float, nullable=False)
    
    def to_dict(self):
        """Convert coefficient record to dictionary"""
        return {
            'id': self.id,
            'model_version': self.model_version,
            'feature_name': self.feature_name,
            'coefficient': self.coefficient,
            'odds_ratio': self.odds_ratio
        }

# Authentication functions
def hash_password(password: str) -> str:
    """Hash a password using bcrypt"""
    return pwd_context.hash(password)

def verify_password(password: str, hashed: str) -> bool:
    """Verify a password against its hash"""
    return pwd_context.verify(password, hashed)

def generate_token(user_data: dict) -> str:
    """Generate JWT token for user"""
    payload = {
        'user_id': user_data['id'],
        'email': user_data['email'],
        'name': user_data['name'],
        'exp': datetime.utcnow() + timedelta(hours=1),
        'iat': datetime.utcnow()
    }
    return jwt.encode(payload, app.config['SECRET_KEY'], algorithm='HS256')

def verify_token(token: str) -> dict:
    """Verify JWT token"""
    try:
        payload = jwt.decode(token, app.config['SECRET_KEY'], algorithms=['HS256'])
        return payload
    except jwt.ExpiredSignatureError:
        raise Exception('Token expired')
    except jwt.InvalidTokenError:
        raise Exception('Invalid token')

def require_auth(f):
    """Decorator to require authentication"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        auth_header = request.headers.get('Authorization')
        if not auth_header:
            return jsonify({'error': 'No authorization header'}), 401
        
        try:
            token = auth_header.split(' ')[1]  # Bearer <token>
            payload = verify_token(token)
            request.current_user = payload
            return f(*args, **kwargs)
        except Exception as e:
            return jsonify({'error': str(e)}), 401
    
    return decorated_function

# Medical AI Model Class
class MedicalLogisticRegression:
    def __init__(self):
        self.model = LogisticRegression(random_state=42)
        self.feature_names = ['Age', 'Glucose', 'BMI', 'Blood_Pressure', 'Smoking', 'Family_History']
        self.is_trained = False
        
    def generate_medical_data(self, n_samples=1000):
        """Generate synthetic medical data for diabetes prediction"""
        np.random.seed(42)
        
        # Generate realistic medical features
        age = np.random.normal(55, 15, n_samples)
        glucose = np.random.normal(120, 30, n_samples)
        bmi = np.random.normal(28, 5, n_samples)
        blood_pressure = np.random.normal(140, 20, n_samples)
        smoking = np.random.binomial(1, 0.3, n_samples)
        family_history = np.random.binomial(1, 0.4, n_samples)
        
        # Create feature matrix
        X = np.column_stack([age, glucose, bmi, blood_pressure, smoking, family_history])
        
        # Generate diabetes risk based on realistic medical relationships
        risk_score = (
            0.05 * age + 
            0.02 * glucose + 
            0.08 * bmi + 
            0.01 * blood_pressure + 
            0.5 * smoking + 
            0.8 * family_history - 8.5
        )
        
        # Convert to probabilities using sigmoid function
        probabilities = 1 / (1 + np.exp(-risk_score))
        
        # Generate binary outcomes
        y = np.random.binomial(1, probabilities)
        
        return X, y
    
    def train_model(self):
        """Train the logistic regression model"""
        try:
            # Generate training data
            X, y = self.generate_medical_data(2000)
            
            # Train model
            self.model.fit(X, y)
            self.is_trained = True
            
            # Evaluate model
            X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
            y_pred = self.model.predict(X_test)
            y_pred_proba = self.model.predict_proba(X_test)[:, 1]
            
            # Calculate metrics
            from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score
            accuracy = accuracy_score(y_test, y_pred)
            precision = precision_score(y_test, y_pred)
            recall = recall_score(y_test, y_pred)
            f1 = f1_score(y_test, y_pred)
            
            # Calculate AUC
            fpr, tpr, _ = roc_curve(y_test, y_pred_proba)
            auc_score = auc(fpr, tpr)
            
            # Save performance metrics to database
            performance = ModelPerformance(
                model_version='v1.0',
                accuracy=accuracy,
                precision=precision,
                recall=recall,
                f1_score=f1,
                auc_score=auc_score
            )
            db.session.add(performance)
            
            # Save coefficients to database
            coefficients = self.model.coef_[0]
            intercept = self.model.intercept_[0]
            
            # Save intercept
            intercept_coef = ModelCoefficients(
                model_version='v1.0',
                feature_name='Intercept',
                coefficient=intercept,
                odds_ratio=np.exp(intercept)
            )
            db.session.add(intercept_coef)
            
            # Save feature coefficients
            for feature, coef in zip(self.feature_names, coefficients):
                coef_record = ModelCoefficients(
                    model_version='v1.0',
                    feature_name=feature,
                    coefficient=coef,
                    odds_ratio=np.exp(coef)
                )
                db.session.add(coef_record)
            
            db.session.commit()
            
            return {
                'accuracy': accuracy,
                'precision': precision,
                'recall': recall,
                'f1_score': f1,
                'auc_score': auc_score
            }
            
        except Exception as e:
            logger.error(f"Error training model: {str(e)}")
            db.session.rollback()
            return None
    
    def predict_diabetes_risk(self, patient_data):
        """Predict diabetes risk for a patient"""
        if not self.is_trained:
            return None
        
        try:
            # Prepare features
            features = np.array([[
                patient_data['age'],
                patient_data['glucose'],
                patient_data['bmi'],
                patient_data['blood_pressure'],
                patient_data['smoking'],
                patient_data['family_history']
            ]])
            
            # Make prediction
            probability = self.model.predict_proba(features)[0, 1]
            
            # Determine risk level
            if probability >= 0.7:
                risk_level = 'HIGH RISK'
            elif probability >= 0.4:
                risk_level = 'MEDIUM RISK'
            else:
                risk_level = 'LOW RISK'
            
            return {
                'probability': probability,
                'risk_level': risk_level,
                'recommendation': self.get_medical_recommendation(probability)
            }
            
        except Exception as e:
            logger.error(f"Error making prediction: {str(e)}")
            return None
    
    def get_medical_recommendation(self, probability):
        """Get medical recommendation based on probability"""
        if probability >= 0.7:
            return "Immediate medical consultation recommended. Monitor blood glucose closely and consider medication."
        elif probability >= 0.4:
            return "Regular monitoring advised. Consider lifestyle modifications and follow-up in 3-6 months."
        else:
            return "Continue regular health monitoring. Maintain healthy lifestyle and annual check-ups."
    
    def get_model_coefficients(self):
        """Get model coefficients and interpretations"""
        if not self.is_trained:
            return None
        
        coefficients = self.model.coef_[0]
        intercept = self.model.intercept_[0]
        
        result = {
            'intercept': {
                'coefficient': intercept,
                'odds_ratio': np.exp(intercept),
                'interpretation': 'Base risk level'
            },
            'features': {}
        }
        
        for feature, coef in zip(self.feature_names, coefficients):
            odds_ratio = np.exp(coef)
            result['features'][feature] = {
                'coefficient': coef,
                'odds_ratio': odds_ratio,
                'interpretation': f"Each unit increase multiplies risk by {odds_ratio:.2f}x"
            }
        
        return result

# Initialize the model
medical_model = MedicalLogisticRegression()

# Request tracking middleware
@app.before_request
def before_request():
    """Track request start time for metrics"""
    request.start_time = time.time()

@app.after_request
def after_request(response):
    """Track request metrics"""
    if MONITORING_AVAILABLE and hasattr(request, 'start_time'):
        duration = time.time() - request.start_time
        metrics_collector.record_api_request(
            method=request.method,
            endpoint=request.endpoint or 'unknown',
            status=response.status_code,
            duration=duration
        )
    return response

# API Routes
@app.route('/')
def index():
    """Main page"""
    return render_template('index.html')

@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'model_trained': medical_model.is_trained,
        'database_connected': True
    })

@app.route('/api/train-model', methods=['POST'])
def train_model():
    """Train the logistic regression model"""
    try:
        metrics = medical_model.train_model()
        
        if metrics:
            return jsonify({
                'success': True,
                'message': 'Model trained successfully',
                'metrics': metrics
            })
        else:
            return jsonify({
                'success': False,
                'message': 'Failed to train model'
            }), 500
            
    except Exception as e:
        logger.error(f"Error in train_model: {str(e)}")
        return jsonify({
            'success': False,
            'message': f'Error: {str(e)}'
        }), 500

@app.route('/api/predict', methods=['POST'])
def predict():
    """Predict diabetes risk for a patient"""
    try:
        data = request.get_json()
        
        # Validate required fields
        required_fields = ['age', 'glucose', 'bmi', 'blood_pressure', 'smoking', 'family_history']
        for field in required_fields:
            if field not in data:
                return jsonify({
                    'success': False,
                    'message': f'Missing required field: {field}'
                }), 400
        
        # Make prediction
        prediction = medical_model.predict_diabetes_risk(data)
        
        if prediction:
            # Generate patient ID
            patient_id = f"P{datetime.now().strftime('%Y%m%d%H%M%S')}"
            
            # Save to database
            patient = Patient(
                patient_id=patient_id,
                age=data['age'],
                glucose=data['glucose'],
                bmi=data['bmi'],
                blood_pressure=data['blood_pressure'],
                smoking=data['smoking'],
                family_history=data['family_history'],
                diabetes_probability=prediction['probability'],
                risk_level=prediction['risk_level']
            )
            
            db.session.add(patient)
            db.session.commit()
            
            return jsonify({
                'success': True,
                'patient_id': patient_id,
                'prediction': prediction
            })
        else:
            return jsonify({
                'success': False,
                'message': 'Model not trained or prediction failed'
            }), 500
            
    except Exception as e:
        logger.error(f"Error in predict: {str(e)}")
        return jsonify({
            'success': False,
            'message': f'Error: {str(e)}'
        }), 500

@app.route('/api/patients', methods=['GET'])
def get_patients():
    """Get all patient records"""
    try:
        patients = Patient.query.order_by(Patient.prediction_date.desc()).all()
        return jsonify({
            'success': True,
            'patients': [patient.to_dict() for patient in patients]
        })
    except Exception as e:
        logger.error(f"Error getting patients: {str(e)}")
        return jsonify({
            'success': False,
            'message': f'Error: {str(e)}'
        }), 500

@app.route('/api/patients/<patient_id>', methods=['GET'])
def get_patient(patient_id):
    """Get specific patient record"""
    try:
        patient = Patient.query.filter_by(patient_id=patient_id).first()
        
        if patient:
            return jsonify({
                'success': True,
                'patient': patient.to_dict()
            })
        else:
            return jsonify({
                'success': False,
                'message': 'Patient not found'
            }), 404
            
    except Exception as e:
        logger.error(f"Error getting patient: {str(e)}")
        return jsonify({
            'success': False,
            'message': f'Error: {str(e)}'
        }), 500

@app.route('/api/model/coefficients', methods=['GET'])
def get_coefficients():
    """Get model coefficients and interpretations"""
    try:
        coefficients = medical_model.get_model_coefficients()
        
        if coefficients:
            return jsonify({
                'success': True,
                'coefficients': coefficients
            })
        else:
            return jsonify({
                'success': False,
                'message': 'Model not trained'
            }), 400
            
    except Exception as e:
        logger.error(f"Error getting coefficients: {str(e)}")
        return jsonify({
            'success': False,
            'message': f'Error: {str(e)}'
        }), 500

@app.route('/api/model/performance', methods=['GET'])
def get_performance():
    """Get model performance metrics"""
    try:
        performance = ModelPerformance.query.order_by(ModelPerformance.training_date.desc()).first()
        
        if performance:
            return jsonify({
                'success': True,
                'performance': performance.to_dict()
            })
        else:
            return jsonify({
                'success': False,
                'message': 'No performance data available'
            }), 404
            
    except Exception as e:
        logger.error(f"Error getting performance: {str(e)}")
        return jsonify({
            'success': False,
            'message': f'Error: {str(e)}'
        }), 500

@app.route('/api/statistics', methods=['GET'])
def get_statistics():
    """Get database statistics"""
    try:
        total_patients = Patient.query.count()
        high_risk_patients = Patient.query.filter_by(risk_level='HIGH RISK').count()
        medium_risk_patients = Patient.query.filter_by(risk_level='MEDIUM RISK').count()
        low_risk_patients = Patient.query.filter_by(risk_level='LOW RISK').count()
        
        # Calculate average metrics
        avg_probability = db.session.query(db.func.avg(Patient.diabetes_probability)).scalar()
        avg_age = db.session.query(db.func.avg(Patient.age)).scalar()
        avg_glucose = db.session.query(db.func.avg(Patient.glucose)).scalar()
        
        return jsonify({
            'success': True,
            'statistics': {
                'total_patients': total_patients,
                'high_risk_patients': high_risk_patients,
                'medium_risk_patients': medium_risk_patients,
                'low_risk_patients': low_risk_patients,
                'average_probability': float(avg_probability) if avg_probability else 0,
                'average_age': float(avg_age) if avg_age else 0,
                'average_glucose': float(avg_glucose) if avg_glucose else 0
            }
        })
        
    except Exception as e:
        logger.error(f"Error getting statistics: {str(e)}")
        return jsonify({
            'success': False,
            'message': f'Error: {str(e)}'
        }), 500

@app.route('/metrics', methods=['GET'])
def metrics():
    """Prometheus metrics endpoint"""
    if MONITORING_AVAILABLE:
        return Response(get_metrics(), mimetype='text/plain')
    else:
        return jsonify({'error': 'Monitoring not available'}), 503

# Authentication endpoints
@app.route('/api/auth/login', methods=['POST'])
def login():
    """User login endpoint"""
    try:
        data = request.get_json()
        email = data.get('email')
        password = data.get('password')
        
        if not email or not password:
            return jsonify({
                'success': False,
                'message': 'Email and password are required'
            }), 400
        
        # Find user by email
        user = User.query.filter_by(email=email).first()
        
        if not user:
            return jsonify({
                'success': False,
                'message': 'Invalid credentials'
            }), 401
        
        # Check if user is active
        if not user.is_active:
            return jsonify({
                'success': False,
                'message': 'Account is deactivated'
            }), 401
        
        # Verify password
        if not verify_password(password, user.password_hash):
            return jsonify({
                'success': False,
                'message': 'Invalid credentials'
            }), 401
        
        # Generate token
        token = generate_token(user.to_dict())
        
        return jsonify({
            'success': True,
            'token': token,
            'user': user.to_dict()
        })
        
    except Exception as e:
        logger.error(f"Login error: {str(e)}")
        return jsonify({
            'success': False,
            'message': 'Login failed'
        }), 500

@app.route('/api/auth/register', methods=['POST'])
def register():
    """User registration endpoint"""
    try:
        data = request.get_json()
        email = data.get('email')
        password = data.get('password')
        name = data.get('name')
        
        if not email or not password or not name:
            return jsonify({
                'success': False,
                'message': 'Email, password, and name are required'
            }), 400
        
        # Check if user already exists
        existing_user = User.query.filter_by(email=email).first()
        if existing_user:
            return jsonify({
                'success': False,
                'message': 'User with this email already exists'
            }), 409
        
        # Hash password
        hashed_password = hash_password(password)
        
        # Create new user
        new_user = User(
            email=email,
            password_hash=hashed_password,
            name=name,
            role='user'
        )
        
        db.session.add(new_user)
        db.session.commit()
        
        # Generate token
        token = generate_token(new_user.to_dict())
        
        return jsonify({
            'success': True,
            'token': token,
            'user': new_user.to_dict()
        }), 201
        
    except Exception as e:
        logger.error(f"Registration error: {str(e)}")
        db.session.rollback()
        return jsonify({
            'success': False,
            'message': 'Registration failed'
        }), 500

@app.route('/api/auth/me', methods=['GET'])
@require_auth
def get_current_user():
    """Get current user information"""
    try:
        user_id = request.current_user['user_id']
        user = User.query.get(user_id)
        
        if not user:
            return jsonify({
                'success': False,
                'message': 'User not found'
            }), 404
        
        return jsonify({
            'success': True,
            'user': user.to_dict()
        })
        
    except Exception as e:
        logger.error(f"Get user error: {str(e)}")
        return jsonify({
            'success': False,
            'message': 'Failed to get user information'
        }), 500

# Database initialization
@app.cli.command("init-db")
def init_db():
    """Initialize the database"""
    db.create_all()
    
    # Create default admin user if it doesn't exist
    admin_user = User.query.filter_by(email='admin@medicalai.com').first()
    if not admin_user:
        admin_user = User(
            email='admin@medicalai.com',
            password_hash=hash_password('admin123'),
            name='System Administrator',
            role='admin'
        )
        db.session.add(admin_user)
        db.session.commit()
        print("Default admin user created!")
    
    print("Database initialized!")

@app.cli.command("train-model")
def train_model_command():
    """Train the model via command line"""
    with app.app_context():
        print("Training medical AI model...")
        metrics = medical_model.train_model()
        if metrics:
            print(f"Model trained successfully!")
            print(f"Accuracy: {metrics['accuracy']:.3f}")
            print(f"Precision: {metrics['precision']:.3f}")
            print(f"Recall: {metrics['recall']:.3f}")
            print(f"AUC: {metrics['auc_score']:.3f}")
        else:
            print("Failed to train model")

if __name__ == '__main__':
    # Create database tables
    with app.app_context():
        db.create_all()
    
    # Train model on startup
    with app.app_context():
        print("Training medical AI model...")
        medical_model.train_model()
        print("Model training completed!")
    
    # Run the application
    app.run(debug=True, host='0.0.0.0', port=5000) 