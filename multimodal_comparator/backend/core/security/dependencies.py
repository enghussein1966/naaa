"""
FastAPI dependencies for authentication and authorization.
"""
from typing import Optional
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session

from .auth import get_subject_from_token
from .permissions import Permission, Role, check_permission
from ..database import get_db
from ...database.models import User


# Security scheme for JWT authentication
security = HTTPBearer()


def get_current_user_id(
    credentials: HTTPAuthorizationCredentials = Depends(security)
) -> int:
    """
    Get current user ID from JWT token.
    
    Args:
        credentials: HTTP authorization credentials
        
    Returns:
        User ID from token
        
    Raises:
        HTTPException: If token is invalid
    """
    token = credentials.credentials
    subject = get_subject_from_token(token)
    try:
        user_id = int(subject)
        return user_id
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token subject",
            headers={"WWW-Authenticate": "Bearer"},
        ) from e


def get_current_user(
    db: Session = Depends(get_db),
    user_id: int = Depends(get_current_user_id)
) -> User:
    """
    Get current user from database.
    
    Args:
        db: Database session
        user_id: Current user ID from token
        
    Returns:
        User object
        
    Raises:
        HTTPException: If user not found or inactive
    """
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Inactive user"
        )
    return user


def get_current_active_user(
    current_user: User = Depends(get_current_user)
) -> User:
    """
    Get current active user (alias for backward compatibility).
    
    Args:
        current_user: Current user from get_current_user
        
    Returns:
        Active user object
    """
    return current_user


def get_optional_current_user(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(HTTPBearer(auto_error=False)),
    db: Session = Depends(get_db)
) -> Optional[User]:
    """
    Get current user if authenticated, None otherwise.
    
    Args:
        credentials: Optional HTTP authorization credentials
        db: Database session
        
    Returns:
        User object if authenticated, None otherwise
    """
    if not credentials:
        return None
    
    try:
        token = credentials.credentials
        subject = get_subject_from_token(token)
        user_id = int(subject)
        
        user = db.query(User).filter(User.id == user_id).first()
        if user and user.is_active:
            return user
    except (HTTPException, ValueError):
        pass
    
    return None


def require_permission(required_permission: Permission):
    """
    Dependency factory to require specific permission.
    
    Args:
        required_permission: Permission required to access the endpoint
        
    Returns:
        Dependency function that checks the permission
    """
    def permission_checker(current_user: User = Depends(get_current_user)) -> User:
        """Check if current user has required permission."""
        user_role = Role(current_user.role.name)
        check_permission(user_role, required_permission)
        return current_user
    
    return permission_checker


def require_role(required_role: Role):
    """
    Dependency factory to require specific role.
    
    Args:
        required_role: Role required to access the endpoint
        
    Returns:
        Dependency function that checks the role
    """
    def role_checker(current_user: User = Depends(get_current_user)) -> User:
        """Check if current user has required role."""
        user_role = Role(current_user.role.name)
        if user_role != required_role:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Role '{required_role.value}' required"
            )
        return current_user
    
    return role_checker


def require_admin(current_user: User = Depends(get_current_user)) -> User:
    """
    Require admin role.
    
    Args:
        current_user: Current user from authentication
        
    Returns:
        Admin user object
        
    Raises:
        HTTPException: If user is not admin
    """
    if current_user.role.name != Role.ADMIN.value:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin access required"
        )
    return current_user


def require_moderator_or_admin(current_user: User = Depends(get_current_user)) -> User:
    """
    Require moderator or admin role.
    
    Args:
        current_user: Current user from authentication
        
    Returns:
        User object with moderator or admin role
        
    Raises:
        HTTPException: If user is not moderator or admin
    """
    user_role = current_user.role.name
    if user_role not in [Role.MODERATOR.value, Role.ADMIN.value]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Moderator or admin access required"
        )
    return current_user


class OwnershipChecker:
    """Dependency class for checking resource ownership."""
    
    def __init__(self, model_class, id_field: str = "id"):
        """
        Initialize ownership checker.
        
        Args:
            model_class: SQLAlchemy model class to check
            id_field: Field name for the resource ID
        """
        self.model_class = model_class
        self.id_field = id_field
    
    def __call__(
        self,
        resource_id: int,
        current_user: User = Depends(get_current_user),
        db: Session = Depends(get_db)
    ) -> User:
        """
        Check if current user owns the resource.
        
        Args:
            resource_id: ID of the resource to check
            current_user: Current authenticated user
            db: Database session
            
        Returns:
            Current user if they own the resource
            
        Raises:
            HTTPException: If resource not found or user doesn't own it
        """
        resource = db.query(self.model_class).filter(
            getattr(self.model_class, self.id_field) == resource_id
        ).first()
        
        if not resource:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"{self.model_class.__name__} not found"
            )
        
        if hasattr(resource, 'user_id') and resource.user_id != current_user.id:
            # Check if user has admin privileges as fallback
            if current_user.role.name != Role.ADMIN.value:
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="Not authorized to access this resource"
                )
        
        return current_user


def rate_limit_checker():
    """
    Rate limiting dependency (placeholder for future implementation).
    
    This would integrate with Redis or similar to implement rate limiting.
    """
    # TODO: Implement rate limiting logic
    pass


def api_key_checker(
    api_key: Optional[str] = None
) -> Optional[User]:
    """
    Check API key authentication (placeholder for future implementation).
    
    Args:
        api_key: API key from request
        
    Returns:
        User associated with API key if valid
    """
    # TODO: Implement API key authentication
    if api_key:
        # Verify API key against database
        pass
    return None