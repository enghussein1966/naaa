"""
User Routes for Medical AI System
"""
from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from typing import Dict, Any, Optional
from ..services.user_service import user_service
from ..rbac import Role


# Create router
router = APIRouter(prefix="/api/users", tags=["Users"])


# Pydantic models for request/response
class UserCreateRequest(BaseModel):
    email: str
    password: str
    role: Optional[str] = "patient"


class UserLoginRequest(BaseModel):
    email: str
    password: str


class UserProfileUpdateRequest(BaseModel):
    email: Optional[str] = None


class PasswordChangeRequest(BaseModel):
    old_password: str
    new_password: str


class UserResponse(BaseModel):
    success: bool
    user_id: Optional[int] = None
    email: Optional[str] = None
    roles: Optional[list] = None
    message: Optional[str] = None
    error: Optional[str] = None


class UserProfileResponse(BaseModel):
    success: bool
    user: Optional[Dict[str, Any]] = None
    error: Optional[str] = None


class AuthResponse(BaseModel):
    success: bool
    user_id: Optional[int] = None
    email: Optional[str] = None
    roles: Optional[list] = None
    token: Optional[str] = None  # In a real implementation
    message: Optional[str] = None
    error: Optional[str] = None


def get_current_user(user_id: int = 1):  # Placeholder
    """
    Dependency to get current user
    In a real implementation, this would extract user from token
    """
    return user_id


@router.post("/register", response_model=UserResponse)
async def register_user(request: UserCreateRequest):
    """
    Register a new user
    """
    try:
        # Convert role string to Role enum
        try:
            role = Role(request.role.lower()) if request.role else Role.PATIENT
        except ValueError:
            role = Role.PATIENT
        
        result = user_service.create_user(
            email=request.email,
            password=request.password,
            role=role
        )
        
        if not result['success']:
            raise HTTPException(status_code=400, detail=result['error'])
        
        return UserResponse(**result)
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/login", response_model=AuthResponse)
async def login_user(request: UserLoginRequest):
    """
    Authenticate a user
    """
    try:
        result = user_service.authenticate_user(
            email=request.email,
            password=request.password
        )
        
        if not result['success']:
            raise HTTPException(status_code=401, detail=result['error'])
        
        # In a real implementation, you would generate a JWT token here
        result['token'] = "fake-jwt-token-for-demo"  # Placeholder
        
        return AuthResponse(**result)
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/profile", response_model=UserProfileResponse)
async def get_user_profile(user_id: int = Depends(get_current_user)):
    """
    Get current user's profile
    """
    try:
        result = user_service.get_user_profile(user_id)
        
        if not result['success']:
            raise HTTPException(status_code=404, detail=result['error'])
        
        return UserProfileResponse(**result)
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.put("/profile", response_model=UserProfileResponse)
async def update_user_profile(
    request: UserProfileUpdateRequest,
    user_id: int = Depends(get_current_user)
):
    """
    Update current user's profile
    """
    try:
        # Prepare updates dictionary
        updates = {}
        if request.email is not None:
            updates['email'] = request.email
        
        result = user_service.update_user_profile(user_id, updates)
        
        if not result['success']:
            raise HTTPException(status_code=400, detail=result['error'])
        
        return UserProfileResponse(**result)
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.put("/password", response_model=UserResponse)
async def change_password(
    request: PasswordChangeRequest,
    user_id: int = Depends(get_current_user)
):
    """
    Change user's password
    """
    try:
        result = user_service.change_user_password(
            user_id=user_id,
            old_password=request.old_password,
            new_password=request.new_password
        )
        
        if not result['success']:
            raise HTTPException(status_code=400, detail=result['error'])
        
        return UserResponse(**result)
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))