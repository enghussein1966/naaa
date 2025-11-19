#!/usr/bin/env python3
"""
ML Models Service for Medical AI System
Handles MedFusionNet, Logistic Regression, and other ML models
"""

from flask import Flask, request, jsonify
from flask_cors import CORS
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.metrics import roc_curve, auc, classification_report, accuracy_score
from sklearn.model_selection import train_test_split
import joblib
import json
import logging
from datetime import datetime
import os
from functools import wraps
import jwt
from werkzeug.exceptions import HTTPException

# Import unified systems
from config import get_config, init_config
from utils.logger import get_logger, setup_logging, log_prediction
from utils.auth import auth_manager, require_auth, get_current_user

# Initialize configuration and logging
config = init_config()
setup_logging(config)
logger = get_logger('ml_models')

app = Flask(__name__)
app.config['SECRET_KEY'] = config.api.secret_key

# CORS configuration
CORS(app, origins=config.api.cors_origins)

# Global model storage
models = {}
model_performance = {}

class MedFusionNet:
    """MedFusionNet AI Model Implementation"""
    
    def __init__(self):
        self.models = {
            'logistic_regression': LogisticRegression(random_state=42),
            'random_forest': RandomForestClassifier(n_estimators=100, random_state=42),
            'gradient_boosting': GradientBoostingClassifier(random_state=42)
        }
        self.feature_names = [
            'age', 'glucose', 'bmi', 'blood_pressure', 
            'smoking', 'family_history', 'gender', 'exercise_frequency'
        ]
        self.is_trained = False
        
    def preprocess_data(self, data):
        """Preprocess input data"""
        if isinstance(data, dict):
            # Convert dict to array
            features = []
            for feature in self.feature_names:
                if feature in data:
                    features.append(data[feature])
                else:
                    features.append(0)  # Default value
            return np.array(features).reshape(1, -1)
        elif isinstance(data, list):
            return np.array(data).reshape(1, -1)
        else:
            return data
            
    def train(self, X, y):
        """Train all models"""
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=0.2, random_state=42
        )
        
        results = {}
        for name, model in self.models.items():
            logger.info(f"Training {name}...")
            model.fit(X_train, y_train)
            
            # Predictions
            y_pred = model.predict(X_test)
            y_pred_proba = model.predict_proba(X_test)[:, 1]
            
            # Metrics
            accuracy = accuracy_score(y_test, y_pred)
            fpr, tpr, _ = roc_curve(y_test, y_pred_proba)
            auc_score = auc(fpr, tpr)
            
            results[name] = {
                'accuracy': accuracy,
                'auc_score': auc_score,
                'model': model
            }
            
        self.is_trained = True
        return results
        
    def predict(self, data, model_name='logistic_regression'):
        """Make prediction using specified model"""
        if not self.is_trained:
            raise ValueError("Model not trained yet")
            
        if model_name not in self.models:
            raise ValueError(f"Model {model_name} not found")
            
        X = self.preprocess_data(data)
        model = self.models[model_name]
        
        prediction = model.predict(X)[0]
        probability = model.predict_proba(X)[0][1]
        
        return {
            'prediction': int(prediction),
            'probability': float(probability),
            'model_used': model_name
        }
        
    def get_feature_importance(self, model_name='logistic_regression'):
        """Get feature importance for the model"""
        if not self.is_trained:
            return {}
            
        model = self.models[model_name]
        
        if hasattr(model, 'feature_importances_'):
            importance = model.feature_importances_
        elif hasattr(model, 'coef_'):
            importance = np.abs(model.coef_[0])
        else:
            return {}
            
        return dict(zip(self.feature_names, importance.tolist()))

# Initialize MedFusionNet
medfusionnet = MedFusionNet()

# Authentication decorator
def require_auth(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        auth_header = request.headers.get('Authorization')
        if not auth_header or not auth_header.startswith('Bearer '):
            return jsonify({'error': 'Authentication required'}), 401
        
        token = auth_header.split(' ')[1]
        try:
            payload = jwt.decode(token, app.config['SECRET_KEY'], algorithms=['HS256'])
            request.user = payload
        except jwt.ExpiredSignatureError:
            return jsonify({'error': 'Token expired'}), 401
        except jwt.InvalidTokenError:
            return jsonify({'error': 'Invalid token'}), 401
        
        return f(*args, **kwargs)
    return decorated_function

# Health check endpoint
@app.route('/health', methods=['GET'])
def health_check():
    """Health check for ML service"""
    return jsonify({
        'status': 'healthy',
        'service': 'ml_models',
        'timestamp': datetime.utcnow().isoformat(),
        'models_loaded': len(models),
        'medfusionnet_trained': medfusionnet.is_trained
    })

# Model training endpoint
@app.route('/train', methods=['POST'])
@require_auth
def train_models():
    """Train ML models with provided data"""
    try:
        data = request.json
        
        if 'data' not in data or 'target' not in data:
            return jsonify({'error': 'Data and target required'}), 400
            
        X = np.array(data['data'])
        y = np.array(data['target'])
        
        # Train MedFusionNet
        results = medfusionnet.train(X, y)
        
        # Store performance metrics
        model_performance['medfusionnet'] = {
            'training_date': datetime.utcnow().isoformat(),
            'models': results
        }
        
        return jsonify({
            'message': 'Models trained successfully',
            'performance': results,
            'timestamp': datetime.utcnow().isoformat()
        })
        
    except Exception as e:
        logger.error(f"Training error: {str(e)}")
        return jsonify({'error': str(e)}), 500

# Prediction endpoint
@app.route('/predict', methods=['POST'])
@require_auth
def predict():
    """Make prediction using ML models"""
    try:
        data = request.json
        
        if not medfusionnet.is_trained:
            return jsonify({'error': 'Models not trained yet'}), 400
            
        # Get model preference
        model_name = data.get('model', 'logistic_regression')
        
        # Make prediction
        result = medfusionnet.predict(data['features'], model_name)
        
        # Add metadata
        result.update({
            'timestamp': datetime.utcnow().isoformat(),
            'user_id': request.user.get('user_id', 'unknown')
        })
        
        return jsonify(result)
        
    except Exception as e:
        logger.error(f"Prediction error: {str(e)}")
        return jsonify({'error': str(e)}), 500

# Model performance endpoint
@app.route('/model/performance', methods=['GET'])
@require_auth
def get_model_performance():
    """Get model performance metrics"""
    if not model_performance:
        return jsonify({'error': 'No performance data available'}), 404
        
    return jsonify(model_performance)

# Model retraining endpoint
@app.route('/model/retrain', methods=['POST'])
@require_auth
def retrain_model():
    """Retrain models with new data"""
    try:
        data = request.json
        
        if 'data' not in data or 'target' not in data:
            return jsonify({'error': 'Data and target required'}), 400
            
        X = np.array(data['data'])
        y = np.array(data['target'])
        
        # Retrain MedFusionNet
        results = medfusionnet.train(X, y)
        
        # Update performance metrics
        model_performance['medfusionnet'] = {
            'training_date': datetime.utcnow().isoformat(),
            'models': results,
            'retrained': True
        }
        
        return jsonify({
            'message': 'Models retrained successfully',
            'performance': results,
            'timestamp': datetime.utcnow().isoformat()
        })
        
    except Exception as e:
        logger.error(f"Retraining error: {str(e)}")
        return jsonify({'error': str(e)}), 500

# Feature importance endpoint
@app.route('/model/features', methods=['GET'])
@require_auth
def get_feature_importance():
    """Get feature importance for models"""
    try:
        model_name = request.args.get('model', 'logistic_regression')
        importance = medfusionnet.get_feature_importance(model_name)
        
        return jsonify({
            'model': model_name,
            'feature_importance': importance,
            'feature_names': medfusionnet.feature_names
        })
        
    except Exception as e:
        logger.error(f"Feature importance error: {str(e)}")
        return jsonify({'error': str(e)}), 500

# Model status endpoint
@app.route('/model/status', methods=['GET'])
@require_auth
def get_model_status():
    """Get status of all models"""
    return jsonify({
        'medfusionnet': {
            'trained': medfusionnet.is_trained,
            'models_available': list(medfusionnet.models.keys()),
            'feature_names': medfusionnet.feature_names
        },
        'global_models': {
            'count': len(models),
            'names': list(models.keys())
        }
    })

# Error handlers
@app.errorhandler(HTTPException)
def handle_http_exception(e):
    return jsonify({'error': e.description}), e.code

@app.errorhandler(Exception)
def handle_exception(e):
    logger.error(f"Unhandled exception: {str(e)}")
    return jsonify({'error': 'Internal server error'}), 500

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5001))
    app.run(host='0.0.0.0', port=port, debug=True) 