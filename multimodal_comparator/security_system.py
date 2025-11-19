#!/usr/bin/env python3
"""
Advanced Security System for Medical AI
نظام الأمان المتقدم للذكاء الاصطناعي الطبي
"""

import hashlib
import hmac
import secrets
import base64
import json
import time
import logging
from datetime import datetime, timedelta
from typing import Dict, Any, List, Optional, Union
from functools import wraps
import re
import ipaddress
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
import jwt
import bcrypt

class EncryptionManager:
    """Advanced encryption manager"""
    
    def __init__(self, master_key: str = None):
        self.master_key = master_key or self._generate_master_key()
        self.fernet = self._create_fernet_cipher()
        self.logger = logging.getLogger('encryption_manager')
    
    def _generate_master_key(self) -> str:
        """Generate master encryption key"""
        return secrets.token_urlsafe(32)
    
    def _create_fernet_cipher(self) -> Fernet:
        """Create Fernet cipher"""
        # Derive key from master key
        kdf = PBKDF2HMAC(
            algorithm=hashes.SHA256(),
            length=32,
            salt=b'medical_ai_salt',
            iterations=100000,
        )
        key = base64.urlsafe_b64encode(kdf.derive(self.master_key.encode()))
        return Fernet(key)
    
    def encrypt_data(self, data: Union[str, bytes, dict]) -> str:
        """Encrypt sensitive data"""
        try:
            if isinstance(data, dict):
                data = json.dumps(data)
            elif isinstance(data, str):
                data = data.encode()
            
            encrypted_data = self.fernet.encrypt(data)
            return base64.urlsafe_b64encode(encrypted_data).decode()
            
        except Exception as e:
            self.logger.error(f"Encryption failed: {e}")
            raise
    
    def decrypt_data(self, encrypted_data: str) -> Union[str, dict]:
        """Decrypt sensitive data"""
        try:
            encrypted_bytes = base64.urlsafe_b64decode(encrypted_data.encode())
            decrypted_data = self.fernet.decrypt(encrypted_bytes)
            
            # Try to parse as JSON first
            try:
                return json.loads(decrypted_data.decode())
            except json.JSONDecodeError:
                return decrypted_data.decode()
                
        except Exception as e:
            self.logger.error(f"Decryption failed: {e}")
            raise
    
    def hash_sensitive_data(self, data: str, salt: str = None) -> str:
        """Hash sensitive data with salt"""
        if not salt:
            salt = secrets.token_hex(16)
        
        data_with_salt = f"{data}{salt}"
        hash_value = hashlib.sha256(data_with_salt.encode()).hexdigest()
        
        return f"{salt}:{hash_value}"
    
    def verify_hashed_data(self, data: str, hashed_data: str) -> bool:
        """Verify hashed data"""
        try:
            salt, hash_value = hashed_data.split(':', 1)
            data_with_salt = f"{data}{salt}"
            computed_hash = hashlib.sha256(data_with_salt.encode()).hexdigest()
            
            return hmac.compare_digest(hash_value, computed_hash)
            
        except Exception:
            return False

class SecurityValidator:
    """Security validation and sanitization"""
    
    def __init__(self):
        self.logger = logging.getLogger('security_validator')
        
        # Security patterns
        self.sql_injection_patterns = [
            r"(\b(SELECT|INSERT|UPDATE|DELETE|DROP|CREATE|ALTER|EXEC|UNION)\b)",
            r"(--|#|\/\*|\*\/)",
            r"(\b(OR|AND)\s+\d+\s*=\s*\d+)",
            r"(\b(OR|AND)\s+['\"].*['\"]\s*=\s*['\"].*['\"])"
        ]
        
        self.xss_patterns = [
            r"<script[^>]*>.*?</script>",
            r"javascript:",
            r"on\w+\s*=",
            r"<iframe[^>]*>",
            r"<object[^>]*>",
            r"<embed[^>]*>"
        ]
        
        self.path_traversal_patterns = [
            r"\.\.",
            r"\/\.\.\/",
            r"\\\.\.\\"
        ]
    
    def validate_input(self, input_data: str, input_type: str = 'general') -> Dict[str, Any]:
        """Validate and sanitize input data"""
        result = {
            'valid': True,
            'sanitized': input_data,
            'warnings': [],
            'errors': []
        }
        
        try:
            # Check for SQL injection
            if self._check_sql_injection(input_data):
                result['valid'] = False
                result['errors'].append('Potential SQL injection detected')
            
            # Check for XSS
            if self._check_xss(input_data):
                result['valid'] = False
                result['errors'].append('Potential XSS attack detected')
            
            # Check for path traversal
            if self._check_path_traversal(input_data):
                result['valid'] = False
                result['errors'].append('Potential path traversal detected')
            
            # Sanitize input
            result['sanitized'] = self._sanitize_input(input_data)
            
            # Type-specific validation
            if input_type == 'email':
                if not self._validate_email(input_data):
                    result['valid'] = False
                    result['errors'].append('Invalid email format')
            
            elif input_type == 'url':
                if not self._validate_url(input_data):
                    result['valid'] = False
                    result['errors'].append('Invalid URL format')
            
            elif input_type == 'filename':
                if not self._validate_filename(input_data):
                    result['valid'] = False
                    result['errors'].append('Invalid filename')
            
        except Exception as e:
            result['valid'] = False
            result['errors'].append(f'Validation error: {str(e)}')
        
        return result
    
    def _check_sql_injection(self, input_data: str) -> bool:
        """Check for SQL injection patterns"""
        input_lower = input_data.lower()
        for pattern in self.sql_injection_patterns:
            if re.search(pattern, input_lower, re.IGNORECASE):
                return True
        return False
    
    def _check_xss(self, input_data: str) -> bool:
        """Check for XSS patterns"""
        for pattern in self.xss_patterns:
            if re.search(pattern, input_data, re.IGNORECASE):
                return True
        return False
    
    def _check_path_traversal(self, input_data: str) -> bool:
        """Check for path traversal patterns"""
        for pattern in self.path_traversal_patterns:
            if re.search(pattern, input_data):
                return True
        return False
    
    def _sanitize_input(self, input_data: str) -> str:
        """Sanitize input data"""
        # Remove null bytes
        sanitized = input_data.replace('\x00', '')
        
        # Remove control characters
        sanitized = re.sub(r'[\x00-\x08\x0B\x0C\x0E-\x1F\x7F]', '', sanitized)
        
        # Escape HTML entities
        html_entities = {
            '<': '&lt;',
            '>': '&gt;',
            '&': '&amp;',
            '"': '&quot;',
            "'": '&#x27;',
            '/': '&#x2F;'
        }
        
        for char, entity in html_entities.items():
            sanitized = sanitized.replace(char, entity)
        
        return sanitized.strip()
    
    def _validate_email(self, email: str) -> bool:
        """Validate email format"""
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        return bool(re.match(pattern, email))
    
    def _validate_url(self, url: str) -> bool:
        """Validate URL format"""
        pattern = r'^https?:\/\/(www\.)?[-a-zA-Z0-9@:%._\+~#=]{1,256}\.[a-zA-Z0-9()]{1,6}\b([-a-zA-Z0-9()@:%_\+.~#?&//=]*)$'
        return bool(re.match(pattern, url))
    
    def _validate_filename(self, filename: str) -> bool:
        """Validate filename"""
        # Check for invalid characters
        invalid_chars = r'[<>:"/\\|?*]'
        if re.search(invalid_chars, filename):
            return False
        
        # Check for reserved names (Windows)
        reserved_names = ['CON', 'PRN', 'AUX', 'NUL', 'COM1', 'COM2', 'COM3', 'COM4', 'COM5', 'COM6', 'COM7', 'COM8', 'COM9', 'LPT1', 'LPT2', 'LPT3', 'LPT4', 'LPT5', 'LPT6', 'LPT7', 'LPT8', 'LPT9']
        if filename.upper() in reserved_names:
            return False
        
        return True

class AccessController:
    """Advanced access control system"""
    
    def __init__(self):
        self.logger = logging.getLogger('access_controller')
        self.ip_whitelist = set()
        self.ip_blacklist = set()
        self.rate_limits = {}
        self.failed_attempts = {}
        
        # Security policies
        self.max_failed_attempts = 5
        self.lockout_duration = 300  # 5 minutes
        self.rate_limit_window = 60  # 1 minute
        self.max_requests_per_window = 100
    
    def add_ip_to_whitelist(self, ip_address: str):
        """Add IP to whitelist"""
        try:
            ip = ipaddress.ip_address(ip_address)
            self.ip_whitelist.add(str(ip))
            self.logger.info(f"IP added to whitelist: {ip_address}")
        except ValueError:
            self.logger.error(f"Invalid IP address: {ip_address}")
    
    def add_ip_to_blacklist(self, ip_address: str):
        """Add IP to blacklist"""
        try:
            ip = ipaddress.ip_address(ip_address)
            self.ip_blacklist.add(str(ip))
            self.logger.info(f"IP added to blacklist: {ip_address}")
        except ValueError:
            self.logger.error(f"Invalid IP address: {ip_address}")
    
    def is_ip_allowed(self, ip_address: str) -> bool:
        """Check if IP is allowed"""
        try:
            ip = ipaddress.ip_address(ip_address)
            ip_str = str(ip)
            
            # Check blacklist first
            if ip_str in self.ip_blacklist:
                return False
            
            # Check whitelist
            if self.ip_whitelist and ip_str not in self.ip_whitelist:
                return False
            
            return True
            
        except ValueError:
            return False
    
    def check_rate_limit(self, identifier: str) -> bool:
        """Check rate limit for identifier"""
        current_time = time.time()
        
        if identifier not in self.rate_limits:
            self.rate_limits[identifier] = []
        
        # Clean old requests
        self.rate_limits[identifier] = [
            req_time for req_time in self.rate_limits[identifier]
            if current_time - req_time < self.rate_limit_window
        ]
        
        # Check limit
        if len(self.rate_limits[identifier]) >= self.max_requests_per_window:
            return False
        
        # Add current request
        self.rate_limits[identifier].append(current_time)
        return True
    
    def record_failed_attempt(self, identifier: str):
        """Record failed authentication attempt"""
        current_time = time.time()
        
        if identifier not in self.failed_attempts:
            self.failed_attempts[identifier] = []
        
        self.failed_attempts[identifier].append(current_time)
        
        # Clean old attempts
        self.failed_attempts[identifier] = [
            attempt_time for attempt_time in self.failed_attempts[identifier]
            if current_time - attempt_time < self.lockout_duration
        ]
        
        # Check if should be locked out
        if len(self.failed_attempts[identifier]) >= self.max_failed_attempts:
            self.logger.warning(f"Too many failed attempts for {identifier}")
            return True
        
        return False
    
    def is_locked_out(self, identifier: str) -> bool:
        """Check if identifier is locked out"""
        if identifier not in self.failed_attempts:
            return False
        
        current_time = time.time()
        recent_attempts = [
            attempt_time for attempt_time in self.failed_attempts[identifier]
            if current_time - attempt_time < self.lockout_duration
        ]
        
        return len(recent_attempts) >= self.max_failed_attempts
    
    def clear_failed_attempts(self, identifier: str):
        """Clear failed attempts for identifier"""
        if identifier in self.failed_attempts:
            del self.failed_attempts[identifier]

class SecurityAuditor:
    """Security audit and logging system"""
    
    def __init__(self):
        self.logger = logging.getLogger('security_auditor')
        self.audit_log = []
        self.max_audit_log_size = 10000
    
    def log_security_event(self, event_type: str, details: Dict[str, Any], 
                          severity: str = 'info', user_id: str = None, 
                          ip_address: str = None):
        """Log security event"""
        event = {
            'id': secrets.token_hex(8),
            'timestamp': datetime.now().isoformat(),
            'event_type': event_type,
            'severity': severity,
            'user_id': user_id,
            'ip_address': ip_address,
            'details': details
        }
        
        self.audit_log.append(event)
        
        # Trim log if too large
        if len(self.audit_log) > self.max_audit_log_size:
            self.audit_log = self.audit_log[-self.max_audit_log_size:]
        
        # Log to file
        self.logger.info(f"Security event: {event_type} - {details}")
        
        return event['id']
    
    def get_security_events(self, event_type: str = None, 
                           severity: str = None, limit: int = 100) -> List[Dict[str, Any]]:
        """Get security events"""
        events = self.audit_log
        
        if event_type:
            events = [e for e in events if e['event_type'] == event_type]
        
        if severity:
            events = [e for e in events if e['severity'] == severity]
        
        return events[-limit:] if limit else events
    
    def generate_security_report(self, start_date: datetime = None, 
                                end_date: datetime = None) -> Dict[str, Any]:
        """Generate security report"""
        if not start_date:
            start_date = datetime.now() - timedelta(days=30)
        if not end_date:
            end_date = datetime.now()
        
        # Filter events by date range
        filtered_events = [
            event for event in self.audit_log
            if start_date <= datetime.fromisoformat(event['timestamp']) <= end_date
        ]
        
        # Count events by type and severity
        event_counts = {}
        severity_counts = {}
        
        for event in filtered_events:
            event_type = event['event_type']
            severity = event['severity']
            
            event_counts[event_type] = event_counts.get(event_type, 0) + 1
            severity_counts[severity] = severity_counts.get(severity, 0) + 1
        
        return {
            'report_period': {
                'start_date': start_date.isoformat(),
                'end_date': end_date.isoformat()
            },
            'total_events': len(filtered_events),
            'event_counts': event_counts,
            'severity_counts': severity_counts,
            'recent_events': filtered_events[-10:] if filtered_events else []
        }

class SecurityManager:
    """Main security manager"""
    
    def __init__(self, config: Dict[str, Any] = None):
        self.config = config or {}
        self.logger = logging.getLogger('security_manager')
        
        self.encryption_manager = EncryptionManager()
        self.validator = SecurityValidator()
        self.access_controller = AccessController()
        self.auditor = SecurityAuditor()
        
        # Initialize security policies
        self._setup_security_policies()
    
    def _setup_security_policies(self):
        """Setup security policies"""
        # IP whitelist/blacklist
        whitelist = self.config.get('ip_whitelist', [])
        blacklist = self.config.get('ip_blacklist', [])
        
        for ip in whitelist:
            self.access_controller.add_ip_to_whitelist(ip)
        
        for ip in blacklist:
            self.access_controller.add_ip_to_blacklist(ip)
        
        # Rate limiting
        self.access_controller.max_requests_per_window = self.config.get('max_requests_per_window', 100)
        self.access_controller.rate_limit_window = self.config.get('rate_limit_window', 60)
        
        # Failed attempts
        self.access_controller.max_failed_attempts = self.config.get('max_failed_attempts', 5)
        self.access_controller.lockout_duration = self.config.get('lockout_duration', 300)
    
    def validate_request(self, request_data: Dict[str, Any], 
                        ip_address: str = None) -> Dict[str, Any]:
        """Validate incoming request"""
        result = {
            'allowed': True,
            'warnings': [],
            'errors': [],
            'security_score': 100
        }
        
        try:
            # Check IP access
            if ip_address:
                if not self.access_controller.is_ip_allowed(ip_address):
                    result['allowed'] = False
                    result['errors'].append('IP address not allowed')
                    result['security_score'] -= 50
                
                # Check rate limit
                if not self.access_controller.check_rate_limit(ip_address):
                    result['allowed'] = False
                    result['errors'].append('Rate limit exceeded')
                    result['security_score'] -= 30
            
            # Validate input data
            for key, value in request_data.items():
                if isinstance(value, str):
                    validation = self.validator.validate_input(value, key)
                    if not validation['valid']:
                        result['allowed'] = False
                        result['errors'].extend(validation['errors'])
                        result['security_score'] -= 20
                    
                    if validation['warnings']:
                        result['warnings'].extend(validation['warnings'])
                        result['security_score'] -= 5
            
            # Log security event
            if not result['allowed']:
                self.auditor.log_security_event(
                    'request_blocked',
                    {
                        'reason': result['errors'],
                        'request_data': request_data,
                        'security_score': result['security_score']
                    },
                    'warning',
                    ip_address=ip_address
                )
            
        except Exception as e:
            result['allowed'] = False
            result['errors'].append(f'Security validation error: {str(e)}')
            result['security_score'] = 0
        
        return result
    
    def encrypt_sensitive_data(self, data: Union[str, dict]) -> str:
        """Encrypt sensitive data"""
        return self.encryption_manager.encrypt_data(data)
    
    def decrypt_sensitive_data(self, encrypted_data: str) -> Union[str, dict]:
        """Decrypt sensitive data"""
        return self.encryption_manager.decrypt_data(encrypted_data)
    
    def hash_password(self, password: str) -> str:
        """Hash password securely"""
        salt = bcrypt.gensalt()
        hashed = bcrypt.hashpw(password.encode('utf-8'), salt)
        return hashed.decode('utf-8')
    
    def verify_password(self, password: str, hashed: str) -> bool:
        """Verify password"""
        try:
            return bcrypt.checkpw(password.encode('utf-8'), hashed.encode('utf-8'))
        except Exception:
            return False
    
    def generate_secure_token(self, data: dict, expiration_hours: int = 24) -> str:
        """Generate secure JWT token"""
        payload = {
            **data,
            'iat': datetime.utcnow(),
            'exp': datetime.utcnow() + timedelta(hours=expiration_hours),
            'jti': secrets.token_hex(16)  # JWT ID for tracking
        }
        
        return jwt.encode(payload, self.encryption_manager.master_key, algorithm='HS256')
    
    def verify_secure_token(self, token: str) -> Optional[dict]:
        """Verify secure JWT token"""
        try:
            payload = jwt.decode(token, self.encryption_manager.master_key, algorithms=['HS256'])
            return payload
        except jwt.ExpiredSignatureError:
            self.auditor.log_security_event('token_expired', {'token': token[:20] + '...'}, 'info')
            return None
        except jwt.InvalidTokenError:
            self.auditor.log_security_event('invalid_token', {'token': token[:20] + '...'}, 'warning')
            return None
    
    def get_security_status(self) -> Dict[str, Any]:
        """Get current security status"""
        return {
            'timestamp': datetime.now().isoformat(),
            'ip_whitelist_size': len(self.access_controller.ip_whitelist),
            'ip_blacklist_size': len(self.access_controller.ip_blacklist),
            'rate_limited_ips': len(self.access_controller.rate_limits),
            'locked_out_ips': len(self.access_controller.failed_attempts),
            'recent_security_events': len(self.auditor.get_security_events(limit=10)),
            'security_policies': {
                'max_requests_per_window': self.access_controller.max_requests_per_window,
                'rate_limit_window': self.access_controller.rate_limit_window,
                'max_failed_attempts': self.access_controller.max_failed_attempts,
                'lockout_duration': self.access_controller.lockout_duration
            }
        }

# Security decorators
def require_security_validation(security_manager: SecurityManager):
    """Decorator to require security validation"""
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            from flask import request, jsonify
            
            # Get request data
            request_data = request.get_json() or {}
            ip_address = request.remote_addr
            
            # Validate request
            validation_result = security_manager.validate_request(request_data, ip_address)
            
            if not validation_result['allowed']:
                return jsonify({
                    'error': 'Security validation failed',
                    'details': validation_result['errors'],
                    'security_score': validation_result['security_score']
                }), 403
            
            # Add security context to request
            request.security_context = validation_result
            
            return f(*args, **kwargs)
        
        return decorated_function
    return decorator

def log_security_event(event_type: str, severity: str = 'info'):
    """Decorator to log security events"""
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            from flask import request
            
            # Execute function
            result = f(*args, **kwargs)
            
            # Log security event
            security_manager = SecurityManager()
            security_manager.auditor.log_security_event(
                event_type,
                {
                    'endpoint': request.endpoint,
                    'method': request.method,
                    'user_agent': request.headers.get('User-Agent'),
                    'result': 'success' if hasattr(result, 'status_code') and result.status_code < 400 else 'failure'
                },
                severity,
                ip_address=request.remote_addr
            )
            
            return result
        
        return decorated_function
    return decorator

# Global security manager instance
security_manager = None

def get_security_manager() -> SecurityManager:
    """Get global security manager instance"""
    global security_manager
    if security_manager is None:
        security_manager = SecurityManager()
    return security_manager

def init_security_system(config: Dict[str, Any] = None) -> SecurityManager:
    """Initialize security system"""
    global security_manager
    security_manager = SecurityManager(config)
    return security_manager

if __name__ == '__main__':
    # Test security system
    security = SecurityManager()
    
    # Test encryption
    test_data = {'sensitive': 'medical data', 'patient_id': '12345'}
    encrypted = security.encrypt_sensitive_data(test_data)
    decrypted = security.decrypt_sensitive_data(encrypted)
    print(f"Encryption test: {test_data == decrypted}")
    
    # Test password hashing
    password = 'TestPassword123!'
    hashed = security.hash_password(password)
    verified = security.verify_password(password, hashed)
    print(f"Password hashing test: {verified}")
    
    # Test token generation
    token = security.generate_secure_token({'user_id': '123', 'role': 'admin'})
    payload = security.verify_secure_token(token)
    print(f"Token test: {payload is not None}")
    
    # Test request validation
    request_data = {'email': 'test@example.com', 'password': 'TestPassword123!'}
    validation = security.validate_request(request_data, '127.0.0.1')
    print(f"Request validation test: {validation['allowed']}")
    
    print("Security system tests completed")
