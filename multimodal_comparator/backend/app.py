#!/usr/bin/env python3
"""
Enhanced Multimodal Comparator Backend
Flask application with comprehensive API endpoints for multimodal data comparison
"""

from flask import Flask, request, jsonify, send_file
from flask_sqlalchemy import SQLAlchemy
from flask_cors import CORS
from flask_migrate import Migrate
from flask_jwt_extended import JWTManager, create_access_token, jwt_required, get_jwt_identity
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
import os
import uuid
import json
import numpy as np
import pandas as pd
from datetime import datetime, timedelta
import logging
from pathlib import Path
import hashlib
import mimetypes
from typing import Dict, List, Any, Optional
import asyncio
import aiofiles
from concurrent.futures import ThreadPoolExecutor
import threading

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize Flask app
app = Flask(__name__)

# Configuration
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'your-secret-key-here')
app.config['SQLALCHEMY_DATABASE_URI'] = os.environ.get('DATABASE_URL', 'sqlite:///multimodal_comparator.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['JWT_SECRET_KEY'] = os.environ.get('JWT_SECRET_KEY', 'jwt-secret-string')
app.config['JWT_ACCESS_TOKEN_EXPIRES'] = timedelta(hours=24)
app.config['UPLOAD_FOLDER'] = os.environ.get('UPLOAD_FOLDER', 'uploads')
app.config['MAX_CONTENT_LENGTH'] = 500 * 1024 * 1024  # 500MB max file size
app.config['ALLOWED_EXTENSIONS'] = {
    'image': {'png', 'jpg', 'jpeg', 'gif', 'bmp', 'webp', 'tiff'},
    'video': {'mp4', 'avi', 'mov', 'wmv', 'flv', 'webm', 'mkv'},
    'audio': {'mp3', 'wav', 'flac', 'aac', 'ogg', 'm4a', 'wma'},
    'text': {'txt', 'csv', 'json', 'xml', 'md', 'pdf', 'doc', 'docx'}
}

# Initialize extensions
db = SQLAlchemy(app)
migrate = Migrate(app, db)
jwt = JWTManager(app)
CORS(app)

# Create upload directory
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

# Database Models
class User(db.Model):
    """User model for authentication and user management"""
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(255), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    name = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(50), default='user')
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    last_login = db.Column(db.DateTime)
    
    # Relationships
    files = db.relationship('File', backref='owner', lazy='dynamic', cascade='all, delete-orphan')
    comparisons = db.relationship('Comparison', backref='user', lazy='dynamic', cascade='all, delete-orphan')
    
    def to_dict(self):
        return {
            'id': self.id,
            'email': self.email,
            'name': self.name,
            'role': self.role,
            'is_active': self.is_active,
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat(),
            'last_login': self.last_login.isoformat() if self.last_login else None
        }
    
    def set_password(self, password):
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

class File(db.Model):
    """File model for storing uploaded files metadata"""
    __tablename__ = 'files'
    
    id = db.Column(db.Integer, primary_key=True)
    filename = db.Column(db.String(255), nullable=False)
    original_filename = db.Column(db.String(255), nullable=False)
    file_path = db.Column(db.String(500), nullable=False)
    file_size = db.Column(db.BigInteger, nullable=False)
    file_type = db.Column(db.String(100), nullable=False)
    mime_type = db.Column(db.String(100), nullable=False)
    file_hash = db.Column(db.String(64), nullable=False, index=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # File processing status
    processing_status = db.Column(db.String(50), default='pending')  # pending, processing, completed, failed
    processing_error = db.Column(db.Text)
    file_metadata = db.Column(db.JSON)  # Store extracted metadata
    
    def to_dict(self):
        return {
            'id': self.id,
            'filename': self.filename,
            'original_filename': self.original_filename,
            'file_size': self.file_size,
            'file_type': self.file_type,
            'mime_type': self.mime_type,
            'processing_status': self.processing_status,
            'created_at': self.created_at.isoformat(),
            'metadata': self.file_metadata or {}
        }

class Comparison(db.Model):
    """Comparison model for storing comparison configurations and results"""
    __tablename__ = 'comparisons'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(255), nullable=False)
    description = db.Column(db.Text)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    algorithm = db.Column(db.String(100), nullable=False)
    parameters = db.Column(db.JSON)  # Algorithm-specific parameters
    status = db.Column(db.String(50), default='pending')  # pending, processing, completed, failed
    progress = db.Column(db.Float, default=0.0)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    started_at = db.Column(db.DateTime)
    completed_at = db.Column(db.DateTime)
    error_message = db.Column(db.Text)
    
    # Results
    results = db.Column(db.JSON)  # Store comparison results
    statistics = db.Column(db.JSON)  # Store comparison statistics
    
    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'description': self.description,
            'algorithm': self.algorithm,
            'parameters': self.parameters or {},
            'status': self.status,
            'progress': self.progress,
            'created_at': self.created_at.isoformat(),
            'started_at': self.started_at.isoformat() if self.started_at else None,
            'completed_at': self.completed_at.isoformat() if self.completed_at else None,
            'error_message': self.error_message,
            'results': self.results or {},
            'statistics': self.statistics or {}
        }

class ComparisonFile(db.Model):
    """Junction table for comparison-file relationships"""
    __tablename__ = 'comparison_files'
    
    id = db.Column(db.Integer, primary_key=True)
    comparison_id = db.Column(db.Integer, db.ForeignKey('comparisons.id'), nullable=False)
    file_id = db.Column(db.Integer, db.ForeignKey('files.id'), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Ensure unique combination
    __table_args__ = (db.UniqueConstraint('comparison_id', 'file_id'),)

# Utility Functions
def allowed_file(filename: str) -> tuple[bool, str]:
    """Check if file extension is allowed"""
    if '.' not in filename:
        return False, 'No file extension'
    
    ext = filename.rsplit('.', 1)[1].lower()
    
    for category, extensions in app.config['ALLOWED_EXTENSIONS'].items():
        if ext in extensions:
            return True, category
    
    return False, f'File type .{ext} not allowed'

def calculate_file_hash(file_path: str) -> str:
    """Calculate SHA-256 hash of file"""
    hash_sha256 = hashlib.sha256()
    with open(file_path, "rb") as f:
        for chunk in iter(lambda: f.read(4096), b""):
            hash_sha256.update(chunk)
    return hash_sha256.hexdigest()

def extract_file_metadata(file_path: str, file_type: str) -> Dict[str, Any]:
    """Extract metadata from uploaded file"""
    metadata = {
        'file_size': os.path.getsize(file_path),
        'created_at': datetime.fromtimestamp(os.path.getctime(file_path)).isoformat(),
        'modified_at': datetime.fromtimestamp(os.path.getmtime(file_path)).isoformat()
    }
    
    try:
        if file_type == 'image':
            from PIL import Image
            with Image.open(file_path) as img:
                metadata.update({
                    'width': img.width,
                    'height': img.height,
                    'format': img.format,
                    'mode': img.mode
                })
        elif file_type == 'video':
            import cv2
            cap = cv2.VideoCapture(file_path)
            if cap.isOpened():
                metadata.update({
                    'width': int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)),
                    'height': int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT)),
                    'fps': cap.get(cv2.CAP_PROP_FPS),
                    'duration': cap.get(cv2.CAP_PROP_FRAME_COUNT) / cap.get(cv2.CAP_PROP_FPS) if cap.get(cv2.CAP_PROP_FPS) > 0 else 0
                })
                cap.release()
        elif file_type == 'audio':
            import librosa
            y, sr = librosa.load(file_path, sr=None)
            metadata.update({
                'sample_rate': sr,
                'duration': len(y) / sr,
                'channels': 1 if y.ndim == 1 else y.shape[0]
            })
        elif file_type == 'text':
            with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                content = f.read()
                metadata.update({
                    'line_count': len(content.splitlines()),
                    'word_count': len(content.split()),
                    'char_count': len(content)
                })
    except Exception as e:
        logger.warning(f"Could not extract metadata for {file_path}: {str(e)}")
    
    return metadata

# API Routes

@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'timestamp': datetime.utcnow().isoformat(),
        'version': '1.0.0'
    })

# Authentication Routes
@app.route('/api/auth/register', methods=['POST'])
def register():
    """User registration endpoint"""
    try:
        data = request.get_json()
        
        # Validate required fields
        required_fields = ['name', 'email', 'password']
        for field in required_fields:
            if not data.get(field):
                return jsonify({
                    'success': False,
                    'message': f'{field} is required'
                }), 400
        
        # Check if user already exists
        if User.query.filter_by(email=data['email']).first():
            return jsonify({
                'success': False,
                'message': 'User with this email already exists'
            }), 409
        
        # Create new user
        user = User(
            name=data['name'],
            email=data['email'],
            role=data.get('role', 'user')
        )
        user.set_password(data['password'])
        
        db.session.add(user)
        db.session.commit()
        
        # Generate access token
        access_token = create_access_token(identity=user.id)
        
        return jsonify({
            'success': True,
            'message': 'User registered successfully',
            'token': access_token,
            'user': user.to_dict()
        }), 201
        
    except Exception as e:
        logger.error(f"Registration error: {str(e)}")
        db.session.rollback()
        return jsonify({
            'success': False,
            'message': 'Registration failed'
        }), 500

@app.route('/api/auth/login', methods=['POST'])
def login():
    """User login endpoint"""
    try:
        data = request.get_json()
        
        if not data.get('email') or not data.get('password'):
            return jsonify({
                'success': False,
                'message': 'Email and password are required'
            }), 400
        
        # Find user
        user = User.query.filter_by(email=data['email']).first()
        
        if not user or not user.check_password(data['password']):
            return jsonify({
                'success': False,
                'message': 'Invalid credentials'
            }), 401
        
        if not user.is_active:
            return jsonify({
                'success': False,
                'message': 'Account is deactivated'
            }), 401
        
        # Update last login
        user.last_login = datetime.utcnow()
        db.session.commit()
        
        # Generate access token
        access_token = create_access_token(identity=user.id)
        
        return jsonify({
            'success': True,
            'message': 'Login successful',
            'token': access_token,
            'user': user.to_dict()
        })
        
    except Exception as e:
        logger.error(f"Login error: {str(e)}")
        return jsonify({
            'success': False,
            'message': 'Login failed'
        }), 500

@app.route('/api/auth/me', methods=['GET'])
@jwt_required()
def get_current_user():
    """Get current user information"""
    try:
        user_id = get_jwt_identity()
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

@app.route('/api/auth/profile', methods=['PUT'])
@jwt_required()
def update_profile():
    """Update user profile"""
    try:
        user_id = get_jwt_identity()
        user = User.query.get(user_id)
        
        if not user:
            return jsonify({
                'success': False,
                'message': 'User not found'
            }), 404
        
        data = request.get_json()
        
        # Update allowed fields
        if 'name' in data:
            user.name = data['name']
        if 'email' in data:
            # Check if email is already taken
            existing_user = User.query.filter_by(email=data['email']).first()
            if existing_user and existing_user.id != user.id:
                return jsonify({
                    'success': False,
                    'message': 'Email already taken'
                }), 409
            user.email = data['email']
        if 'password' in data and data['password']:
            user.set_password(data['password'])
        
        user.updated_at = datetime.utcnow()
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Profile updated successfully',
            'user': user.to_dict()
        })
        
    except Exception as e:
        logger.error(f"Update profile error: {str(e)}")
        db.session.rollback()
        return jsonify({
            'success': False,
            'message': 'Failed to update profile'
        }), 500

# File Management Routes
@app.route('/api/files', methods=['GET'])
@jwt_required()
def get_files():
    """Get user's files"""
    try:
        user_id = get_jwt_identity()
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 20, type=int)
        file_type = request.args.get('type')
        
        query = File.query.filter_by(user_id=user_id)
        
        if file_type:
            query = query.filter_by(file_type=file_type)
        
        files = query.order_by(File.created_at.desc()).paginate(
            page=page, per_page=per_page, error_out=False
        )
        
        return jsonify({
            'success': True,
            'files': [file.to_dict() for file in files.items],
            'pagination': {
                'page': files.page,
                'pages': files.pages,
                'per_page': files.per_page,
                'total': files.total
            }
        })
        
    except Exception as e:
        logger.error(f"Get files error: {str(e)}")
        return jsonify({
            'success': False,
            'message': 'Failed to get files'
        }), 500

@app.route('/api/upload', methods=['POST'])
@jwt_required()
def upload_files():
    """Upload files endpoint"""
    try:
        user_id = get_jwt_identity()
        
        if 'files' not in request.files:
            return jsonify({
                'success': False,
                'message': 'No files provided'
            }), 400
        
        files = request.files.getlist('files')
        uploaded_files = []
        
        for file in files:
            if file.filename == '':
                continue
            
            # Check if file is allowed
            is_allowed, file_type = allowed_file(file.filename)
            if not is_allowed:
                continue
            
            # Generate unique filename
            file_extension = file.filename.rsplit('.', 1)[1].lower()
            unique_filename = f"{uuid.uuid4()}.{file_extension}"
            file_path = os.path.join(app.config['UPLOAD_FOLDER'], unique_filename)
            
            # Save file
            file.save(file_path)
            
            # Calculate file hash
            file_hash = calculate_file_hash(file_path)
            
            # Check if file already exists
            existing_file = File.query.filter_by(file_hash=file_hash, user_id=user_id).first()
            if existing_file:
                os.remove(file_path)  # Remove duplicate file
                uploaded_files.append(existing_file.to_dict())
                continue
            
            # Extract metadata
            metadata = extract_file_metadata(file_path, file_type)
            
            # Create file record
            db_file = File(
                filename=unique_filename,
                original_filename=file.filename,
                file_path=file_path,
                file_size=os.path.getsize(file_path),
                file_type=file_type,
                mime_type=file.content_type or mimetypes.guess_type(file_path)[0],
            file_hash=file_hash,
            user_id=user_id,
            file_metadata=metadata
            )
            
            db.session.add(db_file)
            uploaded_files.append(db_file.to_dict())
        
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': f'Successfully uploaded {len(uploaded_files)} files',
            'files': uploaded_files
        })
        
    except Exception as e:
        logger.error(f"Upload error: {str(e)}")
        db.session.rollback()
        return jsonify({
            'success': False,
            'message': 'Upload failed'
        }), 500

@app.route('/api/files/<int:file_id>', methods=['DELETE'])
@jwt_required()
def delete_file(file_id):
    """Delete a file"""
    try:
        user_id = get_jwt_identity()
        file = File.query.filter_by(id=file_id, user_id=user_id).first()
        
        if not file:
            return jsonify({
                'success': False,
                'message': 'File not found'
            }), 404
        
        # Delete physical file
        if os.path.exists(file.file_path):
            os.remove(file.file_path)
        
        # Delete database record
        db.session.delete(file)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'File deleted successfully'
        })
        
    except Exception as e:
        logger.error(f"Delete file error: {str(e)}")
        db.session.rollback()
        return jsonify({
            'success': False,
            'message': 'Failed to delete file'
        }), 500

# Comparison Routes
@app.route('/api/comparisons', methods=['GET'])
@jwt_required()
def get_comparisons():
    """Get user's comparisons"""
    try:
        user_id = get_jwt_identity()
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 20, type=int)
        status = request.args.get('status')
        search = request.args.get('search')
        
        query = Comparison.query.filter_by(user_id=user_id)
        
        if status:
            query = query.filter_by(status=status)
        
        if search:
            query = query.filter(Comparison.name.contains(search))
        
        comparisons = query.order_by(Comparison.created_at.desc()).paginate(
            page=page, per_page=per_page, error_out=False
        )
        
        return jsonify({
            'success': True,
            'results': [comparison.to_dict() for comparison in comparisons.items],
            'pagination': {
                'page': comparisons.page,
                'pages': comparisons.pages,
                'per_page': comparisons.per_page,
                'total': comparisons.total
            }
        })
        
    except Exception as e:
        logger.error(f"Get comparisons error: {str(e)}")
        return jsonify({
            'success': False,
            'message': 'Failed to get comparisons'
        }), 500

@app.route('/api/comparisons', methods=['POST'])
@jwt_required()
def create_comparison():
    """Create a new comparison"""
    try:
        user_id = get_jwt_identity()
        data = request.get_json()
        
        # Validate required fields
        if not data.get('name'):
            return jsonify({
                'success': False,
                'message': 'Comparison name is required'
            }), 400
        
        # Create comparison
        comparison = Comparison(
            name=data['name'],
            description=data.get('description', ''),
            user_id=user_id,
            algorithm=data.get('algorithm', 'cosine_similarity'),
            parameters=data.get('parameters', {})
        )
        
        db.session.add(comparison)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Comparison created successfully',
            'comparison': comparison.to_dict()
        }), 201
        
    except Exception as e:
        logger.error(f"Create comparison error: {str(e)}")
        db.session.rollback()
        return jsonify({
            'success': False,
            'message': 'Failed to create comparison'
        }), 500

@app.route('/api/comparisons/<int:comparison_id>', methods=['GET'])
@jwt_required()
def get_comparison(comparison_id):
    """Get specific comparison details"""
    try:
        user_id = get_jwt_identity()
        comparison = Comparison.query.filter_by(id=comparison_id, user_id=user_id).first()
        
        if not comparison:
            return jsonify({
                'success': False,
                'message': 'Comparison not found'
            }), 404
        
        return jsonify({
            'success': True,
            'comparison': comparison.to_dict()
        })
        
    except Exception as e:
        logger.error(f"Get comparison error: {str(e)}")
        return jsonify({
            'success': False,
            'message': 'Failed to get comparison'
        }), 500

@app.route('/api/comparisons/<int:comparison_id>', methods=['DELETE'])
@jwt_required()
def delete_comparison(comparison_id):
    """Delete a comparison"""
    try:
        user_id = get_jwt_identity()
        comparison = Comparison.query.filter_by(id=comparison_id, user_id=user_id).first()
        
        if not comparison:
            return jsonify({
                'success': False,
                'message': 'Comparison not found'
            }), 404
        
        db.session.delete(comparison)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Comparison deleted successfully'
        })
        
    except Exception as e:
        logger.error(f"Delete comparison error: {str(e)}")
        db.session.rollback()
        return jsonify({
            'success': False,
            'message': 'Failed to delete comparison'
        }), 500

# Algorithm Routes
@app.route('/api/algorithms', methods=['GET'])
def get_algorithms():
    """Get available comparison algorithms"""
    algorithms = [
        {
            'id': 'cosine_similarity',
            'name': 'Cosine Similarity',
            'description': 'Measures the cosine of the angle between two vectors',
            'parameters': {
                'threshold': {'type': 'float', 'default': 0.5, 'min': 0, 'max': 1}
            }
        },
        {
            'id': 'euclidean_distance',
            'name': 'Euclidean Distance',
            'description': 'Measures the straight-line distance between two points',
            'parameters': {
                'threshold': {'type': 'float', 'default': 0.5, 'min': 0, 'max': 1}
            }
        },
        {
            'id': 'manhattan_distance',
            'name': 'Manhattan Distance',
            'description': 'Measures the sum of absolute differences between coordinates',
            'parameters': {
                'threshold': {'type': 'float', 'default': 0.5, 'min': 0, 'max': 1}
            }
        },
        {
            'id': 'pearson_correlation',
            'name': 'Pearson Correlation',
            'description': 'Measures linear correlation between two variables',
            'parameters': {
                'threshold': {'type': 'float', 'default': 0.5, 'min': -1, 'max': 1}
            }
        },
        {
            'id': 'jaccard_similarity',
            'name': 'Jaccard Similarity',
            'description': 'Measures similarity between finite sample sets',
            'parameters': {
                'threshold': {'type': 'float', 'default': 0.5, 'min': 0, 'max': 1}
            }
        }
    ]
    
    return jsonify({
        'success': True,
        'algorithms': algorithms
    })

# Statistics Routes
@app.route('/api/stats', methods=['GET'])
@jwt_required()
def get_statistics():
    """Get user statistics"""
    try:
        user_id = get_jwt_identity()
        
        # File statistics
        total_files = File.query.filter_by(user_id=user_id).count()
        files_by_type = db.session.query(
            File.file_type, db.func.count(File.id)
        ).filter_by(user_id=user_id).group_by(File.file_type).all()
        
        # Comparison statistics
        total_comparisons = Comparison.query.filter_by(user_id=user_id).count()
        completed_comparisons = Comparison.query.filter_by(
            user_id=user_id, status='completed'
        ).count()
        
        # Recent activity
        recent_files = File.query.filter_by(user_id=user_id).order_by(
            File.created_at.desc()
        ).limit(5).all()
        
        recent_comparisons = Comparison.query.filter_by(user_id=user_id).order_by(
            Comparison.created_at.desc()
        ).limit(5).all()
        
        return jsonify({
            'success': True,
            'statistics': {
                'files': {
                    'total': total_files,
                    'by_type': dict(files_by_type)
                },
                'comparisons': {
                    'total': total_comparisons,
                    'completed': completed_comparisons,
                    'success_rate': (completed_comparisons / total_comparisons * 100) if total_comparisons > 0 else 0
                },
                'recent_activity': {
                    'files': [file.to_dict() for file in recent_files],
                    'comparisons': [comp.to_dict() for comp in recent_comparisons]
                }
            }
        })
        
    except Exception as e:
        logger.error(f"Get statistics error: {str(e)}")
        return jsonify({
            'success': False,
            'message': 'Failed to get statistics'
        }), 500

# Error Handlers
@app.errorhandler(404)
def not_found(error):
    return jsonify({
        'success': False,
        'message': 'Resource not found'
    }), 404

@app.errorhandler(500)
def internal_error(error):
    db.session.rollback()
    return jsonify({
        'success': False,
        'message': 'Internal server error'
    }), 500

# Database initialization
@app.cli.command("init-db")
def init_db():
    """Initialize the database"""
    db.create_all()
    
    # Create default admin user
    admin_user = User.query.filter_by(email='admin@multimodal.com').first()
    if not admin_user:
        admin_user = User(
            email='admin@multimodal.com',
            name='System Administrator',
            role='admin'
        )
        admin_user.set_password('admin123')
        db.session.add(admin_user)
        db.session.commit()
        print("Default admin user created!")
    
    print("Database initialized!")

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    
    app.run(debug=True, host='0.0.0.0', port=5000)
