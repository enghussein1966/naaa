"""
Authentication and Authorization System
نظام المصادقة والترخيص

Comprehensive authentication and role-based access control system
for the multimodal comparator application.
"""

import jwt
import time
import logging
from typing import Dict, List, Any, Optional, Tuple
from dataclasses import dataclass
from datetime import datetime, timedelta
from collections import defaultdict
import threading

from .security import SecurityContext, UserRole, SubscriptionTier, PasswordManager

logger = logging.getLogger(__name__)

class AuthenticationManager:
    """Authentication and session management"""
    
    def __init__(self, secret_key: str):
        self.secret_key = secret_key
        self.password_manager = PasswordManager()
        self.active_sessions: Dict[str, SecurityContext] = {}
        self.failed_attempts: Dict[str, List[datetime]] = defaultdict(list)
        self.lockout_duration = timedelta(minutes=15)
        self.max_failed_attempts = 5
        self._cleanup_thread = threading.Thread(target=self._cleanup_sessions, daemon=True)
        self._cleanup_thread.start()
    
    def authenticate_user(self, identifier: str, password: str, 
                         ip_address: str, user_agent: str) -> Tuple[bool, Optional[SecurityContext], str]:
        """Authenticate user with credentials"""
        
        # Check for account lockout
        if self._is_account_locked(identifier, ip_address):
            return False, None, "Account temporarily locked due to failed login attempts"
        
        try:
            # Here you would lookup user in database
            user_data = self._lookup_user(identifier)
            
            if not user_data:
                self._record_failed_attempt(identifier, ip_address)
                return False, None, "Invalid credentials"
            
            # Verify password
            if not self.password_manager.verify_password(password, user_data['password_hash']):
                self._record_failed_attempt(identifier, ip_address)
                return False, None, "Invalid credentials"
            
            # Clear failed attempts on successful login
            self._clear_failed_attempts(identifier, ip_address)
            
            # Create security context
            context = SecurityContext(
                user_id=user_data['id'],
                user_role=UserRole(user_data['role']),
                subscription_tier=SubscriptionTier(user_data['subscription_tier']),
                ip_address=ip_address,
                user_agent=user_agent,
                authenticated=True,
                permissions=user_data.get('permissions', [])
            )
            
            return True, context, "Authentication successful"
            
        except Exception as e:
            logger.error(f"Authentication error: {e}")
            return False, None, "Authentication failed"
    
    def create_session(self, context: SecurityContext) -> str:
        """Create authenticated session"""
        session_id = self.password_manager.generate_secure_token()
        
        # Set session metadata
        context.session_id = session_id
        context.metadata['created_at'] = datetime.now()
        context.metadata['last_activity'] = datetime.now()
        
        # Store session
        self.active_sessions[session_id] = context
        
        logger.info(f"Session created for user {context.user_id}")
        return session_id
    
    def validate_session(self, session_id: str, ip_address: str = None) -> Optional[SecurityContext]:
        """Validate and refresh session"""
        context = self.active_sessions.get(session_id)
        
        if not context:
            return None
        
        # Check session expiry (24 hours)
        created_at = context.metadata.get('created_at')
        if created_at and datetime.now() - created_at > timedelta(hours=24):
            self.invalidate_session(session_id)
            return None
        
        # Check IP consistency if provided
        if ip_address and context.ip_address != ip_address:
            logger.warning(f"IP mismatch for session {session_id}")
        
        # Update last activity
        context.metadata['last_activity'] = datetime.now()
        
        return context
    
    def invalidate_session(self, session_id: str):
        """Invalidate session"""
        if session_id in self.active_sessions:
            context = self.active_sessions[session_id]
            del self.active_sessions[session_id]
            logger.info(f"Session invalidated for user {context.user_id}")
    
    def create_jwt_token(self, context: SecurityContext) -> str:
        """Create JWT token for API access"""
        payload = {
            'user_id': context.user_id,
            'role': context.user_role.value if context.user_role else None,
            'subscription_tier': context.subscription_tier.value if context.subscription_tier else None,
            'permissions': context.permissions,
            'iat': int(time.time()),
            'exp': int(time.time()) + 3600,  # 1 hour expiry
            'iss': 'multimodal_comparator'
        }
        
        return jwt.encode(payload, self.secret_key, algorithm='HS256')
    
    def verify_jwt_token(self, token: str) -> Optional[SecurityContext]:
        """Verify JWT token and create context"""
        try:
            payload = jwt.decode(token, self.secret_key, algorithms=['HS256'])
            
            context = SecurityContext(
                user_id=payload.get('user_id'),
                user_role=UserRole(payload['role']) if payload.get('role') else None,
                subscription_tier=SubscriptionTier(payload['subscription_tier']) if payload.get('subscription_tier') else None,
                authenticated=True,
                permissions=payload.get('permissions', [])
            )
            
            return context
            
        except jwt.ExpiredSignatureError:
            logger.warning("JWT token expired")
        except jwt.InvalidTokenError as e:
            logger.warning(f"Invalid JWT token: {e}")
        
        return None
    
    def _lookup_user(self, identifier: str) -> Optional[Dict[str, Any]]:
        """Mock user lookup - replace with actual database query"""
        # This would be replaced with actual database lookup
        mock_users = {
            'admin@example.com': {
                'id': 'admin_user_id',
                'email': 'admin@example.com',
                'password_hash': self.password_manager.hash_password('AdminPass123!'),
                'role': 'admin',
                'subscription_tier': 'enterprise',
                'permissions': ['read', 'write', 'admin', 'delete']
            },
            'doctor@example.com': {
                'id': 'doctor_user_id', 
                'email': 'doctor@example.com',
                'password_hash': self.password_manager.hash_password('DoctorPass123!'),
                'role': 'doctor',
                'subscription_tier': 'professional',
                'permissions': ['read', 'write', 'medical_analysis']
            }
        }
        
        return mock_users.get(identifier)
    
    def _is_account_locked(self, identifier: str, ip_address: str) -> bool:
        """Check if account is locked due to failed attempts"""
        now = datetime.now()
        
        # Check failed attempts for both identifier and IP
        for key in [identifier, ip_address]:
            attempts = self.failed_attempts.get(key, [])
            recent_attempts = [
                attempt for attempt in attempts 
                if now - attempt < self.lockout_duration
            ]
            
            if len(recent_attempts) >= self.max_failed_attempts:
                return True
        
        return False
    
    def _record_failed_attempt(self, identifier: str, ip_address: str):
        """Record failed authentication attempt"""
        now = datetime.now()
        
        # Record for both identifier and IP
        for key in [identifier, ip_address]:
            self.failed_attempts[key].append(now)
            
            # Keep only recent attempts
            self.failed_attempts[key] = [
                attempt for attempt in self.failed_attempts[key]
                if now - attempt < self.lockout_duration
            ]
    
    def _clear_failed_attempts(self, identifier: str, ip_address: str):
        """Clear failed attempts on successful login"""
        for key in [identifier, ip_address]:
            if key in self.failed_attempts:
                del self.failed_attempts[key]
    
    def _cleanup_sessions(self):
        """Background cleanup of expired sessions"""
        while True:
            try:
                now = datetime.now()
                expired_sessions = []
                
                for session_id, context in self.active_sessions.items():
                    created_at = context.metadata.get('created_at')
                    last_activity = context.metadata.get('last_activity')
                    
                    # Remove if session is older than 24 hours or inactive for 2 hours
                    if (created_at and now - created_at > timedelta(hours=24) or
                        last_activity and now - last_activity > timedelta(hours=2)):
                        expired_sessions.append(session_id)
                
                for session_id in expired_sessions:
                    self.invalidate_session(session_id)
                
                time.sleep(300)  # Check every 5 minutes
                
            except Exception as e:
                logger.error(f"Session cleanup error: {e}")
                time.sleep(300)

class AuthorizationManager:
    """Role-based access control and authorization"""
    
    def __init__(self):
        self.role_hierarchy = self._build_role_hierarchy()
        self.permission_matrix = self._build_permission_matrix()
        self.subscription_features = self._build_subscription_features()
    
    def _build_role_hierarchy(self) -> Dict[UserRole, List[UserRole]]:
        """Build role hierarchy for inheritance"""
        return {
            UserRole.SUPER_ADMIN: [
                UserRole.ADMIN, UserRole.DOCTOR, UserRole.RESEARCHER,
                UserRole.PREMIUM_USER, UserRole.USER, UserRole.GUEST
            ],
            UserRole.ADMIN: [
                UserRole.DOCTOR, UserRole.RESEARCHER, UserRole.PREMIUM_USER,
                UserRole.USER, UserRole.GUEST
            ],
            UserRole.DOCTOR: [UserRole.PREMIUM_USER, UserRole.USER, UserRole.GUEST],
            UserRole.RESEARCHER: [UserRole.PREMIUM_USER, UserRole.USER, UserRole.GUEST],
            UserRole.PREMIUM_USER: [UserRole.USER, UserRole.GUEST],
            UserRole.USER: [UserRole.GUEST],
            UserRole.STUDENT: [UserRole.GUEST],
            UserRole.GUEST: []
        }
    
    def _build_permission_matrix(self) -> Dict[UserRole, List[str]]:
        """Build permission matrix for roles"""
        return {
            UserRole.SUPER_ADMIN: [
                'read', 'write', 'delete', 'admin', 'user_management',
                'system_config', 'security_audit', 'billing_management'
            ],
            UserRole.ADMIN: [
                'read', 'write', 'delete', 'user_management',
                'content_moderation', 'system_monitoring'
            ],
            UserRole.DOCTOR: [
                'read', 'write', 'medical_analysis', 'patient_data',
                'advanced_comparison', 'export_reports'
            ],
            UserRole.RESEARCHER: [
                'read', 'write', 'research_tools', 'bulk_analysis',
                'advanced_comparison', 'dataset_management'
            ],
            UserRole.PREMIUM_USER: [
                'read', 'write', 'advanced_comparison', 'export_reports',
                'priority_processing', 'extended_storage'
            ],
            UserRole.USER: [
                'read', 'write', 'basic_comparison', 'limited_export'
            ],
            UserRole.STUDENT: [
                'read', 'write', 'basic_comparison', 'educational_content'
            ],
            UserRole.GUEST: [
                'read', 'demo_comparison'
            ]
        }
    
    def _build_subscription_features(self) -> Dict[SubscriptionTier, List[str]]:
        """Build subscription feature matrix"""
        return {
            SubscriptionTier.ENTERPRISE: [
                'unlimited_comparisons', 'priority_support', 'custom_models',
                'api_access', 'bulk_processing', 'advanced_analytics',
                'white_labeling', 'on_premise_deployment'
            ],
            SubscriptionTier.PROFESSIONAL: [
                'high_volume_comparisons', 'priority_processing',
                'advanced_export', 'api_access', 'team_collaboration'
            ],
            SubscriptionTier.BASIC: [
                'medium_volume_comparisons', 'standard_export',
                'email_support', 'basic_analytics'
            ],
            SubscriptionTier.FREE: [
                'limited_comparisons', 'basic_export', 'community_support'
            ]
        }
    
    def check_permission(self, context: SecurityContext, permission: str) -> bool:
        """Check if user has specific permission"""
        if not context.authenticated or not context.user_role:
            return False
        
        # Check explicit permissions
        if permission in context.permissions:
            return True
        
        # Check role-based permissions
        role_permissions = self.permission_matrix.get(context.user_role, [])
        if permission in role_permissions:
            return True
        
        # Check inherited permissions from role hierarchy
        inherited_roles = self.role_hierarchy.get(context.user_role, [])
        for role in inherited_roles:
            inherited_permissions = self.permission_matrix.get(role, [])
            if permission in inherited_permissions:
                return True
        
        return False
    
    def check_feature_access(self, context: SecurityContext, feature: str) -> bool:
        """Check if user has access to subscription feature"""
        if not context.subscription_tier:
            return False
        
        tier_features = self.subscription_features.get(context.subscription_tier, [])
        return feature in tier_features
    
    def get_user_permissions(self, context: SecurityContext) -> List[str]:
        """Get all permissions for user"""
        if not context.authenticated or not context.user_role:
            return []
        
        permissions = set(context.permissions)
        
        # Add role-based permissions
        role_permissions = self.permission_matrix.get(context.user_role, [])
        permissions.update(role_permissions)
        
        # Add inherited permissions
        inherited_roles = self.role_hierarchy.get(context.user_role, [])
        for role in inherited_roles:
            inherited_permissions = self.permission_matrix.get(role, [])
            permissions.update(inherited_permissions)
        
        return list(permissions)
    
    def get_user_features(self, context: SecurityContext) -> List[str]:
        """Get all features available to user"""
        if not context.subscription_tier:
            return []
        
        return self.subscription_features.get(context.subscription_tier, [])

# Global instances
_auth_manager: Optional[AuthenticationManager] = None
_authz_manager: Optional[AuthorizationManager] = None

def get_auth_manager(secret_key: str = None) -> AuthenticationManager:
    """Get global authentication manager instance"""
    global _auth_manager
    if _auth_manager is None:
        if not secret_key:
            raise ValueError("Secret key required for first initialization")
        _auth_manager = AuthenticationManager(secret_key)
    return _auth_manager

def get_authz_manager() -> AuthorizationManager:
    """Get global authorization manager instance"""
    global _authz_manager
    if _authz_manager is None:
        _authz_manager = AuthorizationManager()
    return _authz_manager

def require_permission(permission: str):
    """Decorator for requiring specific permission"""
    def decorator(func):
        def wrapper(*args, **kwargs):
            # Extract security context from arguments
            context = None
            for arg in args:
                if isinstance(arg, SecurityContext):
                    context = arg
                    break
            
            if not context:
                context = kwargs.get('context')
            
            if not context:
                raise ValueError("Security context required")
            
            authz_manager = get_authz_manager()
            if not authz_manager.check_permission(context, permission):
                raise PermissionError(f"Permission '{permission}' required")
            
            return func(*args, **kwargs)
        
        return wrapper
    return decorator

def require_feature(feature: str):
    """Decorator for requiring subscription feature"""
    def decorator(func):
        def wrapper(*args, **kwargs):
            # Extract security context from arguments
            context = None
            for arg in args:
                if isinstance(arg, SecurityContext):
                    context = arg
                    break
            
            if not context:
                context = kwargs.get('context')
            
            if not context:
                raise ValueError("Security context required")
            
            authz_manager = get_authz_manager()
            if not authz_manager.check_feature_access(context, feature):
                raise PermissionError(f"Feature '{feature}' not available for subscription tier")
            
            return func(*args, **kwargs)
        
        return wrapper
    return decorator