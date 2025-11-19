"""
Security API Endpoints

Provides REST API endpoints for:
- User registration and authentication
- Password management
- Subscription management
- Security monitoring
"""

from fastapi import APIRouter, HTTPException, Depends, Request, Form, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from fastapi.responses import JSONResponse
from pydantic import BaseModel, EmailStr
from typing import Dict, Any, Optional, List
import logging

from ..core.user_management import user_manager, RegistrationData, UserType
from ..core.auth import SecurityContext, UserRole
from ..core.subscription import SubscriptionTier, FeatureAccess
from ..core.audit import SecurityEventType, ThreatLevel
from ..core.rate_limiter import security_middleware
from ..core.security import InputValidator

logger = logging.getLogger(__name__)

# Create router
security_router = APIRouter(prefix="/api/v1/security", tags=["security"])
auth_bearer = HTTPBearer()

# Request/Response Models
class RegistrationRequest(BaseModel):
    username: str
    email: EmailStr
    password: str
    confirm_password: str
    user_type: str = "general"
    first_name: str
    last_name: str
    organization: Optional[str] = None
    phone: Optional[str] = None
    license_number: Optional[str] = None
    institution: Optional[str] = None
    accept_terms: bool
    accept_privacy: bool

class LoginRequest(BaseModel):
    username_or_email: str
    password: str

class PasswordResetRequest(BaseModel):
    email: EmailStr

class PasswordResetConfirm(BaseModel):
    reset_token: str
    new_password: str

class ChangePasswordRequest(BaseModel):
    current_password: str
    new_password: str

class SecurityResponse(BaseModel):
    success: bool
    message: str
    data: Optional[Dict[str, Any]] = None

# Dependency functions
async def get_client_ip(request: Request) -> str:
    """Extract client IP address"""
    return request.client.host

async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(auth_bearer),
    request: Request = None
) -> SecurityContext:
    """Get current authenticated user"""
    try:
        # Extract token from credentials
        token = credentials.credentials
        
        # Validate token and get user context
        security_context = user_manager.auth_manager.validate_session_token(
            token, 
            ip_address=request.client.host if request else None,
            user_agent=request.headers.get("user-agent") if request else None
        )
        
        if not security_context or not security_context.authenticated:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid or expired token"
            )
        
        return security_context
        
    except Exception as e:
        logger.error(f"Authentication failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication failed"
        )

async def require_permission(permission: str):
    """Dependency to require specific permission"""
    def permission_checker(current_user: SecurityContext = Depends(get_current_user)):
        if not user_manager.auth_manager.check_permission(current_user, permission):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Permission required: {permission}"
            )
        return current_user
    return permission_checker

async def require_feature_access(feature: FeatureAccess):
    """Dependency to require feature access"""
    def feature_checker(current_user: SecurityContext = Depends(get_current_user)):
        if not user_manager.subscription_manager.check_feature_access(current_user.user_id, feature):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Feature access required: {feature.value}"
            )
        return current_user
    return feature_checker

# Authentication Endpoints
@security_router.post("/register", response_model=SecurityResponse)
async def register_user(
    registration: RegistrationRequest,
    request: Request,
    ip_address: str = Depends(get_client_ip)
):
    """Register a new user"""
    try:
        # Apply rate limiting
        rate_limit_result = await security_middleware.check_request_rate_limit(
            request, "registration", ip_address
        )
        if not rate_limit_result["allowed"]:
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail="Too many registration attempts"
            )
        
        # Convert to RegistrationData
        reg_data = RegistrationData(
            username=registration.username,
            email=registration.email,
            password=registration.password,
            confirm_password=registration.confirm_password,
            user_type=registration.user_type,
            first_name=registration.first_name,
            last_name=registration.last_name,
            organization=registration.organization,
            phone=registration.phone,
            license_number=registration.license_number,
            institution=registration.institution,
            accept_terms=registration.accept_terms,
            accept_privacy=registration.accept_privacy
        )
        
        # Register user
        success, message, user_id = user_manager.register_user(reg_data, ip_address)
        
        if success:
            return SecurityResponse(
                success=True,
                message=message,
                data={"user_id": user_id}
            )
        else:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=message
            )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Registration endpoint error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Registration failed"
        )

@security_router.post("/verify-email")
async def verify_email(
    token: str,
    ip_address: str = Depends(get_client_ip)
):
    """Verify user email with token"""
    try:
        success, message = user_manager.verify_email(token, ip_address)
        
        if success:
            return SecurityResponse(success=True, message=message)
        else:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=message
            )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Email verification error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Email verification failed"
        )

@security_router.post("/login", response_model=SecurityResponse)
async def login_user(
    login_request: LoginRequest,
    request: Request,
    ip_address: str = Depends(get_client_ip)
):
    """Authenticate user login"""
    try:
        # Apply rate limiting
        rate_limit_result = await security_middleware.check_request_rate_limit(
            request, "login", ip_address
        )
        if not rate_limit_result["allowed"]:
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail="Too many login attempts"
            )
        
        user_agent = request.headers.get("user-agent")
        
        success, message, data = user_manager.login_user(
            login_request.username_or_email,
            login_request.password,
            ip_address,
            user_agent
        )
        
        if success:
            return SecurityResponse(
                success=True,
                message=message,
                data=data
            )
        else:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail=message
            )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Login endpoint error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Login failed"
        )

@security_router.post("/logout")
async def logout_user(
    current_user: SecurityContext = Depends(get_current_user),
    ip_address: str = Depends(get_client_ip)
):
    """Logout current user"""
    try:
        # Invalidate session
        user_manager.auth_manager.invalidate_session(current_user.session_id)
        
        # Log logout event
        user_manager.security_monitor.log_event(
            SecurityEventType.LOGIN_SUCCESS,  # Using success for logout completion
            user_id=current_user.user_id,
            username=current_user.username,
            ip_address=ip_address,
            result="logout_success"
        )
        
        return SecurityResponse(success=True, message="Logged out successfully")
        
    except Exception as e:
        logger.error(f"Logout error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Logout failed"
        )

@security_router.post("/request-password-reset")
async def request_password_reset(
    reset_request: PasswordResetRequest,
    ip_address: str = Depends(get_client_ip)
):
    """Request password reset"""
    try:
        success, message = user_manager.request_password_reset(
            reset_request.email,
            ip_address
        )
        
        return SecurityResponse(success=True, message=message)
        
    except Exception as e:
        logger.error(f"Password reset request error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Password reset request failed"
        )

@security_router.post("/reset-password")
async def reset_password(
    reset_confirm: PasswordResetConfirm,
    ip_address: str = Depends(get_client_ip)
):
    """Reset password with token"""
    try:
        success, message = user_manager.reset_password(
            reset_confirm.reset_token,
            reset_confirm.new_password,
            ip_address
        )
        
        if success:
            return SecurityResponse(success=True, message=message)
        else:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=message
            )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Password reset error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Password reset failed"
        )

# User Profile Endpoints
@security_router.get("/profile", response_model=SecurityResponse)
async def get_user_profile(
    current_user: SecurityContext = Depends(get_current_user)
):
    """Get current user profile"""
    try:
        user_profile = user_manager.get_user_profile(current_user.user_id)
        if not user_profile:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User profile not found"
            )
        
        # Get subscription info
        subscription_info = user_manager.subscription_manager.get_usage_stats(current_user.user_id)
        
        return SecurityResponse(
            success=True,
            message="Profile retrieved successfully",
            data={
                "profile": user_profile.to_dict(),
                "subscription": subscription_info
            }
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Get profile error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve profile"
        )

# Subscription Endpoints
@security_router.get("/subscription/tiers")
async def get_subscription_tiers():
    """Get all available subscription tiers"""
    try:
        tiers = user_manager.subscription_manager.get_all_tiers()
        return SecurityResponse(
            success=True,
            message="Subscription tiers retrieved successfully",
            data={"tiers": tiers}
        )
        
    except Exception as e:
        logger.error(f"Get subscription tiers error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve subscription tiers"
        )

@security_router.post("/subscription/upgrade")
async def upgrade_subscription(
    new_tier: str,
    current_user: SecurityContext = Depends(get_current_user)
):
    """Upgrade user subscription"""
    try:
        # Validate tier
        try:
            tier = SubscriptionTier(new_tier)
        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid subscription tier"
            )
        
        success = user_manager.subscription_manager.upgrade_subscription(
            current_user.user_id,
            tier
        )
        
        if success:
            return SecurityResponse(
                success=True,
                message=f"Subscription upgraded to {tier.value}"
            )
        else:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Failed to upgrade subscription"
            )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Subscription upgrade error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Subscription upgrade failed"
        )

# Security Monitoring Endpoints
@security_router.get("/monitoring/metrics")
async def get_security_metrics(
    current_user: SecurityContext = Depends(require_permission("admin.security.view"))
):
    """Get security monitoring metrics (Admin only)"""
    try:
        metrics = user_manager.security_monitor.get_security_metrics()
        return SecurityResponse(
            success=True,
            message="Security metrics retrieved successfully",
            data=metrics
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Get security metrics error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve security metrics"
        )

# Health Check Endpoint
@security_router.get("/health")
async def security_health_check():
    """Check security system health"""
    try:
        # Check encryption service
        encryption_health = user_manager.encryption_service.health_check()
        
        # Check rate limiter
        rate_limiter_health = security_middleware.health_check()
        
        # Check authentication
        auth_health = {
            "status": "healthy",
            "active_sessions": len(user_manager.auth_manager.active_sessions)
        }
        
        # Overall health
        all_healthy = all([
            encryption_health["status"] == "healthy",
            rate_limiter_health["status"] == "healthy",
            auth_health["status"] == "healthy"
        ])
        
        return SecurityResponse(
            success=all_healthy,
            message="Security health check completed",
            data={
                "overall_status": "healthy" if all_healthy else "degraded",
                "components": {
                    "encryption": encryption_health,
                    "rate_limiter": rate_limiter_health,
                    "authentication": auth_health
                }
            }
        )
        
    except Exception as e:
        logger.error(f"Security health check error: {e}")
        return SecurityResponse(
            success=False,
            message="Health check failed",
            data={"error": str(e)}
        )