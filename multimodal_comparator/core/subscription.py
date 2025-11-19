"""
Subscription Management System

Implements ChatGPT-like tiered subscription system:
- Free, Basic, Professional, Enterprise tiers
- Feature access control based on subscription
- Usage tracking and limits
- Subscription lifecycle management
"""

from typing import Dict, Any, List, Optional, Set
from enum import Enum
from dataclasses import dataclass, asdict
from datetime import datetime, timedelta
import json
import logging

logger = logging.getLogger(__name__)

class SubscriptionTier(Enum):
    """Available subscription tiers"""
    FREE = "free"
    BASIC = "basic"
    PROFESSIONAL = "professional"
    ENTERPRISE = "enterprise"

class FeatureAccess(Enum):
    """Feature access levels"""
    BASIC_COMPARISON = "basic_comparison"
    ADVANCED_COMPARISON = "advanced_comparison"
    BATCH_PROCESSING = "batch_processing"
    API_ACCESS = "api_access"
    PREMIUM_MODELS = "premium_models"
    CUSTOM_MODELS = "custom_models"
    PRIORITY_SUPPORT = "priority_support"
    ADVANCED_ANALYTICS = "advanced_analytics"
    WHITE_LABEL = "white_label"
    ENTERPRISE_SSO = "enterprise_sso"
    CUSTOM_INTEGRATION = "custom_integration"
    UNLIMITED_STORAGE = "unlimited_storage"

@dataclass
class SubscriptionLimits:
    """Usage limits for subscription tiers"""
    max_comparisons_per_month: int
    max_file_size_mb: int
    max_concurrent_jobs: int
    max_api_calls_per_day: int
    storage_gb: int
    features: Set[FeatureAccess]
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'max_comparisons_per_month': self.max_comparisons_per_month,
            'max_file_size_mb': self.max_file_size_mb,
            'max_concurrent_jobs': self.max_concurrent_jobs,
            'max_api_calls_per_day': self.max_api_calls_per_day,
            'storage_gb': self.storage_gb,
            'features': [f.value for f in self.features]
        }

@dataclass
class UserSubscription:
    """User subscription information"""
    user_id: str
    tier: SubscriptionTier
    status: str  # active, canceled, expired, suspended
    started_at: datetime
    expires_at: Optional[datetime]
    auto_renew: bool
    payment_method_id: Optional[str]
    
    # Usage tracking
    current_period_start: datetime
    comparisons_used: int = 0
    api_calls_used: int = 0
    storage_used_gb: float = 0.0
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'user_id': self.user_id,
            'tier': self.tier.value,
            'status': self.status,
            'started_at': self.started_at.isoformat(),
            'expires_at': self.expires_at.isoformat() if self.expires_at else None,
            'auto_renew': self.auto_renew,
            'payment_method_id': self.payment_method_id,
            'current_period_start': self.current_period_start.isoformat(),
            'comparisons_used': self.comparisons_used,
            'api_calls_used': self.api_calls_used,
            'storage_used_gb': self.storage_used_gb
        }

class SubscriptionConfig:
    """Subscription configuration and limits"""
    
    TIER_LIMITS = {
        SubscriptionTier.FREE: SubscriptionLimits(
            max_comparisons_per_month=10,
            max_file_size_mb=5,
            max_concurrent_jobs=1,
            max_api_calls_per_day=0,
            storage_gb=1,
            features={FeatureAccess.BASIC_COMPARISON}
        ),
        SubscriptionTier.BASIC: SubscriptionLimits(
            max_comparisons_per_month=100,
            max_file_size_mb=25,
            max_concurrent_jobs=3,
            max_api_calls_per_day=100,
            storage_gb=10,
            features={
                FeatureAccess.BASIC_COMPARISON,
                FeatureAccess.ADVANCED_COMPARISON,
                FeatureAccess.API_ACCESS
            }
        ),
        SubscriptionTier.PROFESSIONAL: SubscriptionLimits(
            max_comparisons_per_month=1000,
            max_file_size_mb=100,
            max_concurrent_jobs=10,
            max_api_calls_per_day=1000,
            storage_gb=100,
            features={
                FeatureAccess.BASIC_COMPARISON,
                FeatureAccess.ADVANCED_COMPARISON,
                FeatureAccess.BATCH_PROCESSING,
                FeatureAccess.API_ACCESS,
                FeatureAccess.PREMIUM_MODELS,
                FeatureAccess.PRIORITY_SUPPORT,
                FeatureAccess.ADVANCED_ANALYTICS
            }
        ),
        SubscriptionTier.ENTERPRISE: SubscriptionLimits(
            max_comparisons_per_month=-1,  # Unlimited
            max_file_size_mb=1000,
            max_concurrent_jobs=50,
            max_api_calls_per_day=-1,  # Unlimited
            storage_gb=-1,  # Unlimited
            features={
                FeatureAccess.BASIC_COMPARISON,
                FeatureAccess.ADVANCED_COMPARISON,
                FeatureAccess.BATCH_PROCESSING,
                FeatureAccess.API_ACCESS,
                FeatureAccess.PREMIUM_MODELS,
                FeatureAccess.CUSTOM_MODELS,
                FeatureAccess.PRIORITY_SUPPORT,
                FeatureAccess.ADVANCED_ANALYTICS,
                FeatureAccess.WHITE_LABEL,
                FeatureAccess.ENTERPRISE_SSO,
                FeatureAccess.CUSTOM_INTEGRATION,
                FeatureAccess.UNLIMITED_STORAGE
            }
        )
    }
    
    TIER_PRICING = {
        SubscriptionTier.FREE: 0.00,
        SubscriptionTier.BASIC: 19.99,
        SubscriptionTier.PROFESSIONAL: 99.99,
        SubscriptionTier.ENTERPRISE: 499.99
    }

class SubscriptionManager:
    """Manages user subscriptions and feature access"""
    
    def __init__(self):
        self.config = SubscriptionConfig()
        self.subscriptions: Dict[str, UserSubscription] = {}
        self._load_subscriptions()
    
    def _load_subscriptions(self):
        """Load existing subscriptions from storage"""
        # In production, this would load from database
        pass
    
    def create_subscription(self, user_id: str, tier: SubscriptionTier) -> UserSubscription:
        """Create a new subscription for a user"""
        now = datetime.utcnow()
        
        # Calculate expiration based on tier
        if tier == SubscriptionTier.FREE:
            expires_at = None  # Free tier doesn't expire
        else:
            expires_at = now + timedelta(days=30)  # Monthly billing
        
        subscription = UserSubscription(
            user_id=user_id,
            tier=tier,
            status="active",
            started_at=now,
            expires_at=expires_at,
            auto_renew=True,
            payment_method_id=None,
            current_period_start=now
        )
        
        self.subscriptions[user_id] = subscription
        logger.info(f"Created {tier.value} subscription for user {user_id}")
        
        return subscription
    
    def get_subscription(self, user_id: str) -> Optional[UserSubscription]:
        """Get user's current subscription"""
        subscription = self.subscriptions.get(user_id)
        
        if not subscription:
            # Create default free subscription
            return self.create_subscription(user_id, SubscriptionTier.FREE)
        
        # Check if subscription is expired
        if subscription.expires_at and subscription.expires_at < datetime.utcnow():
            if subscription.auto_renew and subscription.payment_method_id:
                # Auto-renew subscription
                self._renew_subscription(subscription)
            else:
                # Downgrade to free tier
                subscription.tier = SubscriptionTier.FREE
                subscription.status = "expired"
        
        return subscription
    
    def upgrade_subscription(self, user_id: str, new_tier: SubscriptionTier) -> bool:
        """Upgrade user's subscription"""
        try:
            subscription = self.get_subscription(user_id)
            if not subscription:
                return False
            
            old_tier = subscription.tier
            subscription.tier = new_tier
            subscription.status = "active"
            subscription.started_at = datetime.utcnow()
            
            # Reset usage for new billing period
            subscription.current_period_start = datetime.utcnow()
            subscription.comparisons_used = 0
            subscription.api_calls_used = 0
            
            # Calculate new expiration
            if new_tier != SubscriptionTier.FREE:
                subscription.expires_at = datetime.utcnow() + timedelta(days=30)
            else:
                subscription.expires_at = None
            
            logger.info(f"Upgraded user {user_id} from {old_tier.value} to {new_tier.value}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to upgrade subscription for user {user_id}: {e}")
            return False
    
    def _renew_subscription(self, subscription: UserSubscription):
        """Renew a subscription"""
        subscription.expires_at = datetime.utcnow() + timedelta(days=30)
        subscription.current_period_start = datetime.utcnow()
        subscription.comparisons_used = 0
        subscription.api_calls_used = 0
        subscription.status = "active"
        
        logger.info(f"Renewed subscription for user {subscription.user_id}")
    
    def check_feature_access(self, user_id: str, feature: FeatureAccess) -> bool:
        """Check if user has access to a specific feature"""
        subscription = self.get_subscription(user_id)
        if not subscription or subscription.status != "active":
            return False
        
        limits = self.config.TIER_LIMITS.get(subscription.tier)
        if not limits:
            return False
        
        return feature in limits.features
    
    def check_usage_limit(self, user_id: str, usage_type: str, amount: int = 1) -> bool:
        """Check if user can perform an action within their limits"""
        subscription = self.get_subscription(user_id)
        if not subscription or subscription.status != "active":
            return False
        
        limits = self.config.TIER_LIMITS.get(subscription.tier)
        if not limits:
            return False
        
        # Check specific usage limits
        if usage_type == "comparison":
            if limits.max_comparisons_per_month == -1:  # Unlimited
                return True
            return subscription.comparisons_used + amount <= limits.max_comparisons_per_month
        
        elif usage_type == "api_call":
            if limits.max_api_calls_per_day == -1:  # Unlimited
                return True
            return subscription.api_calls_used + amount <= limits.max_api_calls_per_day
        
        elif usage_type == "storage":
            if limits.storage_gb == -1:  # Unlimited
                return True
            return subscription.storage_used_gb <= limits.storage_gb
        
        elif usage_type == "file_size":
            return amount <= limits.max_file_size_mb
        
        elif usage_type == "concurrent_jobs":
            return amount <= limits.max_concurrent_jobs
        
        return False
    
    def record_usage(self, user_id: str, usage_type: str, amount: int = 1):
        """Record usage for billing and limits"""
        subscription = self.get_subscription(user_id)
        if not subscription:
            return
        
        # Reset usage if new billing period
        now = datetime.utcnow()
        if usage_type in ["comparison", "api_call"]:
            # Check if we're in a new billing period
            if usage_type == "comparison":
                period_start = subscription.current_period_start
                if now.month != period_start.month or now.year != period_start.year:
                    subscription.current_period_start = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
                    subscription.comparisons_used = 0
            
            elif usage_type == "api_call":
                # Daily reset for API calls
                if now.date() != subscription.current_period_start.date():
                    subscription.api_calls_used = 0
        
        # Record usage
        if usage_type == "comparison":
            subscription.comparisons_used += amount
        elif usage_type == "api_call":
            subscription.api_calls_used += amount
        elif usage_type == "storage":
            subscription.storage_used_gb += amount
        
        logger.debug(f"Recorded {usage_type} usage for user {user_id}: {amount}")
    
    def get_usage_stats(self, user_id: str) -> Dict[str, Any]:
        """Get user's current usage statistics"""
        subscription = self.get_subscription(user_id)
        if not subscription:
            return {}
        
        limits = self.config.TIER_LIMITS.get(subscription.tier)
        if not limits:
            return {}
        
        return {
            'tier': subscription.tier.value,
            'status': subscription.status,
            'usage': {
                'comparisons': {
                    'used': subscription.comparisons_used,
                    'limit': limits.max_comparisons_per_month,
                    'unlimited': limits.max_comparisons_per_month == -1
                },
                'api_calls': {
                    'used': subscription.api_calls_used,
                    'limit': limits.max_api_calls_per_day,
                    'unlimited': limits.max_api_calls_per_day == -1
                },
                'storage': {
                    'used_gb': subscription.storage_used_gb,
                    'limit_gb': limits.storage_gb,
                    'unlimited': limits.storage_gb == -1
                }
            },
            'features': [f.value for f in limits.features],
            'expires_at': subscription.expires_at.isoformat() if subscription.expires_at else None
        }
    
    def get_tier_info(self, tier: SubscriptionTier) -> Dict[str, Any]:
        """Get information about a subscription tier"""
        limits = self.config.TIER_LIMITS.get(tier)
        if not limits:
            return {}
        
        return {
            'tier': tier.value,
            'price': self.config.TIER_PRICING.get(tier, 0),
            'limits': limits.to_dict()
        }
    
    def get_all_tiers(self) -> List[Dict[str, Any]]:
        """Get information about all subscription tiers"""
        return [self.get_tier_info(tier) for tier in SubscriptionTier]

# Global subscription manager instance
subscription_manager = SubscriptionManager()