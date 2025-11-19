#!/usr/bin/env python3
"""
Utils Package for Medical AI System
حزمة الأدوات المساعدة لنظام الذكاء الاصطناعي الطبي
"""

from .logger import (
    get_logger,
    setup_logging,
    log_api_request,
    log_prediction,
    log_database_operation,
    log_security_event,
    log_system_health,
    log_performance,
    log_error_with_context,
    log_audit_event
)

from .auth import (
    AuthManager,
    auth_manager,
    validate_email,
    validate_password,
    validate_username,
    require_auth,
    require_role,
    require_permission,
    get_role_permissions,
    has_permission,
    RateLimiter,
    rate_limiter,
    generate_csrf_token,
    verify_csrf_token,
    sanitize_input,
    hash_sensitive_data,
    SessionManager,
    session_manager,
    get_current_user,
    is_admin,
    is_authenticated
)

__all__ = [
    # Logger functions
    'get_logger',
    'setup_logging',
    'log_api_request',
    'log_prediction',
    'log_database_operation',
    'log_security_event',
    'log_system_health',
    'log_performance',
    'log_error_with_context',
    'log_audit_event',
    
    # Auth functions
    'AuthManager',
    'auth_manager',
    'validate_email',
    'validate_password',
    'validate_username',
    'require_auth',
    'require_role',
    'require_permission',
    'get_role_permissions',
    'has_permission',
    'RateLimiter',
    'rate_limiter',
    'generate_csrf_token',
    'verify_csrf_token',
    'sanitize_input',
    'hash_sensitive_data',
    'SessionManager',
    'session_manager',
    'get_current_user',
    'is_admin',
    'is_authenticated'
]
