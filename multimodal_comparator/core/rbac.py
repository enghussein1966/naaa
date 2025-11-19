"""
Role-Based Access Control (RBAC) and Subscription Management System.
Handles user permissions, role management, and subscription feature gating.
"""

import json
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Set, Any, Union, Callable
from dataclasses import dataclass, field
from enum import Enum
from functools import wraps
import hashlib

from sqlalchemy.orm import Session
from database.models import User, Role, Plan, UserRole, PlanType, UserStatus

logger = logging.getLogger(__name__)

class Permission(str, Enum):
    """System permissions"""
    # User management
    USER_CREATE = "user.create"
    USER_READ = "user.read"
    USER_UPDATE = "user.update"
    USER_DELETE = "user.delete"
    
    # Dataset management
    DATASET_CREATE = "dataset.create"
    DATASET_READ = "dataset.read"
    DATASET_UPDATE = "dataset.update"
    DATASET_DELETE = "dataset.delete"
    
    # File management
    FILE_UPLOAD = "file.upload"
    FILE_READ = "file.read"
    FILE_UPDATE = "file.update"
    FILE_DELETE = "file.delete"
    
    # Training management
    TRAINING_CREATE = "training.create"
    TRAINING_READ = "training.read"
    TRAINING_UPDATE = "training.update"
    TRAINING_DELETE = "training.delete"
    
    # Model management
    MODEL_CREATE = "model.create"
    MODEL_READ = "model.read"
    MODEL_UPDATE = "model.update"
    MODEL_DELETE = "model.delete"
    
    # Inference
    INFERENCE_RUN = "inference.run"
    INFERENCE_BATCH = "inference.batch"
    
    # System administration
    SYSTEM_CONFIG = "system.config"
    AUDIT_READ = "audit.read"
    TAXONOMY_UPDATE = "taxonomy.update"
    
    # API access
    API_ACCESS = "api.access"

class Feature(str, Enum):
    """System features that can be gated by subscription"""
    BASIC_INFERENCE = "basic_inference"
    ADVANCED_INFERENCE = "advanced_inference"
    CUSTOM_DATASETS = "custom_datasets"
    BASIC_TRAINING = "basic_training"
    ADVANCED_TRAINING = "advanced_training"
    MODEL_FINE_TUNING = "model_fine_tuning"
    API_ACCESS = "api_access"
    PRIORITY_SUPPORT = "priority_support"
    UNLIMITED_ACCESS = "unlimited_access"
    CUSTOM_MODELS = "custom_models"
    ON_PREMISE_DEPLOYMENT = "on_premise_deployment"
    DEDICATED_SUPPORT = "dedicated_support"
    SLA_GUARANTEE = "sla_guarantee"
    CUSTOM_INTEGRATIONS = "custom_integrations"
    ADVANCED_ANALYTICS = "advanced_analytics"
    WHITE_LABEL = "white_label"

@dataclass
class QuotaLimit:
    """Represents a quota limit for a user or plan"""
    name: str
    limit: int  # -1 for unlimited
    used: int = 0
    period: str = "monthly"  # daily, monthly, yearly
    reset_date: Optional[datetime] = None
    
    def is_exceeded(self) -> bool:
        """Check if quota is exceeded"""
        if self.limit == -1:  # Unlimited
            return False
        return self.used >= self.limit
    
    def remaining(self) -> int:
        """Get remaining quota"""
        if self.limit == -1:
            return float('inf')
        return max(0, self.limit - self.used)
    
    def usage_percentage(self) -> float:
        """Get usage as percentage"""
        if self.limit == -1:
            return 0.0
        return min(100.0, (self.used / self.limit) * 100.0)

@dataclass
class AccessContext:
    """Context for access control decisions"""
    user_id: str
    user_role: UserRole
    user_plan: PlanType
    user_status: UserStatus
    permissions: Set[Permission]
    features: Set[Feature]
    quotas: Dict[str, QuotaLimit] = field(default_factory=dict)
    
    # Request context
    ip_address: Optional[str] = None
    user_agent: Optional[str] = None
    endpoint: Optional[str] = None
    
    def has_permission(self, permission: Permission) -> bool:
        """Check if user has specific permission"""
        return permission in self.permissions
    
    def has_feature(self, feature: Feature) -> bool:
        """Check if user has access to feature"""
        return feature in self.features
    
    def can_use_quota(self, quota_name: str, amount: int = 1) -> bool:
        """Check if user can use quota"""
        if quota_name not in self.quotas:
            return True  # No limit defined
        
        quota = self.quotas[quota_name]
        return quota.remaining() >= amount

class RBACManager:
    """Manages role-based access control"""
    
    def __init__(self, db_session: Session):
        self.db = db_session
        self._permission_cache = {}
        self._plan_cache = {}
    
    def get_user_permissions(self, user_id: str) -> Set[Permission]:
        """Get all permissions for a user"""
        user = self.db.query(User).filter(User.id == user_id).first()
        if not user:
            return set()
        
        # Check cache
        cache_key = f"permissions_{user_id}_{user.role}"
        if cache_key in self._permission_cache:
            return self._permission_cache[cache_key]
        
        # Get role permissions
        role = self.db.query(Role).filter(Role.name == user.role).first()
        permissions = set()
        
        if role and role.permissions:
            for perm_str in role.permissions:
                try:
                    permission = Permission(perm_str)
                    permissions.add(permission)
                except ValueError:
                    logger.warning(f"Unknown permission: {perm_str}")
        
        # Cache result
        self._permission_cache[cache_key] = permissions
        return permissions
    
    def get_plan_features(self, plan_name: str) -> Set[Feature]:
        """Get all features available for a plan"""
        # Check cache
        if plan_name in self._plan_cache:
            return self._plan_cache[plan_name]
        
        plan = self.db.query(Plan).filter(Plan.name == plan_name).first()
        features = set()
        
        if plan and plan.features_json and 'features' in plan.features_json:
            for feature_str in plan.features_json['features']:
                try:
                    feature = Feature(feature_str)
                    features.add(feature)
                except ValueError:
                    logger.warning(f"Unknown feature: {feature_str}")
        
        # Cache result
        self._plan_cache[plan_name] = features
        return features
    
    def get_plan_quotas(self, plan_name: str) -> Dict[str, QuotaLimit]:
        """Get quota limits for a plan"""
        plan = self.db.query(Plan).filter(Plan.name == plan_name).first()
        quotas = {}
        
        if plan and plan.features_json:
            features = plan.features_json
            
            # Map plan features to quota limits
            quota_mappings = {
                'max_datasets': 'datasets',
                'max_files_per_dataset': 'files_per_dataset',
                'max_file_size_mb': 'file_size_mb',
                'max_training_jobs_per_month': 'training_jobs',
                'max_inference_requests_per_day': 'inference_requests',
                'gpu_hours_per_month': 'gpu_hours',
                'storage_limit_gb': 'storage_gb'
            }
            
            for plan_key, quota_name in quota_mappings.items():
                if plan_key in features:
                    limit = features[plan_key]
                    period = "monthly" if "month" in plan_key else "daily" if "day" in plan_key else "total"
                    
                    quotas[quota_name] = QuotaLimit(
                        name=quota_name,
                        limit=limit,
                        period=period
                    )
        
        return quotas
    
    def create_access_context(
        self,
        user_id: str,
        ip_address: Optional[str] = None,
        user_agent: Optional[str] = None,
        endpoint: Optional[str] = None
    ) -> Optional[AccessContext]:
        """Create access context for a user"""
        user = self.db.query(User).filter(User.id == user_id).first()
        if not user:
            return None
        
        # Get permissions and features
        permissions = self.get_user_permissions(user_id)
        features = self.get_plan_features(user.plan)
        quotas = self.get_plan_quotas(user.plan)
        
        # Load current quota usage (would be implemented with usage tracking)
        # For now, initialize with zero usage
        for quota in quotas.values():
            quota.used = 0  # This would be loaded from usage tracking system
        
        return AccessContext(
            user_id=user_id,
            user_role=UserRole(user.role),
            user_plan=PlanType(user.plan),
            user_status=UserStatus(user.status),
            permissions=permissions,
            features=features,
            quotas=quotas,
            ip_address=ip_address,
            user_agent=user_agent,
            endpoint=endpoint
        )
    
    def check_access(
        self,
        context: AccessContext,
        required_permission: Optional[Permission] = None,
        required_feature: Optional[Feature] = None,
        required_quota: Optional[Tuple[str, int]] = None
    ) -> Tuple[bool, Optional[str]]:
        """
        Check if user has access based on context.
        
        Returns:
            (allowed, reason_if_denied)
        """
        # Check user status
        if context.user_status != UserStatus.ACTIVE:
            return False, f"User account is {context.user_status.value}"
        
        # Check permission
        if required_permission and not context.has_permission(required_permission):
            return False, f"Missing permission: {required_permission.value}"
        
        # Check feature access
        if required_feature and not context.has_feature(required_feature):
            return False, f"Feature not available in {context.user_plan.value} plan: {required_feature.value}"
        
        # Check quota
        if required_quota:
            quota_name, amount = required_quota
            if not context.can_use_quota(quota_name, amount):
                quota = context.quotas.get(quota_name)
                if quota:
                    return False, f"Quota exceeded: {quota_name} ({quota.used}/{quota.limit})"
                else:
                    return False, f"Unknown quota: {quota_name}"
        
        return True, None
    
    def clear_cache(self):
        """Clear permission and plan caches"""
        self._permission_cache.clear()
        self._plan_cache.clear()

class SubscriptionManager:
    """Manages user subscriptions and plan upgrades/downgrades"""
    
    def __init__(self, db_session: Session):
        self.db = db_session
    
    def upgrade_user_plan(
        self,
        user_id: str,
        new_plan: PlanType,
        actor_id: Optional[str] = None
    ) -> bool:
        """Upgrade user to a new plan"""
        user = self.db.query(User).filter(User.id == user_id).first()
        if not user:
            return False
        
        old_plan = user.plan
        user.plan = new_plan.value
        user.updated_at = datetime.utcnow()
        
        # Log the change
        logger.info(f"User {user_id} plan changed from {old_plan} to {new_plan.value} by {actor_id}")
        
        # Would trigger audit log entry here
        self._create_audit_entry(
            actor_id=actor_id,
            action="PLAN_UPGRADE",
            entity="User",
            entity_id=user_id,
            old_values={"plan": old_plan},
            new_values={"plan": new_plan.value}
        )
        
        return True
    
    def check_plan_limits(self, user_id: str) -> Dict[str, Any]:
        """Check current usage against plan limits"""
        user = self.db.query(User).filter(User.id == user_id).first()
        if not user:
            return {"error": "User not found"}
        
        rbac = RBACManager(self.db)
        quotas = rbac.get_plan_quotas(user.plan)
        
        # Get actual usage (would be implemented with usage tracking)
        current_usage = self._get_current_usage(user_id)
        
        limits_status = {}
        for quota_name, quota in quotas.items():
            used = current_usage.get(quota_name, 0)
            quota.used = used
            
            limits_status[quota_name] = {
                "limit": quota.limit,
                "used": used,
                "remaining": quota.remaining(),
                "percentage": quota.usage_percentage(),
                "exceeded": quota.is_exceeded()
            }
        
        return {
            "user_id": user_id,
            "plan": user.plan,
            "limits": limits_status,
            "overall_status": "exceeded" if any(q.is_exceeded() for q in quotas.values()) else "ok"
        }
    
    def get_plan_comparison(self) -> Dict[str, Any]:
        """Get comparison of all available plans"""
        plans = self.db.query(Plan).filter(Plan.is_active == True).all()
        
        comparison = {}
        for plan in plans:
            features = plan.features_json or {}
            
            comparison[plan.name] = {
                "display_name": plan.display_name,
                "description": plan.description,
                "price_monthly": plan.price_monthly,
                "price_yearly": plan.price_yearly,
                "features": features.get("features", []),
                "limits": {
                    "max_datasets": features.get("max_datasets", 0),
                    "max_files_per_dataset": features.get("max_files_per_dataset", 0),
                    "max_training_jobs_per_month": features.get("max_training_jobs_per_month", 0),
                    "storage_limit_gb": features.get("storage_limit_gb", 0),
                    "gpu_hours_per_month": features.get("gpu_hours_per_month", 0)
                }
            }
        
        return comparison
    
    def _get_current_usage(self, user_id: str) -> Dict[str, int]:
        """Get current usage statistics for user"""
        # This would be implemented with actual usage tracking
        # For now, return mock data
        return {
            "datasets": 0,
            "files_per_dataset": 0,
            "training_jobs": 0,
            "inference_requests": 0,
            "gpu_hours": 0,
            "storage_gb": 0
        }
    
    def _create_audit_entry(self, **kwargs):
        """Create audit log entry (would be implemented with actual audit system)"""
        pass

def require_permission(permission: Permission):
    """Decorator to require specific permission"""
    def decorator(func: Callable):
        @wraps(func)
        def wrapper(*args, **kwargs):
            # Extract context from kwargs or create it
            context = kwargs.get('context')
            if not context and 'user_id' in kwargs:
                # Create context if not provided
                rbac = RBACManager(kwargs.get('db'))  # Assuming db is passed
                context = rbac.create_access_context(kwargs['user_id'])
            
            if not context:
                raise PermissionError("No access context available")
            
            allowed, reason = RBACManager(None).check_access(
                context, required_permission=permission
            )
            
            if not allowed:
                raise PermissionError(f"Access denied: {reason}")
            
            return func(*args, **kwargs)
        return wrapper
    return decorator

def require_feature(feature: Feature):
    """Decorator to require specific feature access"""
    def decorator(func: Callable):
        @wraps(func)
        def wrapper(*args, **kwargs):
            context = kwargs.get('context')
            if not context and 'user_id' in kwargs:
                rbac = RBACManager(kwargs.get('db'))
                context = rbac.create_access_context(kwargs['user_id'])
            
            if not context:
                raise PermissionError("No access context available")
            
            allowed, reason = RBACManager(None).check_access(
                context, required_feature=feature
            )
            
            if not allowed:
                raise PermissionError(f"Feature access denied: {reason}")
            
            return func(*args, **kwargs)
        return wrapper
    return decorator

def require_quota(quota_name: str, amount: int = 1):
    """Decorator to require quota availability"""
    def decorator(func: Callable):
        @wraps(func)
        def wrapper(*args, **kwargs):
            context = kwargs.get('context')
            if not context and 'user_id' in kwargs:
                rbac = RBACManager(kwargs.get('db'))
                context = rbac.create_access_context(kwargs['user_id'])
            
            if not context:
                raise PermissionError("No access context available")
            
            allowed, reason = RBACManager(None).check_access(
                context, required_quota=(quota_name, amount)
            )
            
            if not allowed:
                raise PermissionError(f"Quota exceeded: {reason}")
            
            return func(*args, **kwargs)
        return wrapper
    return decorator

class QuotaTracker:
    """Tracks and manages quota usage"""
    
    def __init__(self, db_session: Session):
        self.db = db_session
    
    def increment_usage(
        self,
        user_id: str,
        quota_name: str,
        amount: int = 1
    ) -> bool:
        """Increment quota usage for user"""
        # This would be implemented with actual usage tracking table
        # For now, just log the usage
        logger.info(f"Quota usage: user={user_id}, quota={quota_name}, amount={amount}")
        return True
    
    def reset_quota(self, user_id: str, quota_name: str) -> bool:
        """Reset quota usage for user"""
        logger.info(f"Quota reset: user={user_id}, quota={quota_name}")
        return True
    
    def get_usage_stats(self, user_id: str) -> Dict[str, Any]:
        """Get usage statistics for user"""
        # This would return actual usage statistics
        return {
            "datasets": {"used": 0, "limit": 5},
            "training_jobs": {"used": 0, "limit": 10},
            "inference_requests": {"used": 0, "limit": 1000},
            "gpu_hours": {"used": 0, "limit": 10},
            "storage_gb": {"used": 0, "limit": 10}
        }

class AccessControlMiddleware:
    """Middleware for enforcing access control"""
    
    def __init__(self, rbac_manager: RBACManager):
        self.rbac = rbac_manager
    
    def check_endpoint_access(
        self,
        user_id: str,
        endpoint: str,
        method: str,
        ip_address: Optional[str] = None
    ) -> Tuple[bool, Optional[str]]:
        """Check if user can access specific endpoint"""
        context = self.rbac.create_access_context(
            user_id=user_id,
            endpoint=endpoint,
            ip_address=ip_address
        )
        
        if not context:
            return False, "Invalid user"
        
        # Define endpoint permission mappings
        endpoint_permissions = {
            "/admin/datasets": Permission.DATASET_CREATE,
            "/admin/uploads": Permission.FILE_UPLOAD,
            "/admin/training/jobs": Permission.TRAINING_CREATE,
            "/admin/taxonomy": Permission.TAXONOMY_UPDATE,
            "/me": Permission.USER_READ,
        }
        
        required_permission = endpoint_permissions.get(endpoint)
        if required_permission:
            return self.rbac.check_access(context, required_permission=required_permission)
        
        # Default allow for endpoints without specific permissions
        return True, None

# Global instances
_rbac_manager: Optional[RBACManager] = None
_subscription_manager: Optional[SubscriptionManager] = None
_quota_tracker: Optional[QuotaTracker] = None

def get_rbac_manager(db_session: Session) -> RBACManager:
    """Get RBAC manager instance"""
    return RBACManager(db_session)

def get_subscription_manager(db_session: Session) -> SubscriptionManager:
    """Get subscription manager instance"""
    return SubscriptionManager(db_session)

def get_quota_tracker(db_session: Session) -> QuotaTracker:
    """Get quota tracker instance"""
    return QuotaTracker(db_session)

# Export commonly used items
__all__ = [
    'Permission', 'Feature', 'QuotaLimit', 'AccessContext',
    'RBACManager', 'SubscriptionManager', 'QuotaTracker', 'AccessControlMiddleware',
    'require_permission', 'require_feature', 'require_quota',
    'get_rbac_manager', 'get_subscription_manager', 'get_quota_tracker'
]