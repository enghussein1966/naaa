"""
Security module for authentication, authorization, and permissions.
"""
from .auth import (
    create_access_token,
    create_refresh_token,
    verify_token,
    get_subject_from_token,
    verify_password,
    get_password_hash,
    generate_password_reset_token,
    generate_api_key,
    validate_password_strength,
    SecurityHeaders,
    create_csrf_token,
    verify_csrf_token
)
from .permissions import (
    Permission,
    Role,
    ROLE_PERMISSIONS,
    get_role_permissions,
    has_permission,
    check_permission,
    check_multiple_permissions,
    ResourceOwnership,
    get_effective_permissions,
    validate_role_hierarchy
)
from .dependencies import (
    get_current_user_id,
    get_current_user,
    get_current_active_user,
    get_optional_current_user,
    require_permission,
    require_role,
    require_admin,
    require_moderator_or_admin,
    OwnershipChecker,
    rate_limit_checker,
    api_key_checker
)

__all__ = [
    # Auth utilities
    "create_access_token",
    "create_refresh_token",
    "verify_token",
    "get_subject_from_token",
    "verify_password",
    "get_password_hash",
    "generate_password_reset_token",
    "generate_api_key",
    "validate_password_strength",
    "SecurityHeaders",
    "create_csrf_token",
    "verify_csrf_token",
    
    # Permissions
    "Permission",
    "Role",
    "ROLE_PERMISSIONS",
    "get_role_permissions",
    "has_permission",
    "check_permission",
    "check_multiple_permissions",
    "ResourceOwnership",
    "get_effective_permissions",
    "validate_role_hierarchy",
    
    # Dependencies
    "get_current_user_id",
    "get_current_user",
    "get_current_active_user",
    "get_optional_current_user",
    "require_permission",
    "require_role",
    "require_admin",
    "require_moderator_or_admin",
    "OwnershipChecker",
    "rate_limit_checker",
    "api_key_checker"
]