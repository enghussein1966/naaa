#!/usr/bin/env python3
"""
Global AI Data Integration Web Interface
واجهة الويب لتكامل بيانات الذكاء الاصطناعي العالمية
"""

from flask import Flask, render_template, request, jsonify, redirect, url_for, session, flash
from flask_cors import CORS
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, UserMixin, login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash, check_password_hash
import json
import asyncio
import threading
import time
from datetime import datetime, timedelta
from typing import Dict, List, Any
import logging

# Import our global AI integration system
from global_ai_data_integration import global_ai_integration, GlobalAIDataSource, AITrainingData, AITrainingSession

app = Flask(__name__)
app.config['SECRET_KEY'] = 'your-secret-key-here'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///global_ai_system.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

CORS(app)
db = SQLAlchemy(app)
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# User Models
class User(UserMixin, db.Model):
    """User model for authentication"""
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(120), nullable=False)
    role = db.Column(db.String(20), default='user')  # admin, user, premium
    subscription_type = db.Column(db.String(20), default='free')  # free, basic, premium, enterprise
    subscription_expires = db.Column(db.DateTime)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    last_login = db.Column(db.DateTime)
    is_active = db.Column(db.Boolean, default=True)

class Subscription(db.Model):
    """Subscription model"""
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    plan_type = db.Column(db.String(20), nullable=False)  # free, basic, premium, enterprise
    start_date = db.Column(db.DateTime, default=datetime.utcnow)
    end_date = db.Column(db.DateTime)
    status = db.Column(db.String(20), default='active')  # active, expired, cancelled
    features = db.Column(db.JSON)  # Available features for this subscription

class AdminLog(db.Model):
    """Admin activity log"""
    id = db.Column(db.Integer, primary_key=True)
    admin_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    action = db.Column(db.String(100), nullable=False)
    details = db.Column(db.JSON)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# Routes
@app.route('/')
def index():
    """Main page"""
    return render_template('index.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    """Login page"""
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        user = User.query.filter_by(username=username).first()
        if user and check_password_hash(user.password_hash, password):
            login_user(user)
            user.last_login = datetime.utcnow()
            db.session.commit()
            
            if user.role == 'admin':
                return redirect(url_for('admin_dashboard'))
            else:
                return redirect(url_for('user_dashboard'))
        else:
            flash('Invalid username or password')
    
    return render_template('login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    """Registration page"""
    if request.method == 'POST':
        username = request.form.get('username')
        email = request.form.get('email')
        password = request.form.get('password')
        
        if User.query.filter_by(username=username).first():
            flash('Username already exists')
            return render_template('register.html')
        
        if User.query.filter_by(email=email).first():
            flash('Email already registered')
            return render_template('register.html')
        
        user = User(
            username=username,
            email=email,
            password_hash=generate_password_hash(password),
            role='user',
            subscription_type='free'
        )
        
        db.session.add(user)
        db.session.commit()
        
        flash('Registration successful! Please login.')
        return redirect(url_for('login'))
    
    return render_template('register.html')

@app.route('/logout')
@login_required
def logout():
    """Logout"""
    logout_user()
    return redirect(url_for('index'))

@app.route('/admin/dashboard')
@login_required
def admin_dashboard():
    """Admin dashboard"""
    if current_user.role != 'admin':
        flash('Access denied')
        return redirect(url_for('user_dashboard'))
    
    # Get system statistics
    stats = global_ai_integration.get_system_stats()
    
    # Get recent activities
    recent_logs = AdminLog.query.order_by(AdminLog.timestamp.desc()).limit(10).all()
    
    # Get user statistics
    total_users = User.query.count()
    active_users = User.query.filter_by(is_active=True).count()
    premium_users = User.query.filter_by(subscription_type='premium').count()
    
    return render_template('admin_dashboard.html', 
                         stats=stats, 
                         recent_logs=recent_logs,
                         total_users=total_users,
                         active_users=active_users,
                         premium_users=premium_users)

@app.route('/admin/users')
@login_required
def admin_users():
    """Manage users"""
    if current_user.role != 'admin':
        flash('Access denied')
        return redirect(url_for('user_dashboard'))
    
    users = User.query.all()
    return render_template('admin_users.html', users=users)

@app.route('/admin/user/<int:user_id>', methods=['GET', 'POST'])
@login_required
def admin_edit_user(user_id):
    """Edit user"""
    if current_user.role != 'admin':
        flash('Access denied')
        return redirect(url_for('user_dashboard'))
    
    user = User.query.get_or_404(user_id)
    
    if request.method == 'POST':
        user.role = request.form.get('role')
        user.subscription_type = request.form.get('subscription_type')
        user.is_active = request.form.get('is_active') == 'on'
        
        # Log admin action
        log = AdminLog(
            admin_id=current_user.id,
            action='edit_user',
            details={'user_id': user_id, 'changes': request.form.to_dict()}
        )
        db.session.add(log)
        db.session.commit()
        
        flash('User updated successfully')
        return redirect(url_for('admin_users'))
    
    return render_template('admin_edit_user.html', user=user)

@app.route('/admin/data_sources')
@login_required
def admin_data_sources():
    """Manage data sources"""
    if current_user.role != 'admin':
        flash('Access denied')
        return redirect(url_for('user_dashboard'))
    
    sources = global_ai_integration.data_sources
    return render_template('admin_data_sources.html', sources=sources)

@app.route('/admin/training_sessions')
@login_required
def admin_training_sessions():
    """View training sessions"""
    if current_user.role != 'admin':
        flash('Access denied')
        return redirect(url_for('user_dashboard'))
    
    sessions = AITrainingSession.query.order_by(AITrainingSession.start_time.desc()).all()
    return render_template('admin_training_sessions.html', sessions=sessions)

@app.route('/admin/system_stats')
@login_required
def admin_system_stats():
    """System statistics"""
    if current_user.role != 'admin':
        flash('Access denied')
        return redirect(url_for('user_dashboard'))
    
    stats = global_ai_integration.get_system_stats()
    return render_template('admin_system_stats.html', stats=stats)

@app.route('/user/dashboard')
@login_required
def user_dashboard():
    """User dashboard"""
    # Check subscription status
    if current_user.subscription_expires and current_user.subscription_expires < datetime.utcnow():
        current_user.subscription_type = 'free'
        db.session.commit()
        flash('Your subscription has expired. Please renew to access premium features.')
    
    return render_template('user_dashboard.html', user=current_user)

@app.route('/user/subscription')
@login_required
def user_subscription():
    """Subscription management"""
    subscription = Subscription.query.filter_by(user_id=current_user.id, status='active').first()
    return render_template('user_subscription.html', subscription=subscription)

@app.route('/user/upgrade_subscription', methods=['POST'])
@login_required
def upgrade_subscription():
    """Upgrade subscription"""
    plan_type = request.form.get('plan_type')
    
    # In a real application, you would integrate with a payment processor here
    # For now, we'll just update the subscription
    
    # Cancel current subscription
    current_sub = Subscription.query.filter_by(user_id=current_user.id, status='active').first()
    if current_sub:
        current_sub.status = 'cancelled'
    
    # Create new subscription
    new_sub = Subscription(
        user_id=current_user.id,
        plan_type=plan_type,
        start_date=datetime.utcnow(),
        end_date=datetime.utcnow() + timedelta(days=30),  # 30 days trial
        status='active',
        features=get_subscription_features(plan_type)
    )
    
    current_user.subscription_type = plan_type
    current_user.subscription_expires = new_sub.end_date
    
    db.session.add(new_sub)
    db.session.commit()
    
    flash(f'Subscription upgraded to {plan_type}')
    return redirect(url_for('user_subscription'))

def get_subscription_features(plan_type: str) -> Dict:
    """Get features for subscription plan"""
    features = {
        'free': {
            'ai_queries_per_day': 10,
            'medical_data_access': False,
            'training_data_access': False,
            'admin_features': False
        },
        'basic': {
            'ai_queries_per_day': 100,
            'medical_data_access': True,
            'training_data_access': False,
            'admin_features': False
        },
        'premium': {
            'ai_queries_per_day': 1000,
            'medical_data_access': True,
            'training_data_access': True,
            'admin_features': False
        },
        'enterprise': {
            'ai_queries_per_day': -1,  # Unlimited
            'medical_data_access': True,
            'training_data_access': True,
            'admin_features': True
        }
    }
    return features.get(plan_type, features['free'])

# API Routes
@app.route('/api/ai/query', methods=['POST'])
@login_required
def api_ai_query():
    """Query AI models"""
    try:
        data = request.get_json()
        query = data.get('query')
        source = data.get('source', 'openai')
        data_type = data.get('data_type', 'text')
        
        # Check subscription limits
        if not check_query_limit(current_user):
            return jsonify({'error': 'Query limit exceeded for your subscription'}), 429
        
        # Run async query
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        result = loop.run_until_complete(global_ai_integration.fetch_ai_model_data(source, query, data_type))
        loop.close()
        
        # Log query
        log_query(current_user.id, source, query)
        
        return jsonify(result)
        
    except Exception as e:
        logger.error(f"Error in AI query: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/medical/query', methods=['POST'])
@login_required
def api_medical_query():
    """Query medical databases"""
    try:
        data = request.get_json()
        query = data.get('query')
        source = data.get('source', 'pubmed')
        
        # Check subscription access
        if not has_medical_access(current_user):
            return jsonify({'error': 'Medical data access requires premium subscription'}), 403
        
        # Run async query
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        result = loop.run_until_complete(global_ai_integration.fetch_medical_data(source, query))
        loop.close()
        
        return jsonify(result)
        
    except Exception as e:
        logger.error(f"Error in medical query: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/training/start', methods=['POST'])
@login_required
def api_start_training():
    """Start training session"""
    try:
        if not has_training_access(current_user):
            return jsonify({'error': 'Training access requires premium subscription'}), 403
        
        # Start training in background
        def start_training():
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            loop.run_until_complete(global_ai_integration.start_automatic_training())
            loop.close()
        
        thread = threading.Thread(target=start_training)
        thread.start()
        
        return jsonify({'message': 'Training started successfully'})
        
    except Exception as e:
        logger.error(f"Error starting training: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/training/status')
@login_required
def api_training_status():
    """Get training status"""
    try:
        sessions = AITrainingSession.query.filter_by(status='running').all()
        return jsonify([{
            'id': session.id,
            'name': session.session_name,
            'progress': session.progress,
            'start_time': session.start_time.isoformat() if session.start_time else None
        } for session in sessions])
        
    except Exception as e:
        logger.error(f"Error getting training status: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/system/stats')
@login_required
def api_system_stats():
    """Get system statistics"""
    try:
        if current_user.role != 'admin':
            return jsonify({'error': 'Admin access required'}), 403
        
        stats = global_ai_integration.get_system_stats()
        return jsonify(stats)
        
    except Exception as e:
        logger.error(f"Error getting system stats: {e}")
        return jsonify({'error': str(e)}), 500

# Helper functions
def check_query_limit(user: User) -> bool:
    """Check if user has exceeded query limit"""
    if user.subscription_type == 'enterprise':
        return True
    
    # Count today's queries
    today = datetime.utcnow().date()
    # This would need a proper query log table in production
    # For now, we'll use a simple approach
    
    features = get_subscription_features(user.subscription_type)
    daily_limit = features.get('ai_queries_per_day', 10)
    
    # In production, you would query a log table
    # For now, we'll assume they haven't exceeded
    return True

def has_medical_access(user: User) -> bool:
    """Check if user has medical data access"""
    features = get_subscription_features(user.subscription_type)
    return features.get('medical_data_access', False)

def has_training_access(user: User) -> bool:
    """Check if user has training access"""
    features = get_subscription_features(user.subscription_type)
    return features.get('training_data_access', False)

def log_query(user_id: int, source: str, query: str):
    """Log user query"""
    # In production, you would log to a database table
    logger.info(f"User {user_id} queried {source}: {query[:100]}...")

# Templates
@app.route('/templates/<template_name>')
def get_template(template_name):
    """Serve template files"""
    return render_template(f'{template_name}.html')

# Error handlers
@app.errorhandler(404)
def not_found_error(error):
    return render_template('404.html'), 404

@app.errorhandler(500)
def internal_error(error):
    db.session.rollback()
    return render_template('500.html'), 500

# Initialize database
def init_db():
    """Initialize database with default data"""
    with app.app_context():
        db.create_all()
        
        # Create admin user if not exists
        admin = User.query.filter_by(username='admin').first()
        if not admin:
            admin = User(
                username='admin',
                email='admin@globalai.com',
                password_hash=generate_password_hash('admin123'),
                role='admin',
                subscription_type='enterprise'
            )
            db.session.add(admin)
            db.session.commit()
            logger.info("Admin user created")

if __name__ == '__main__':
    init_db()
    app.run(debug=True, host='0.0.0.0', port=5010) 