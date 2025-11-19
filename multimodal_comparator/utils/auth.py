#!/usr/bin/env python3
"""
Unified Authentication System for Medical AI System
نظام المصادقة الموحد لنظام الذكاء الاصطناعي الطبي
"""

import jwt
import bcrypt
import secrets
import hashlib
from datetime import datetime, timedelta
from typing import Dict, Any, Optional, Union
from functools import wraps
import re

class AuthManager:
    """Authentication and authorization manager"""
    
    def __init__(self, secret_key: str = None):
        self.secret_key = secret_key or self._generate_secret_key()
        self.algorithm = 'HS256'
        self.token_expiration = timedelta(hours=24)
        self.refresh_token_expiration = timedelta(days=30)
        
    def _generate_secret_key(self) -> str:
        """Generate a secure secret key"""
        return secrets.token_urlsafe(32)
    
    def hash_password(self, password: str) -> str:
        """Hash password using bcrypt"""
        salt = bcrypt.gensalt()
        hashed = bcrypt.hashpw(password.encode('utf-8'), salt)
        return hashed.decode('utf-8')
    
    def verify_password(self, password: str, hashed: str) -> bool:
        """Verify password against hash"""
        try:
            return bcrypt.checkpw(password.encode('utf-8'), hashed.encode('utf-8'))
        except Exception:
            return False
    
    def generate_token(self, user_data: Dict[str, Any], 
                      expiration: timedelta = None) -> str:
        """Generate JWT token"""
        if expiration is None:
            expiration = self.token_expiration
            
        payload = {
            'user_id': user_data.get('id'),
            'email': user_data.get('email'),
            'name': user_data.get('name'),
            'role': user_data.get('role', 'user'),
            'iat': datetime.utcnow(),
            'exp': datetime.utcnow() + expiration,
            'type': 'access'
        }
        
        return jwt.encode(payload, self.secret_key, algorithm=self.algorithm)
    
    def generate_refresh_token(self, user_data: Dict[str, Any]) -> str:
        """Generate refresh token"""
        payload = {
            'user_id': user_data.get('id'),
            'email': user_data.get('email'),
            'iat': datetime.utcnow(),
            'exp': datetime.utcnow() + self.refresh_token_expiration,
            'type': 'refresh'
        }
        
        return jwt.encode(payload, self.secret_key, algorithm=self.algorithm)
    
    def verify_token(self, token: str) -> Optional[Dict[str, Any]]:
        """Verify and decode JWT token"""
        try:
            payload = jwt.decode(token, self.secret_key, algorithms=[self.algorithm])
            return payload
        except jwt.ExpiredSignatureError:
            return None
        except jwt.InvalidTokenError:
            return None
    
    def refresh_access_token(self, refresh_token: str) -> Optional[str]:
        """Generate new access token from refresh token"""
        payload = self.verify_token(refresh_token)
        if not payload or payload.get('type') != 'refresh':
            return None
        
        user_data = {
            'id': payload.get('user_id'),
            'email': payload.get('email')
        }
        
        return self.generate_token(user_data)
    
    def generate_password_reset_token(self, user_email: str) -> str:
        """Generate password reset token"""
        payload = {
            'email': user_email,
            'iat': datetime.utcnow(),
            'exp': datetime.utcnow() + timedelta(hours=1),
            'type': 'password_reset'
        }
        
        return jwt.encode(payload, self.secret_key, algorithm=self.algorithm)
    
    def verify_password_reset_token(self, token: str) -> Optional[str]:
        """Verify password reset token and return email"""
        payload = self.verify_token(token)
        if payload and payload.get('type') == 'password_reset':
            return payload.get('email')
        return None

# Global auth manager instance
auth_manager = AuthManager()

# Validation functions
def validate_email(email: str) -> bool:
    """Validate email format"""
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return bool(re.match(pattern, email))

def validate_password(password: str) -> Dict[str, Any]:
    """Validate password strength"""
    result = {
        'valid': True,
        'errors': [],
        'strength': 'weak'
    }
    
    if len(password) < 8:
        result['valid'] = False
        result['errors'].append('Password must be at least 8 characters long')
    
    if not re.search(r'[A-Z]', password):
        result['valid'] = False
        result['errors'].append('Password must contain at least one uppercase letter')
    
    if not re.search(r'[a-z]', password):
        result['valid'] = False
        result['errors'].append('Password must contain at least one lowercase letter')
    
    if not re.search(r'\d', password):
        result['valid'] = False
        result['errors'].append('Password must contain at least one digit')
    
    if not re.search(r'[!@#$%^&*(),.?":{}|<>]', password):
        result['valid'] = False
        result['errors'].append('Password must contain at least one special character')
    
    # Calculate strength
    if len(password) >= 12 and len(result['errors']) == 0:
        result['strength'] = 'strong'
    elif len(password) >= 8 and len(result['errors']) <= 2:
        result['strength'] = 'medium'
    
    return result

def validate_username(username: str) -> Dict[str, Any]:
    """Validate username format"""
    result = {
        'valid': True,
        'errors': []
    }
    
    if len(username) < 3:
        result['valid'] = False
        result['errors'].append('Username must be at least 3 characters long')
    
    if len(username) > 20:
        result['valid'] = False
        result['errors'].append('Username must be no more than 20 characters long')
    
    if not re.match(r'^[a-zA-Z0-9_]+$', username):
        result['valid'] = False
        result['errors'].append('Username can only contain letters, numbers, and underscores')
    
    return result

# Authentication decorators
def require_auth(f):
    """Decorator to require authentication"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        from flask import request, jsonify
        
        auth_header = request.headers.get('Authorization')
        if not auth_header or not auth_header.startswith('Bearer '):
            return jsonify({'error': 'Authentication required'}), 401
        
        token = auth_header.split(' ')[1]
        payload = auth_manager.verify_token(token)
        
        if not payload:
            return jsonify({'error': 'Invalid or expired token'}), 401
        
        # Add user info to request
        request.user = payload
        return f(*args, **kwargs)
    
    return decorated_function

def require_role(required_role: str):
    """Decorator to require specific role"""
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            from flask import request, jsonify
            
            if not hasattr(request, 'user'):
                return jsonify({'error': 'Authentication required'}), 401
            
            user_role = request.user.get('role', 'user')
            if user_role != required_role and user_role != 'admin':
                return jsonify({'error': 'Insufficient permissions'}), 403
            
            return f(*args, **kwargs)
        
        return decorated_function
    return decorator

def require_permission(permission: str):
    """Decorator to require specific permission"""
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            from flask import request, jsonify
            
            if not hasattr(request, 'user'):
                return jsonify({'error': 'Authentication required'}), 401
            
            user_role = request.user.get('role', 'user')
            user_permissions = get_role_permissions(user_role)
            
            if permission not in user_permissions:
                return jsonify({'error': 'Insufficient permissions'}), 403
            
            return f(*args, **kwargs)
        
        return decorated_function
    return decorator

# Role-based permissions
ROLE_PERMISSIONS = {
    'admin': [
        'read_users', 'write_users', 'delete_users',
        'read_patients', 'write_patients', 'delete_patients',
        'read_predictions', 'write_predictions', 'delete_predictions',
        'read_models', 'write_models', 'delete_models',
        'read_logs', 'write_logs', 'delete_logs',
        'system_admin', 'backup_restore'
    ],
    'doctor': [
        'read_patients', 'write_patients',
        'read_predictions', 'write_predictions',
        'read_models'
    ],
    'nurse': [
        'read_patients', 'write_patients',
        'read_predictions'
    ],
    'lab_tech': [
        'read_patients', 'write_patients',
        'read_predictions', 'write_predictions',
        'read_models'
    ],
    'user': [
        'read_own_data', 'write_own_data'
    ]
}

def get_role_permissions(role: str) -> list:
    """Get permissions for a role"""
    return ROLE_PERMISSIONS.get(role, [])

def has_permission(user_role: str, permission: str) -> bool:
    """Check if user role has specific permission"""
    permissions = get_role_permissions(user_role)
    return permission in permissions

# Rate limiting
class RateLimiter:
    """Simple rate limiter"""
    
    def __init__(self):
        self.requests = {}
        self.limits = {
            'login': {'requests': 5, 'window': 300},  # 5 requests per 5 minutes
            'register': {'requests': 3, 'window': 3600},  # 3 requests per hour
            'password_reset': {'requests': 3, 'window': 3600},  # 3 requests per hour
            'api': {'requests': 100, 'window': 3600}  # 100 requests per hour
        }
    
    def is_allowed(self, identifier: str, action: str) -> bool:
        """Check if request is allowed"""
        import time
        
        now = time.time()
        limit_config = self.limits.get(action, self.limits['api'])
        
        if identifier not in self.requests:
            self.requests[identifier] = {}
        
        if action not in self.requests[identifier]:
            self.requests[identifier][action] = []
        
        # Clean old requests
        window_start = now - limit_config['window']
        self.requests[identifier][action] = [
            req_time for req_time in self.requests[identifier][action]
            if req_time > window_start
        ]
        
        # Check limit
        if len(self.requests[identifier][action]) >= limit_config['requests']:
            return False
        
        # Add current request
        self.requests[identifier][action].append(now)
        return True

# Global rate limiter
rate_limiter = RateLimiter()

# Security utilities
def generate_csrf_token() -> str:
    """Generate CSRF token"""
    return secrets.token_urlsafe(32)

def verify_csrf_token(token: str, session_token: str) -> bool:
    """Verify CSRF token"""
    return token == session_token

def sanitize_input(input_string: str) -> str:
    """Sanitize user input"""
    if not isinstance(input_string, str):
        return str(input_string)
    
    # Remove potentially dangerous characters
    dangerous_chars = ['<', '>', '"', "'", '&', '\x00']
    for char in dangerous_chars:
        input_string = input_string.replace(char, '')
    
    return input_string.strip()

def hash_sensitive_data(data: str) -> str:
    """Hash sensitive data for logging"""
    return hashlib.sha256(data.encode()).hexdigest()[:8]

# Session management
class SessionManager:
    """Session management"""
    
    def __init__(self):
        self.sessions = {}
    
    def create_session(self, user_id: str, user_data: Dict[str, Any]) -> str:
        """Create new session"""
        session_id = secrets.token_urlsafe(32)
        self.sessions[session_id] = {
            'user_id': user_id,
            'user_data': user_data,
            'created_at': datetime.utcnow(),
            'last_activity': datetime.utcnow()
        }
        return session_id
    
    def get_session(self, session_id: str) -> Optional[Dict[str, Any]]:
        """Get session data"""
        if session_id in self.sessions:
            session = self.sessions[session_id]
            session['last_activity'] = datetime.utcnow()
            return session
        return None
    
    def destroy_session(self, session_id: str) -> bool:
        """Destroy session"""
        if session_id in self.sessions:
            del self.sessions[session_id]
            return True
        return False
    
    def cleanup_expired_sessions(self, max_age_hours: int = 24):
        """Clean up expired sessions"""
        cutoff = datetime.utcnow() - timedelta(hours=max_age_hours)
        expired_sessions = [
            session_id for session_id, session in self.sessions.items()
            if session['last_activity'] < cutoff
        ]
        
        for session_id in expired_sessions:
            del self.sessions[session_id]

# Global instances
auth_manager = AuthManager()
rate_limiter = RateLimiter()
session_manager = SessionManager()

# Initialization functions
def init_security_system(config: Dict[str, Any] = None) -> AuthManager:
    """Initialize security system"""
    global auth_manager
    if config:
        auth_manager = AuthManager(config.get('secret_key'))
    return auth_manager

def get_security_manager() -> AuthManager:
    """Get global security manager"""
    return auth_manager

# Utility functions
def get_current_user():
    """Get current user from request context"""
    from flask import request
    return getattr(request, 'user', None)

def is_admin(user_role: str) -> bool:
    """Check if user is admin"""
    return user_role == 'admin'

def is_authenticated() -> bool:
    """Check if user is authenticated"""
    return get_current_user() is not None
