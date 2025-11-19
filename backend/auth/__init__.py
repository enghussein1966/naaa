"""
Authentication Module
"""

from .jwt_handler import (
    JWTHandler,
    get_current_user,
    require_role,
    require_admin,
    require_doctor,
    require_researcher
)

__all__ = [
    'JWTHandler',
    'get_current_user',
    'require_role',
    'require_admin',
    'require_doctor',
    'require_researcher'
]
