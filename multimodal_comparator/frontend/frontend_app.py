#!/usr/bin/env python3
"""
Medical AI Frontend Application
Python-based web interface using Flask and modern web technologies
"""

from flask import Flask, render_template, request, jsonify, redirect, url_for, session, flash
from flask_socketio import SocketIO, emit
import requests
import json
import logging
from datetime import datetime
import os
from functools import wraps
import jwt

# Import unified systems
from config import get_config, init_config
from utils.logger import get_logger, setup_logging
from utils.auth import auth_manager, create_session, verify_session, validate_email, validate_password
from database_integration import DatabaseManager

# Initialize configuration and logging
config = init_config()
setup_logging(config)
logger = get_logger('frontend')

app = Flask(__name__)
app.config['SECRET_KEY'] = config.api.secret_key
app.config['API_BASE_URL'] = config.services.api_gateway_url + '/api'

# Initialize SocketIO for real-time features
socketio = SocketIO(app, cors_allowed_origins="*")

# API Gateway URL
API_GATEWAY = app.config['API_BASE_URL']

# Initialize database manager
db_manager = DatabaseManager(config.database.type, config.database.url)

def login_required(f):
    """Decorator to require login"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_token' not in session:
            return redirect(url_for('login'))
        
        # Verify session token
        if not verify_session(session['user_token']):
            session.clear()
            flash('Session expired. Please login again.', 'warning')
            return redirect(url_for('login'))
            
        return f(*args, **kwargs)
    return decorated_function

def get_api_headers():
    """Get headers for API requests"""
    headers = {'Content-Type': 'application/json'}
    if 'user_token' in session:
        headers['Authorization'] = f"Bearer {session['user_token']}"
    return headers

@app.route('/')
def index():
    """Home page"""
    return render_template('index.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    """Login page"""
    if request.method == 'POST':
        try:
            data = {
                'email': request.form['email'],
                'password': request.form['password']
            }
            
            response = requests.post(f"{API_GATEWAY}/auth/login", 
                                   json=data, headers=get_api_headers())
            
            if response.status_code == 200:
                result = response.json()
                session['user_token'] = result.get('access_token') or result.get('token')
                session['user_email'] = data['email']
                flash('Login successful!', 'success')
                return redirect(url_for('dashboard'))
            else:
                flash('Login failed. Please check your credentials.', 'error')
                
        except Exception as e:
            logger.error(f"Login error: {str(e)}")
            flash('Login failed. Please try again.', 'error')
    
    return render_template('login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    """Registration page"""
    if request.method == 'POST':
        try:
            data = {
                'email': request.form['email'],
                'password': request.form['password'],
                'name': request.form['name']
            }
            
            response = requests.post(f"{API_GATEWAY}/auth/register", 
                                   json=data, headers=get_api_headers())
            
            if response.status_code in [200, 201]:
                flash('Registration successful! Please login.', 'success')
                return redirect(url_for('login'))
            else:
                flash('Registration failed. Please try again.', 'error')
                
        except Exception as e:
            logger.error(f"Registration error: {str(e)}")
            flash('Registration failed. Please try again.', 'error')
    
    return render_template('register.html')

@app.route('/logout')
def logout():
    """Logout user"""
    session.clear()
    flash('You have been logged out.', 'info')
    return redirect(url_for('index'))

@app.route('/dashboard')
@login_required
def dashboard():
    """Dashboard page"""
    try:
        # Get system statistics
        stats_response = requests.get(f"{API_GATEWAY}/analytics/statistics", 
                                    headers=get_api_headers())
        stats = stats_response.json() if stats_response.status_code == 200 else {}
        
        # Get recent patients
        patients_response = requests.get(f"{API_GATEWAY}/patients?limit=5", 
                                       headers=get_api_headers())
        patients = patients_response.json() if patients_response.status_code == 200 else {}
        
        return render_template('dashboard.html', stats=stats, patients=patients)
        
    except Exception as e:
        logger.error(f"Dashboard error: {str(e)}")
        flash('Error loading dashboard data.', 'error')
        return render_template('dashboard.html', stats={}, patients={})

@app.route('/predict')
@login_required
def predict():
    """Prediction page"""
    return render_template('predict.html')

@app.route('/api/predict', methods=['POST'])
@login_required
def make_prediction():
    """Make prediction API endpoint"""
    try:
        data = request.json
        
        # Route to ML models service
        response = requests.post(f"{API_GATEWAY}/predict", 
                               json=data, headers=get_api_headers())
        
        if response.status_code == 200:
            return jsonify(response.json())
        else:
            return jsonify({'error': 'Prediction failed'}), 400
            
    except Exception as e:
        logger.error(f"Prediction error: {str(e)}")
        return jsonify({'error': str(e)}), 500

@app.route('/patients')
@login_required
def patients():
    """Patients page"""
    try:
        page = request.args.get('page', 1, type=int)
        limit = request.args.get('limit', 20, type=int)
        skip = (page - 1) * limit
        
        response = requests.get(f"{API_GATEWAY}/patients?skip={skip}&limit={limit}", 
                              headers=get_api_headers())
        
        if response.status_code == 200:
            data = response.json()
            return render_template('patients.html', patients=data)
        else:
            flash('Error loading patients.', 'error')
            return render_template('patients.html', patients={})
            
    except Exception as e:
        logger.error(f"Patients error: {str(e)}")
        flash('Error loading patients.', 'error')
        return render_template('patients.html', patients={})

@app.route('/patient/<patient_id>')
@login_required
def patient_detail(patient_id):
    """Patient detail page"""
    try:
        response = requests.get(f"{API_GATEWAY}/patients/{patient_id}", 
                              headers=get_api_headers())
        
        if response.status_code == 200:
            patient = response.json()
            return render_template('patient_detail.html', patient=patient)
        else:
            flash('Patient not found.', 'error')
            return redirect(url_for('patients'))
            
    except Exception as e:
        logger.error(f"Patient detail error: {str(e)}")
        flash('Error loading patient details.', 'error')
        return redirect(url_for('patients'))

@app.route('/models')
@login_required
def models():
    """Models page"""
    try:
        # Get model performance
        response = requests.get(f"{API_GATEWAY}/model/performance", 
                              headers=get_api_headers())
        
        if response.status_code == 200:
            performance = response.json()
            return render_template('models.html', performance=performance)
        else:
            flash('Error loading model data.', 'error')
            return render_template('models.html', performance={})
            
    except Exception as e:
        logger.error(f"Models error: {str(e)}")
        flash('Error loading model data.', 'error')
        return render_template('models.html', performance={})

@app.route('/api/retrain', methods=['POST'])
@login_required
def retrain_models():
    """Retrain models API endpoint"""
    try:
        response = requests.post(f"{API_GATEWAY}/model/retrain", 
                               headers=get_api_headers())
        
        if response.status_code == 200:
            return jsonify(response.json())
        else:
            return jsonify({'error': 'Retraining failed'}), 400
            
    except Exception as e:
        logger.error(f"Retraining error: {str(e)}")
        return jsonify({'error': str(e)}), 500

@app.route('/analytics')
@login_required
def analytics():
    """Analytics page"""
    try:
        # Get statistics
        response = requests.get(f"{API_GATEWAY}/analytics/statistics", 
                              headers=get_api_headers())
        
        if response.status_code == 200:
            stats = response.json()
            return render_template('analytics.html', stats=stats)
        else:
            flash('Error loading analytics data.', 'error')
            return render_template('analytics.html', stats={})
            
    except Exception as e:
        logger.error(f"Analytics error: {str(e)}")
        flash('Error loading analytics data.', 'error')
        return render_template('analytics.html', stats={})

@app.route('/health')
def health():
    """Health check endpoint"""
    try:
        response = requests.get(f"{API_GATEWAY}/health")
        if response.status_code == 200:
            return jsonify({'status': 'healthy', 'frontend': 'ok', 'api': response.json()})
        else:
            return jsonify({'status': 'unhealthy', 'frontend': 'ok', 'api': 'error'})
    except Exception as e:
        return jsonify({'status': 'unhealthy', 'frontend': 'ok', 'api': str(e)})

# SocketIO events for real-time features
@socketio.on('connect')
def handle_connect():
    """Handle client connection"""
    logger.info('Client connected')
    emit('status', {'message': 'Connected to Medical AI System'})

@socketio.on('disconnect')
def handle_disconnect():
    """Handle client disconnection"""
    logger.info('Client disconnected')

@socketio.on('prediction_request')
def handle_prediction_request(data):
    """Handle real-time prediction requests"""
    try:
        response = requests.post(f"{API_GATEWAY}/predict", 
                               json=data, headers=get_api_headers())
        
        if response.status_code == 200:
            result = response.json()
            emit('prediction_result', result)
        else:
            emit('prediction_error', {'error': 'Prediction failed'})
            
    except Exception as e:
        logger.error(f"SocketIO prediction error: {str(e)}")
        emit('prediction_error', {'error': str(e)})

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 3000))
    socketio.run(app, host='0.0.0.0', port=port, debug=True) 