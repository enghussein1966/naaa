#!/usr/bin/env python3
"""
Unified API Gateway for Medical AI System
Integrates Flask backend, FastAPI clinical system, and ML models
"""

from flask import Flask, request, jsonify, Blueprint
from flask_cors import CORS
import requests
import json
import logging
from datetime import datetime
import os
from functools import wraps
import jwt
from werkzeug.exceptions import HTTPException

# Import unified systems
from config import get_config, init_config
from utils.logger import get_logger, setup_logging, log_api_request
from utils.auth import auth_manager, require_auth, get_current_user

# Initialize configuration and logging
config = init_config()
setup_logging(config)
logger = get_logger('api_gateway')

app = Flask(__name__)
app.config['SECRET_KEY'] = config.api.secret_key

# CORS configuration
CORS(app, origins=config.api.cors_origins)

# Service URLs
SERVICES = {
    'flask_backend': config.services.flask_backend_url,
    'fastapi_clinical': config.services.fastapi_clinical_url,
    'ml_models': config.services.ml_models_url
}

# Use unified authentication
require_auth = require_auth

# Health check endpoint
@app.route('/api/health', methods=['GET'])
def health_check():
    """Check health of all services"""
    health_status = {
        'gateway': 'healthy',
        'timestamp': datetime.utcnow().isoformat(),
        'services': {}
    }
    
    for service_name, service_url in SERVICES.items():
        try:
            response = requests.get(f"{service_url}/health", timeout=5)
            health_status['services'][service_name] = {
                'status': 'healthy' if response.status_code == 200 else 'unhealthy',
                'response_time': response.elapsed.total_seconds()
            }
        except requests.RequestException as e:
            health_status['services'][service_name] = {
                'status': 'unhealthy',
                'error': str(e)
            }
    
    return jsonify(health_status)

# Authentication endpoints
@app.route('/api/auth/login', methods=['POST'])
def login():
    """Route login requests to appropriate service"""
    try:
        # Try FastAPI clinical system first
        response = requests.post(f"{SERVICES['fastapi_clinical']}/auth/login", 
                               json=request.json, timeout=10)
        if response.status_code == 200:
            return jsonify(response.json()), 200
    except requests.RequestException:
        pass
    
    # Fallback to Flask backend
    try:
        response = requests.post(f"{SERVICES['flask_backend']}/api/auth/login", 
                               json=request.json, timeout=10)
        return jsonify(response.json()), response.status_code
    except requests.RequestException as e:
        return jsonify({'error': 'Authentication service unavailable'}), 503

@app.route('/api/auth/register', methods=['POST'])
def register():
    """Route registration requests to appropriate service"""
    try:
        response = requests.post(f"{SERVICES['fastapi_clinical']}/auth/register", 
                               json=request.json, timeout=10)
        return jsonify(response.json()), response.status_code
    except requests.RequestException as e:
        return jsonify({'error': 'Registration service unavailable'}), 503

# Prediction endpoints
@app.route('/api/predict', methods=['POST'])
@require_auth
def predict():
    """Route prediction requests to ML models"""
    try:
        # Route to ML models service
        response = requests.post(f"{SERVICES['ml_models']}/predict", 
                               json=request.json, timeout=30)
        return jsonify(response.json()), response.status_code
    except requests.RequestException as e:
        return jsonify({'error': 'Prediction service unavailable'}), 503

@app.route('/api/predict/clinical', methods=['POST'])
@require_auth
def predict_clinical():
    """Route clinical predictions to FastAPI system"""
    try:
        response = requests.post(f"{SERVICES['fastapi_clinical']}/predict", 
                               json=request.json, timeout=30)
        return jsonify(response.json()), response.status_code
    except requests.RequestException as e:
        return jsonify({'error': 'Clinical prediction service unavailable'}), 503

# Patient management endpoints
@app.route('/api/patients', methods=['GET'])
@require_auth
def get_patients():
    """Get patients from appropriate service"""
    try:
        response = requests.get(f"{SERVICES['fastapi_clinical']}/patients", 
                              headers={'Authorization': request.headers.get('Authorization')},
                              timeout=10)
        return jsonify(response.json()), response.status_code
    except requests.RequestException as e:
        return jsonify({'error': 'Patient service unavailable'}), 503

@app.route('/api/patients/<patient_id>', methods=['GET'])
@require_auth
def get_patient(patient_id):
    """Get specific patient from appropriate service"""
    try:
        response = requests.get(f"{SERVICES['fastapi_clinical']}/patients/{patient_id}", 
                              headers={'Authorization': request.headers.get('Authorization')},
                              timeout=10)
        return jsonify(response.json()), response.status_code
    except requests.RequestException as e:
        return jsonify({'error': 'Patient service unavailable'}), 503

# Model management endpoints
@app.route('/api/model/performance', methods=['GET'])
@require_auth
def get_model_performance():
    """Get model performance metrics"""
    try:
        response = requests.get(f"{SERVICES['ml_models']}/model/performance", 
                              headers={'Authorization': request.headers.get('Authorization')},
                              timeout=10)
        return jsonify(response.json()), response.status_code
    except requests.RequestException as e:
        return jsonify({'error': 'Model service unavailable'}), 503

@app.route('/api/model/retrain', methods=['POST'])
@require_auth
def retrain_model():
    """Retrain ML models"""
    try:
        response = requests.post(f"{SERVICES['ml_models']}/model/retrain", 
                               headers={'Authorization': request.headers.get('Authorization')},
                               timeout=300)  # Longer timeout for training
        return jsonify(response.json()), response.status_code
    except requests.RequestException as e:
        return jsonify({'error': 'Model training service unavailable'}), 503

# Analytics endpoints
@app.route('/api/analytics/statistics', methods=['GET'])
@require_auth
def get_statistics():
    """Get analytics statistics"""
    try:
        response = requests.get(f"{SERVICES['fastapi_clinical']}/analytics/statistics", 
                              headers={'Authorization': request.headers.get('Authorization')},
                              timeout=10)
        return jsonify(response.json()), response.status_code
    except requests.RequestException as e:
        return jsonify({'error': 'Analytics service unavailable'}), 503

# Error handlers
@app.errorhandler(HTTPException)
def handle_http_exception(e):
    return jsonify({'error': e.description}), e.code

@app.errorhandler(Exception)
def handle_exception(e):
    logger.error(f"Unhandled exception: {str(e)}")
    return jsonify({'error': 'Internal server error'}), 500

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 8080))
    app.run(host='0.0.0.0', port=port, debug=True) 