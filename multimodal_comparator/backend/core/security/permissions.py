"""
Role-based access control (RBAC) and permissions system.
"""
from enum import Enum
from typing import List, Set, Optional
from fastapi import HTTPException, status


class Permission(str, Enum):
    """Available permissions in the system."""
    
    # File permissions
    FILE_CREATE = "file:create"
    FILE_READ = "file:read"
    FILE_UPDATE = "file:update"
    FILE_DELETE = "file:delete"
    FILE_SHARE = "file:share"
    
    # Comparison permissions
    COMPARISON_CREATE = "comparison:create"
    COMPARISON_READ = "comparison:read"
    COMPARISON_UPDATE = "comparison:update"
    COMPARISON_DELETE = "comparison:delete"
    COMPARISON_SHARE = "comparison:share"
    
    # Training permissions
    TRAINING_CREATE = "training:create"
    TRAINING_READ = "training:read"
    TRAINING_UPDATE = "training:update"
    TRAINING_DELETE = "training:delete"
    TRAINING_EXECUTE = "training:execute"
    
    # Model permissions
    MODEL_CREATE = "model:create"
    MODEL_READ = "model:read"
    MODEL_UPDATE = "model:update"
    MODEL_DELETE = "model:delete"
    MODEL_DEPLOY = "model:deploy"
    
    # User management permissions
    USER_CREATE = "user:create"
    USER_READ = "user:read"
    USER_UPDATE = "user:update"
    USER_DELETE = "user:delete"
    USER_MANAGE_ROLES = "user:manage_roles"
    
    # System permissions
    SYSTEM_MONITOR = "system:monitor"
    SYSTEM_CONFIGURE = "system:configure"
    SYSTEM_BACKUP = "system:backup"
    SYSTEM_ADMIN = "system:admin"
    
    # Analytics permissions
    ANALYTICS_READ = "analytics:read"
    ANALYTICS_EXPORT = "analytics:export"


class Role(str, Enum):
    """Available roles in the system."""
    
    ADMIN = "admin"
    MODERATOR = "moderator"
    USER = "user"
    VIEWER = "viewer"


# Role-Permission mapping
ROLE_PERMISSIONS: dict[Role, Set[Permission]] = {
    Role.ADMIN: {
        # All permissions for admin
        *list(Permission)
    },
    
    Role.MODERATOR: {
        # File permissions
        Permission.FILE_CREATE,
        Permission.FILE_READ,
        Permission.FILE_UPDATE,
        Permission.FILE_DELETE,
        Permission.FILE_SHARE,
        
        # Comparison permissions
        Permission.COMPARISON_CREATE,
        Permission.COMPARISON_READ,
        Permission.COMPARISON_UPDATE,
        Permission.COMPARISON_DELETE,
        Permission.COMPARISON_SHARE,
        
        # Training permissions
        Permission.TRAINING_CREATE,
        Permission.TRAINING_READ,
        Permission.TRAINING_UPDATE,
        Permission.TRAINING_DELETE,
        Permission.TRAINING_EXECUTE,
        
        # Model permissions
        Permission.MODEL_CREATE,
        Permission.MODEL_READ,
        Permission.MODEL_UPDATE,
        Permission.MODEL_DELETE,
        Permission.MODEL_DEPLOY,
        
        # Limited user management
        Permission.USER_READ,
        Permission.USER_UPDATE,
        
        # System monitoring
        Permission.SYSTEM_MONITOR,
        
        # Analytics
        Permission.ANALYTICS_READ,
        Permission.ANALYTICS_EXPORT,
    },
    
    Role.USER: {
        # File permissions
        Permission.FILE_CREATE,
        Permission.FILE_READ,
        Permission.FILE_UPDATE,
        Permission.FILE_DELETE,
        Permission.FILE_SHARE,
        
        # Comparison permissions
        Permission.COMPARISON_CREATE,
        Permission.COMPARISON_READ,
        Permission.COMPARISON_UPDATE,
        Permission.COMPARISON_DELETE,
        Permission.COMPARISON_SHARE,
        
        # Training permissions
        Permission.TRAINING_CREATE,
        Permission.TRAINING_READ,
        Permission.TRAINING_UPDATE,
        Permission.TRAINING_DELETE,
        Permission.TRAINING_EXECUTE,
        
        # Model permissions (limited)
        Permission.MODEL_READ,
        Permission.MODEL_CREATE,
        Permission.MODEL_UPDATE,
        
        # Analytics (read only)
        Permission.ANALYTICS_READ,
    },
    
    Role.VIEWER: {
        # Read-only permissions
        Permission.FILE_READ,
        Permission.COMPARISON_READ,
        Permission.TRAINING_READ,
        Permission.MODEL_READ,
        Permission.ANALYTICS_READ,
    }
}


def get_role_permissions(role: Role) -> Set[Permission]:
    """
    Get all permissions for a given role.
    
    Args:
        role: The role to get permissions for
        
    Returns:
        Set of permissions for the role
    """
    return ROLE_PERMISSIONS.get(role, set())


def has_permission(user_role: Role, required_permission: Permission) -> bool:
    """
    Check if a user role has a specific permission.
    
    Args:
        user_role: The user's role
        required_permission: The permission to check
        
    Returns:
        True if the role has the permission, False otherwise
    """
    role_permissions = get_role_permissions(user_role)
    return required_permission in role_permissions


def check_permission(user_role: Role, required_permission: Permission) -> None:
    """
    Check if a user role has a specific permission and raise exception if not.
    
    Args:
        user_role: The user's role
        required_permission: The permission to check
        
    Raises:
        HTTPException: If the user doesn't have the required permission
    """
    if not has_permission(user_role, required_permission):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=f"Insufficient permissions. Required: {required_permission.value}"
        )


def check_multiple_permissions(
    user_role: Role, 
    required_permissions: List[Permission],
    require_all: bool = True
) -> None:
    """
    Check if a user role has multiple permissions.
    
    Args:
        user_role: The user's role
        required_permissions: List of permissions to check
        require_all: If True, requires all permissions. If False, requires any permission.
        
    Raises:
        HTTPException: If the user doesn't have the required permissions
    """
    role_permissions = get_role_permissions(user_role)
    
    if require_all:
        missing_permissions = set(required_permissions) - role_permissions
        if missing_permissions:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Missing permissions: {[p.value for p in missing_permissions]}"
            )
    else:
        has_any = any(perm in role_permissions for perm in required_permissions)
        if not has_any:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Requires at least one of: {[p.value for p in required_permissions]}"
            )


class ResourceOwnership:
    """Utility class for checking resource ownership."""
    
    @staticmethod
    def check_ownership_or_permission(
        user_id: int,
        resource_owner_id: int,
        user_role: Role,
        required_permission: Permission
    ) -> None:
        """
        Check if user owns resource or has required permission.
        
        Args:
            user_id: ID of the requesting user
            resource_owner_id: ID of the resource owner
            user_role: Role of the requesting user
            required_permission: Permission needed if not owner
            
        Raises:
            HTTPException: If user doesn't own resource and lacks permission
        """
        # Allow if user owns the resource
        if user_id == resource_owner_id:
            return
            
        # Otherwise check if user has required permission
        check_permission(user_role, required_permission)
    
    @staticmethod
    def is_owner_or_has_permission(
        user_id: int,
        resource_owner_id: int,
        user_role: Role,
        required_permission: Permission
    ) -> bool:
        """
        Check if user owns resource or has required permission (non-throwing).
        
        Args:
            user_id: ID of the requesting user
            resource_owner_id: ID of the resource owner
            user_role: Role of the requesting user
            required_permission: Permission needed if not owner
            
        Returns:
            True if user owns resource or has permission, False otherwise
        """
        # Allow if user owns the resource
        if user_id == resource_owner_id:
            return True
            
        # Otherwise check if user has required permission
        return has_permission(user_role, required_permission)


def get_effective_permissions(user_roles: List[Role]) -> Set[Permission]:
    """
    Get effective permissions for a user with multiple roles.
    
    Args:
        user_roles: List of roles assigned to the user
        
    Returns:
        Set of all permissions from all roles
    """
    effective_permissions = set()
    for role in user_roles:
        effective_permissions.update(get_role_permissions(role))
    return effective_permissions


def validate_role_hierarchy(assigner_role: Role, target_role: Role) -> bool:
    """
    Validate if a user can assign/modify a role based on hierarchy.
    
    Args:
        assigner_role: Role of the user trying to assign/modify
        target_role: Role being assigned/modified
        
    Returns:
        True if assignment is allowed, False otherwise
    """
    # Define role hierarchy (higher values = higher privileges)
    role_hierarchy = {
        Role.VIEWER: 1,
        Role.USER: 2,
        Role.MODERATOR: 3,
        Role.ADMIN: 4
    }
    
    assigner_level = role_hierarchy.get(assigner_role, 0)
    target_level = role_hierarchy.get(target_role, 0)
    
    # Can only assign roles at same level or lower
    return assigner_level >= target_level