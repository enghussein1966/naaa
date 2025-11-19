"""
FastAPI Backend Application with Comprehensive Security Integration
"""

import os
import sys
from pathlib import Path
from contextlib import asynccontextmanager
import asyncio

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent))

from fastapi import FastAPI, Request, HTTPException, Depends, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from fastapi.responses import JSONResponse
from fastapi.security import HTTPBearer
from starlette.middleware.base import BaseHTTPMiddleware
import uvicorn

# Core imports
from core.config import init_config, get_config
from core.logging import configure_logging, get_logger
from core.security import (
    AuthenticationService, JWTManager, MFAManager, 
    RateLimiter, InputValidator, SecurityMiddleware
)
from database.connection import init_database, get_database_manager

# API imports
from api.endpoints import upload, routing, training, datasets, users, taxonomy
from api.middleware import ErrorHandlerMiddleware

# Configure application
config = init_config()
configure_logging(config)
logger = get_logger(__name__)

# Initialize security components
auth_service = AuthenticationService()
jwt_manager = JWTManager()
mfa_manager = MFAManager()
rate_limiter = RateLimiter()
input_validator = InputValidator()

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan management"""
    # Startup
    logger.info("Starting FastAPI application...")
    
    # Initialize database
    init_database()
    
    # Initialize Celery if available
    try:
        from training.celery_app import celery_app
        logger.info("Celery integration available")
    except ImportError:
        logger.warning("Celery not available - background jobs will be synchronous")
    
    logger.info("FastAPI application started successfully")
    
    yield
    
    # Shutdown
    logger.info("Shutting down FastAPI application...")
    
    # Close database connections
    db_manager = get_database_manager()
    db_manager.close_all_connections()
    
    logger.info("FastAPI application shutdown complete")

# Create FastAPI application
app = FastAPI(
    title=config.app_name,
    description="Admin Training Dashboard & User Portal API",
    version=config.app_version,
    lifespan=lifespan,
    docs_url="/api/docs" if config.debug else None,
    redoc_url="/api/redoc" if config.debug else None,
)

# Add security middleware
app.add_middleware(SecurityMiddleware)

# Add trusted host middleware for production
if config.environment.value == "production":
    app.add_middleware(
        TrustedHostMiddleware,
        allowed_hosts=config.allowed_hosts
    )

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=config.cors_origins,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "PATCH"],
    allow_headers=["*"],
    expose_headers=["X-Total-Count", "X-Rate-Limit-Remaining"]
)

# Add error handling middleware
app.add_middleware(ErrorHandlerMiddleware)

# Rate limiting middleware
class RateLimitMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        # Extract client identifier
        client_id = request.client.host
        if "Authorization" in request.headers:
            # Use user ID if authenticated
            try:
                token = request.headers["Authorization"].replace("Bearer ", "")
                payload = jwt_manager.decode_token(token)
                client_id = payload.get("sub", client_id)
            except:
                pass
        
        # Check rate limit
        is_allowed, remaining = rate_limiter.is_allowed(client_id, request.url.path)
        if not is_allowed:
            return JSONResponse(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                content={"detail": "Rate limit exceeded"},
                headers={"X-Rate-Limit-Remaining": "0"}
            )
        
        response = await call_next(request)
        response.headers["X-Rate-Limit-Remaining"] = str(remaining)
        return response

app.add_middleware(RateLimitMiddleware)

# Authentication dependency
security = HTTPBearer()

async def get_current_user(token: str = Depends(security)):
    """Get current authenticated user"""
    try:
        payload = jwt_manager.decode_token(token.credentials)
        user_id = payload.get("sub")
        if not user_id:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid token"
            )
        
        # Get user from database
        db = get_database_manager().get_session()
        from database.models import User
        user = db.query(User).filter(User.id == user_id).first()
        if not user:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="User not found"
            )
        
        return user
    except Exception as e:
        logger.error(f"Authentication error: {e}")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials"
        )

# Include API routers
app.include_router(users.router, prefix="/api/users", tags=["users"])
app.include_router(upload.router, prefix="/api/upload", tags=["upload"])
app.include_router(routing.router, prefix="/api/routing", tags=["routing"])
app.include_router(training.router, prefix="/api/training", tags=["training"])
app.include_router(datasets.router, prefix="/api/datasets", tags=["datasets"])
app.include_router(taxonomy.router, prefix="/api/taxonomy", tags=["taxonomy"])

# Health check endpoint
@app.get("/api/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "version": config.app_version,
        "environment": config.environment.value
    }

# Authentication endpoints
@app.post("/api/auth/login")
async def login(request: Request):
    """User login with optional MFA"""
    try:
        data = await request.json()
        input_validator.validate_login_data(data)
        
        email = data["email"]
        password = data["password"]
        totp_token = data.get("totp_token")
        
        user, error_message = auth_service.authenticate_user(email, password, totp_token)
        
        if not user:
            # Log failed attempt
            from database.models import AuditLog
            db = get_database_manager().get_session()
            audit_log = AuditLog(
                user_id=None,
                action="LOGIN_FAILED",
                resource_type="auth",
                resource_id=email,
                ip_address=request.client.host,
                user_agent=request.headers.get("user-agent", ""),
                details={"error": error_message}
            )
            db.add(audit_log)
            db.commit()
            
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail=error_message
            )
        
        # Generate tokens
        access_token = jwt_manager.create_access_token(user.id)
        refresh_token = jwt_manager.create_refresh_token(user.id)
        
        # Log successful login
        from database.models import AuditLog
        db = get_database_manager().get_session()
        audit_log = AuditLog(
            user_id=user.id,
            action="LOGIN_SUCCESS",
            resource_type="auth",
            resource_id=user.id,
            ip_address=request.client.host,
            user_agent=request.headers.get("user-agent", ""),
            details={"email": email}
        )
        db.add(audit_log)
        db.commit()
        
        return {
            "access_token": access_token,
            "refresh_token": refresh_token,
            "token_type": "bearer",
            "user": {
                "id": user.id,
                "email": user.email,
                "role": user.role.value,
                "subscription_plan": user.subscription_plan.value
            }
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Login error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Login failed"
        )

@app.post("/api/auth/refresh")
async def refresh_token(request: Request):
    """Refresh access token"""
    try:
        data = await request.json()
        refresh_token = data.get("refresh_token")
        
        if not refresh_token:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Refresh token required"
            )
        
        # Validate refresh token
        payload = jwt_manager.decode_token(refresh_token, token_type="refresh")
        user_id = payload.get("sub")
        
        # Generate new access token
        access_token = jwt_manager.create_access_token(user_id)
        
        return {
            "access_token": access_token,
            "token_type": "bearer"
        }
        
    except Exception as e:
        logger.error(f"Token refresh error: {e}")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid refresh token"
        )

@app.post("/api/auth/logout")
async def logout(request: Request, current_user = Depends(get_current_user)):
    """User logout"""
    try:
        # Log logout
        from database.models import AuditLog
        db = get_database_manager().get_session()
        audit_log = AuditLog(
            user_id=current_user.id,
            action="LOGOUT",
            resource_type="auth",
            resource_id=current_user.id,
            ip_address=request.client.host,
            user_agent=request.headers.get("user-agent", ""),
            details={"email": current_user.email}
        )
        db.add(audit_log)
        db.commit()
        
        return {"message": "Logged out successfully"}
        
    except Exception as e:
        logger.error(f"Logout error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Logout failed"
        )

@app.post("/api/auth/setup-mfa")
async def setup_mfa(current_user = Depends(get_current_user)):
    """Setup MFA for user"""
    try:
        secret, qr_code = mfa_manager.generate_secret_and_qr(
            current_user.email, 
            config.app_name
        )
        
        return {
            "secret": secret,
            "qr_code": qr_code,
            "backup_codes": mfa_manager.generate_backup_codes()
        }
        
    except Exception as e:
        logger.error(f"MFA setup error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="MFA setup failed"
        )

if __name__ == "__main__":
    # Development server
    uvicorn.run(
        "api_main:app",
        host="0.0.0.0",
        port=8000,
        reload=config.debug,
        log_level="info" if config.debug else "warning"
    )