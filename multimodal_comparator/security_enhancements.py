#!/usr/bin/env python3
"""
Advanced Security Enhancements
تحسينات الأمان المتقدمة
"""

import jwt
import bcrypt
import hashlib
import secrets
import logging
from typing import Dict, Any, Optional
from datetime import datetime, timedelta
from dataclasses import dataclass
from enum import Enum
import ssl
import certifi

class SecurityLevel(Enum):
    """Security levels"""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"

@dataclass
class SecurityConfig:
    """Security configuration"""
    jwt_secret: str
    jwt_expiry_hours: int
    bcrypt_rounds: int
    rate_limit_requests: int
    rate_limit_window: int
    max_login_attempts: int
    session_timeout: int
    ssl_enabled: bool
    cors_origins: list
    allowed_ips: list

class AdvancedSecurityManager:
    """Advanced security management system"""
    
    def __init__(self, config: SecurityConfig):
        self.config = config
        self.logger = logging.getLogger(__name__)
        self.failed_attempts = {}
        self.blocked_ips = set()
        self.active_sessions = {}
        
    def generate_secure_token(self, user_id: str, permissions: list) -> str:
        """Generate secure JWT token"""
        payload = {
            'user_id': user_id,
            'permissions': permissions,
            'exp': datetime.utcnow() + timedelta(hours=self.config.jwt_expiry_hours),
            'iat': datetime.utcnow(),
            'jti': secrets.token_hex(16)
        }
        return jwt.encode(payload, self.config.jwt_secret, algorithm='HS256')
    
    def verify_token(self, token: str) -> Optional[Dict[str, Any]]:
        """Verify JWT token"""
        try:
            payload = jwt.decode(token, self.config.jwt_secret, algorithms=['HS256'])
            return payload
        except jwt.ExpiredSignatureError:
            self.logger.warning("Token expired")
            return None
        except jwt.InvalidTokenError:
            self.logger.warning("Invalid token")
            return None
    
    def hash_password(self, password: str) -> str:
        """Hash password with bcrypt"""
        salt = bcrypt.gensalt(rounds=self.config.bcrypt_rounds)
        return bcrypt.hashpw(password.encode('utf-8'), salt).decode('utf-8')
    
    def verify_password(self, password: str, hashed: str) -> bool:
        """Verify password against hash"""
        return bcrypt.checkpw(password.encode('utf-8'), hashed.encode('utf-8'))
    
    def check_rate_limit(self, ip: str, endpoint: str) -> bool:
        """Check rate limiting"""
        key = f"{ip}:{endpoint}"
        current_time = datetime.utcnow()
        
        if key not in self.failed_attempts:
            self.failed_attempts[key] = []
        
        # Remove old attempts
        self.failed_attempts[key] = [
            attempt for attempt in self.failed_attempts[key]
            if current_time - attempt < timedelta(seconds=self.config.rate_limit_window)
        ]
        
        if len(self.failed_attempts[key]) >= self.config.rate_limit_requests:
            return False
        
        self.failed_attempts[key].append(current_time)
        return True
    
    def check_ip_whitelist(self, ip: str) -> bool:
        """Check if IP is whitelisted"""
        return ip in self.config.allowed_ips
    
    def log_security_event(self, event_type: str, details: Dict[str, Any]):
        """Log security events"""
        self.logger.warning(f"Security Event - {event_type}: {details}")
    
    def generate_ssl_context(self) -> ssl.SSLContext:
        """Generate SSL context for secure connections"""
        context = ssl.create_default_context(cafile=certifi.where())
        context.check_hostname = True
        context.verify_mode = ssl.CERT_REQUIRED
        return context

class SecurityMiddleware:
    """Security middleware for Flask applications"""
    
    def __init__(self, security_manager: AdvancedSecurityManager):
        self.security_manager = security_manager
    
    def __call__(self, request):
        """Process request through security checks"""
        client_ip = request.remote_addr
        
        # Check IP whitelist
        if not self.security_manager.check_ip_whitelist(client_ip):
            return {"error": "IP not allowed"}, 403
        
        # Check rate limiting
        if not self.security_manager.check_rate_limit(client_ip, request.endpoint):
            return {"error": "Rate limit exceeded"}, 429
        
        # Verify authentication for protected endpoints
        if self._is_protected_endpoint(request.endpoint):
            auth_header = request.headers.get('Authorization')
            if not auth_header:
                return {"error": "Authentication required"}, 401
            
            token = auth_header.replace('Bearer ', '')
            payload = self.security_manager.verify_token(token)
            if not payload:
                return {"error": "Invalid token"}, 401
        
        return None  # Continue processing
    
    def _is_protected_endpoint(self, endpoint: str) -> bool:
        """Check if endpoint requires authentication"""
        protected_endpoints = [
            '/api/admin',
            '/api/integration/orchestrate',
            '/api/integration/recovery',
            '/api/database'
        ]
        return any(ep in endpoint for ep in protected_endpoints)

# Usage example
if __name__ == "__main__":
    # Security configuration
    security_config = SecurityConfig(
        jwt_secret=secrets.token_hex(32),
        jwt_expiry_hours=24,
        bcrypt_rounds=12,
        rate_limit_requests=100,
        rate_limit_window=3600,
        max_login_attempts=5,
        session_timeout=3600,
        ssl_enabled=True,
        cors_origins=['http://localhost:3000'],
        allowed_ips=['127.0.0.1', '::1']
    )
    
    # Initialize security manager
    security_manager = AdvancedSecurityManager(security_config)
    
    print("🔒 Advanced Security System Initialized")
    print(f"JWT Secret: {security_config.jwt_secret[:16]}...")
    print(f"BCrypt Rounds: {security_config.bcrypt_rounds}")
    print(f"Rate Limit: {security_config.rate_limit_requests} requests per {security_config.rate_limit_window} seconds") 