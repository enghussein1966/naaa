"""
Advanced Security Layer for the Admin Training Dashboard.
Implements rate limiting, input validation, MFA, JWT authentication, and security middleware.
"""

import os
import re
import hashlib
import secrets
import logging
import pyotp
import jwt
from datetime import datetime, timedelta, timezone
from typing import Dict, Any, Optional, List, Union
from dataclasses import dataclass
from fastapi import HTTPException, Request, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from passlib.context import CryptContext
from pydantic import BaseModel, validator
import redis
from sqlalchemy.orm import Session

from database.models import User, AuditLog, UserStatus
from core.rbac import get_rbac_manager

logger = logging.getLogger(__name__)

# Security configuration
JWT_SECRET_KEY = os.getenv('JWT_SECRET_KEY', 'your-super-secret-jwt-key-change-in-production')
JWT_ALGORITHM = 'HS256'
JWT_EXPIRY_HOURS = int(os.getenv('JWT_EXPIRY_HOURS', '24'))
REFRESH_TOKEN_EXPIRY_DAYS = int(os.getenv('REFRESH_TOKEN_EXPIRY_DAYS', '7'))

# Password hashing
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# Redis for rate limiting and session management
try:
    redis_client = redis.Redis.from_url(os.getenv('REDIS_URL', 'redis://localhost:6379/1'))
    redis_client.ping()
    REDIS_AVAILABLE = True
except Exception as e:
    logger.warning(f"Redis not available for rate limiting: {e}")
    redis_client = None
    REDIS_AVAILABLE = False

@dataclass
class SecurityConfig:
    """Security configuration settings"""
    max_login_attempts: int = 5
    lockout_duration_minutes: int = 15
    password_min_length: int = 8
    password_require_uppercase: bool = True
    password_require_lowercase: bool = True
    password_require_digits: bool = True
    password_require_special: bool = True
    session_timeout_minutes: int = 60
    require_mfa_admin: bool = True
    allowed_file_extensions: List[str] = None
    max_file_size_mb: int = 1000
    
    def __post_init__(self):
        if self.allowed_file_extensions is None:
            self.allowed_file_extensions = [
                '.jpg', '.jpeg', '.png', '.bmp', '.tiff', '.webp',  # Images
                '.txt', '.json', '.csv', '.tsv', '.md',             # Text
                '.wav', '.mp3', '.flac', '.ogg', '.m4a',           # Audio
                '.mp4', '.avi', '.mov', '.wmv', '.mkv'             # Video
            ]

class PasswordValidator:
    """Validates password strength"""
    
    def __init__(self, config: SecurityConfig = None):
        self.config = config or SecurityConfig()
    
    def validate_password(self, password: str) -> tuple[bool, List[str]]:
        """
        Validate password strength.
        
        Returns:
            (is_valid, list_of_issues)
        """
        issues = []
        
        # Length check
        if len(password) < self.config.password_min_length:
            issues.append(f"Password must be at least {self.config.password_min_length} characters long")
        
        # Character requirements
        if self.config.password_require_uppercase and not re.search(r'[A-Z]', password):
            issues.append("Password must contain at least one uppercase letter")
        
        if self.config.password_require_lowercase and not re.search(r'[a-z]', password):
            issues.append("Password must contain at least one lowercase letter")
        
        if self.config.password_require_digits and not re.search(r'\d', password):
            issues.append("Password must contain at least one digit")
        
        if self.config.password_require_special and not re.search(r'[!@#$%^&*(),.?":{}|<>]', password):
            issues.append("Password must contain at least one special character")
        
        # Common password checks
        common_passwords = {'password', '123456', 'admin', 'root', 'user'}
        if password.lower() in common_passwords:
            issues.append("Password is too common")
        
        return len(issues) == 0, issues

class RateLimiter:
    """Rate limiting functionality"""
    
    def __init__(self):
        self.config = SecurityConfig()
    
    def is_rate_limited(self, key: str, limit: int, window_seconds: int) -> tuple[bool, int]:
        """
        Check if a key is rate limited.
        
        Args:
            key: Rate limiting key (e.g., IP address, user ID)
            limit: Maximum requests allowed
            window_seconds: Time window in seconds
        
        Returns:
            (is_limited, remaining_requests)
        """
        if not REDIS_AVAILABLE:
            return False, limit  # No rate limiting without Redis
        
        try:
            current_time = int(datetime.utcnow().timestamp())
            window_start = current_time - window_seconds
            
            # Use Redis sorted set for sliding window
            pipe = redis_client.pipeline()
            pipe.zremrangebyscore(key, 0, window_start)  # Remove old entries
            pipe.zadd(key, {str(current_time): current_time})  # Add current request
            pipe.zcard(key)  # Count requests in window
            pipe.expire(key, window_seconds)  # Set expiration
            
            results = pipe.execute()
            request_count = results[2]
            
            is_limited = request_count > limit
            remaining = max(0, limit - request_count)
            
            return is_limited, remaining
        
        except Exception as e:
            logger.error(f"Rate limiting error: {e}")
            return False, limit  # Fail open

class LoginAttemptTracker:
    """Track failed login attempts and account lockouts"""
    
    def __init__(self):
        self.config = SecurityConfig()
    
    def record_failed_attempt(self, identifier: str) -> bool:
        """
        Record a failed login attempt.
        
        Args:
            identifier: User identifier (email, username, or IP)
        
        Returns:
            True if account should be locked
        """
        if not REDIS_AVAILABLE:
            return False
        
        try:
            key = f"failed_attempts:{identifier}"
            attempts = redis_client.incr(key)
            
            if attempts == 1:
                # Set expiration on first attempt
                redis_client.expire(key, self.config.lockout_duration_minutes * 60)
            
            if attempts >= self.config.max_login_attempts:
                # Lock the account
                lock_key = f"locked:{identifier}"
                redis_client.setex(lock_key, self.config.lockout_duration_minutes * 60, "locked")
                return True
            
            return False
        
        except Exception as e:
            logger.error(f"Failed attempt tracking error: {e}")
            return False
    
    def is_locked(self, identifier: str) -> tuple[bool, int]:
        """
        Check if an account is locked.
        
        Returns:
            (is_locked, remaining_lockout_seconds)
        """
        if not REDIS_AVAILABLE:
            return False, 0
        
        try:
            lock_key = f"locked:{identifier}"
            ttl = redis_client.ttl(lock_key)
            
            if ttl > 0:
                return True, ttl
            else:
                return False, 0
        
        except Exception as e:
            logger.error(f"Lock check error: {e}")
            return False, 0
    
    def clear_failed_attempts(self, identifier: str):
        """Clear failed login attempts for successful login"""
        if not REDIS_AVAILABLE:
            return
        
        try:
            key = f"failed_attempts:{identifier}"
            redis_client.delete(key)
        except Exception as e:
            logger.error(f"Clear attempts error: {e}")

class JWTManager:
    """JWT token management"""
    
    @staticmethod
    def create_access_token(user_id: str, additional_claims: Dict[str, Any] = None) -> str:
        """Create JWT access token"""
        now = datetime.now(timezone.utc)
        expire = now + timedelta(hours=JWT_EXPIRY_HOURS)
        
        payload = {
            'sub': user_id,
            'iat': now,
            'exp': expire,
            'type': 'access'
        }
        
        if additional_claims:
            payload.update(additional_claims)
        
        return jwt.encode(payload, JWT_SECRET_KEY, algorithm=JWT_ALGORITHM)
    
    @staticmethod
    def create_refresh_token(user_id: str) -> str:
        """Create JWT refresh token"""
        now = datetime.now(timezone.utc)
        expire = now + timedelta(days=REFRESH_TOKEN_EXPIRY_DAYS)
        
        payload = {
            'sub': user_id,
            'iat': now,
            'exp': expire,
            'type': 'refresh',
            'jti': secrets.token_urlsafe(32)  # Unique token ID
        }
        
        return jwt.encode(payload, JWT_SECRET_KEY, algorithm=JWT_ALGORITHM)
    
    @staticmethod
    def verify_token(token: str, token_type: str = 'access') -> Dict[str, Any]:
        """Verify and decode JWT token"""
        try:
            payload = jwt.decode(token, JWT_SECRET_KEY, algorithms=[JWT_ALGORITHM])
            
            if payload.get('type') != token_type:
                raise jwt.InvalidTokenError(f"Invalid token type: expected {token_type}")
            
            return payload
        
        except jwt.ExpiredSignatureError:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Token has expired"
            )
        except jwt.InvalidTokenError as e:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail=f"Invalid token: {str(e)}"
            )
    
    @staticmethod
    def refresh_access_token(refresh_token: str) -> tuple[str, str]:
        """Create new access token using refresh token"""
        # Verify refresh token
        payload = JWTManager.verify_token(refresh_token, 'refresh')
        user_id = payload['sub']
        
        # Create new tokens
        new_access_token = JWTManager.create_access_token(user_id)
        new_refresh_token = JWTManager.create_refresh_token(user_id)
        
        return new_access_token, new_refresh_token

class MFAManager:
    """Multi-Factor Authentication management"""
    
    @staticmethod
    def generate_secret() -> str:
        """Generate TOTP secret for user"""
        return pyotp.random_base32()
    
    @staticmethod
    def generate_qr_url(secret: str, user_email: str, issuer: str = "Training Dashboard") -> str:
        """Generate QR code URL for TOTP setup"""
        totp = pyotp.TOTP(secret)
        return totp.provisioning_uri(user_email, issuer_name=issuer)
    
    @staticmethod
    def verify_totp(secret: str, token: str, window: int = 1) -> bool:
        """Verify TOTP token"""
        try:
            totp = pyotp.TOTP(secret)
            return totp.verify(token, valid_window=window)
        except Exception as e:
            logger.error(f"TOTP verification error: {e}")
            return False
    
    @staticmethod
    def generate_backup_codes(count: int = 8) -> List[str]:
        """Generate backup codes for MFA"""
        codes = []
        for _ in range(count):
            code = secrets.token_hex(4).upper()
            codes.append(f"{code[:4]}-{code[4:]}")
        return codes

class InputValidator:
    """Input validation and sanitization"""
    
    @staticmethod
    def validate_email(email: str) -> bool:
        """Validate email format"""
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        return bool(re.match(pattern, email))
    
    @staticmethod 
    def sanitize_filename(filename: str) -> str:
        """Sanitize filename to prevent path traversal"""
        # Remove path components
        filename = os.path.basename(filename)
        
        # Remove dangerous characters
        filename = re.sub(r'[<>:"/\\|?*]', '_', filename)
        
        # Limit length
        if len(filename) > 255:
            name, ext = os.path.splitext(filename)
            filename = name[:250] + ext
        
        return filename
    
    @staticmethod
    def validate_file_extension(filename: str, allowed_extensions: List[str]) -> bool:
        """Validate file extension"""
        ext = os.path.splitext(filename)[1].lower()
        return ext in allowed_extensions
    
    @staticmethod
    def sanitize_input(input_str: str, max_length: int = 1000) -> str:
        """Sanitize general text input"""
        if not isinstance(input_str, str):
            return ""
        
        # Remove null bytes and control characters
        sanitized = re.sub(r'[\x00-\x08\x0B\x0C\x0E-\x1F\x7F]', '', input_str)
        
        # Limit length
        if len(sanitized) > max_length:
            sanitized = sanitized[:max_length]
        
        return sanitized.strip()

# Security middleware and decorators
class SecurityMiddleware:
    """Security middleware for FastAPI"""
    
    def __init__(self):
        self.rate_limiter = RateLimiter()
        self.config = SecurityConfig()
    
    async def __call__(self, request: Request, call_next):
        """Process request through security middleware"""
        
        # Rate limiting
        client_ip = request.client.host
        is_limited, remaining = self.rate_limiter.is_rate_limited(
            f"global:{client_ip}", 
            100,  # 100 requests
            60    # per minute
        )
        
        if is_limited:
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail="Rate limit exceeded"
            )
        
        # Add security headers
        response = await call_next(request)
        
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["X-XSS-Protection"] = "1; mode=block"
        response.headers["Strict-Transport-Security"] = "max-age=31536000; includeSubDomains"
        response.headers["Content-Security-Policy"] = "default-src 'self'"
        response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
        
        return response

class AuthenticationService:
    """Authentication service with security features"""
    
    def __init__(self, db: Session):
        self.db = db
        self.password_validator = PasswordValidator()
        self.attempt_tracker = LoginAttemptTracker()
        self.mfa_manager = MFAManager()
    
    def authenticate_user(self, email: str, password: str, totp_token: Optional[str] = None) -> tuple[Optional[User], str]:
        """
        Authenticate user with optional MFA.
        
        Returns:
            (user, error_message)
        """
        # Input validation
        if not InputValidator.validate_email(email):
            return None, "Invalid email format"
        
        # Check if account is locked
        is_locked, remaining_seconds = self.attempt_tracker.is_locked(email)
        if is_locked:
            return None, f"Account locked. Try again in {remaining_seconds} seconds"
        
        # Find user
        user = self.db.query(User).filter(User.email == email).first()
        if not user:
            self.attempt_tracker.record_failed_attempt(email)
            return None, "Invalid email or password"
        
        # Check user status
        if user.status != UserStatus.ACTIVE.value:
            return None, f"Account is {user.status.lower()}"
        
        # Verify password
        if not pwd_context.verify(password, user.password_hash):
            self.attempt_tracker.record_failed_attempt(email)
            return None, "Invalid email or password"
        
        # Check MFA if enabled
        if user.mfa_enabled:
            if not totp_token:
                return None, "MFA token required"
            
            if not self.mfa_manager.verify_totp(user.mfa_secret, totp_token):
                self.attempt_tracker.record_failed_attempt(email)
                return None, "Invalid MFA token"
        
        # Check if MFA is required for admin users
        config = SecurityConfig()
        if config.require_mfa_admin and user.role == "ADMIN" and not user.mfa_enabled:
            return None, "MFA setup required for admin accounts"
        
        # Clear failed attempts on successful login
        self.attempt_tracker.clear_failed_attempts(email)
        
        # Update login information
        user.last_login = datetime.utcnow()
        user.login_count = (user.login_count or 0) + 1
        self.db.commit()
        
        return user, ""
    
    def create_user(
        self, 
        email: str, 
        username: str, 
        password: str, 
        role: str = "USER",
        **kwargs
    ) -> tuple[Optional[User], List[str]]:
        """Create new user with validation"""
        errors = []
        
        # Input validation
        if not InputValidator.validate_email(email):
            errors.append("Invalid email format")
        
        # Password validation
        is_valid, password_issues = self.password_validator.validate_password(password)
        if not is_valid:
            errors.extend(password_issues)
        
        # Check for existing user
        existing_user = self.db.query(User).filter(
            (User.email == email) | (User.username == username)
        ).first()
        
        if existing_user:
            errors.append("User with this email or username already exists")
        
        if errors:
            return None, errors
        
        # Create user
        password_hash = pwd_context.hash(password)
        
        user = User(
            email=email,
            username=username,
            password_hash=password_hash,
            role=role,
            status=UserStatus.ACTIVE.value,
            **kwargs
        )
        
        self.db.add(user)
        self.db.commit()
        self.db.refresh(user)
        
        return user, []
    
    def change_password(self, user: User, old_password: str, new_password: str) -> tuple[bool, List[str]]:
        """Change user password with validation"""
        errors = []
        
        # Verify old password
        if not pwd_context.verify(old_password, user.password_hash):
            errors.append("Current password is incorrect")
        
        # Validate new password
        is_valid, password_issues = self.password_validator.validate_password(new_password)
        if not is_valid:
            errors.extend(password_issues)
        
        if errors:
            return False, errors
        
        # Update password
        user.password_hash = pwd_context.hash(new_password)
        self.db.commit()
        
        return True, []
    
    def setup_mfa(self, user: User) -> tuple[str, str, List[str]]:
        """Set up MFA for user"""
        secret = self.mfa_manager.generate_secret()
        qr_url = self.mfa_manager.generate_qr_url(secret, user.email)
        backup_codes = self.mfa_manager.generate_backup_codes()
        
        # Store secret (temporarily, until confirmed)
        user.mfa_secret = secret
        self.db.commit()
        
        return secret, qr_url, backup_codes
    
    def confirm_mfa_setup(self, user: User, totp_token: str) -> bool:
        """Confirm MFA setup with TOTP token"""
        if not user.mfa_secret:
            return False
        
        if self.mfa_manager.verify_totp(user.mfa_secret, totp_token):
            user.mfa_enabled = True
            self.db.commit()
            return True
        
        return False

class AuditLogger:
    """Security audit logging"""
    
    def __init__(self, db: Session):
        self.db = db
    
    def log_security_event(
        self,
        actor_id: Optional[str],
        action: str,
        entity: str,
        entity_id: str,
        ip_address: Optional[str] = None,
        user_agent: Optional[str] = None,
        additional_data: Optional[Dict[str, Any]] = None
    ):
        """Log security-related events"""
        
        audit_entry = AuditLog(
            actor_id=actor_id,
            action=action,
            entity=entity,
            entity_id=entity_id,
            actor_ip=ip_address,
            user_agent=user_agent,
            payload_json=additional_data or {}
        )
        
        self.db.add(audit_entry)
        self.db.commit()
        
        logger.info(f"Security event: {action} on {entity}:{entity_id} by {actor_id}")

# Export security components
__all__ = [
    'SecurityConfig', 'PasswordValidator', 'RateLimiter', 'LoginAttemptTracker',
    'JWTManager', 'MFAManager', 'InputValidator', 'SecurityMiddleware',
    'AuthenticationService', 'AuditLogger'
]