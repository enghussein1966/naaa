"""
SaaS Subscription System for Medical AI Platform
نظام SaaS والاشتراكات لمنصة الذكاء الاصطناعي الطبي
"""

import os
import json
import logging
import time
import hashlib
import uuid
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional
from dataclasses import dataclass, asdict
from enum import Enum
import sqlite3
import sqlalchemy
from sqlalchemy import create_engine, Column, Integer, String, Float, DateTime, Boolean, Text
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
import stripe
from flask import Flask, request, jsonify, render_template
from flask_cors import CORS
import jwt
from passlib.context import CryptContext

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize Stripe (replace with your actual key)
stripe.api_key = os.getenv('STRIPE_SECRET_KEY', 'sk_test_your_stripe_key_here')

# Password hashing
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# SQLAlchemy setup
Base = declarative_base()
engine = create_engine('sqlite:///saas_subscriptions.db', echo=False)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

class SubscriptionTier(Enum):
    """Subscription tiers"""
    FREE = "free"
    BASIC = "basic"
    PROFESSIONAL = "professional"
    ENTERPRISE = "enterprise"

class PaymentStatus(Enum):
    """Payment status"""
    PENDING = "pending"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"

@dataclass
class SubscriptionPlan:
    """Subscription plan configuration"""
    tier: SubscriptionTier
    name: str
    description: str
    price_monthly: float
    price_yearly: float
    features: List[str]
    limits: Dict[str, int]
    stripe_price_id: str

# Database Models
class User(Base):
    """User model"""
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True)
    password_hash = Column(String)
    name = Column(String)
    organization = Column(String)
    role = Column(String, default="user")
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow)

class Subscription(Base):
    """Subscription model"""
    __tablename__ = "subscriptions"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, index=True)
    tier = Column(String)
    status = Column(String, default="active")
    current_period_start = Column(DateTime)
    current_period_end = Column(DateTime)
    cancel_at_period_end = Column(Boolean, default=False)
    stripe_subscription_id = Column(String)
    stripe_customer_id = Column(String)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow)

class Payment(Base):
    """Payment model"""
    __tablename__ = "payments"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, index=True)
    subscription_id = Column(Integer, index=True)
    amount = Column(Float)
    currency = Column(String, default="usd")
    status = Column(String)
    stripe_payment_intent_id = Column(String)
    created_at = Column(DateTime, default=datetime.utcnow)

class Usage(Base):
    """Usage tracking model"""
    __tablename__ = "usage"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, index=True)
    feature = Column(String)
    usage_count = Column(Integer, default=0)
    limit = Column(Integer)
    reset_date = Column(DateTime)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow)

# Create tables
Base.metadata.create_all(bind=engine)

class SaaSSubscriptionManager:
    """SaaS subscription management system"""
    
    def __init__(self):
        self.plans = self._initialize_plans()
        self.db = SessionLocal()
    
    def _initialize_plans(self) -> Dict[str, SubscriptionPlan]:
        """Initialize subscription plans"""
        return {
            SubscriptionTier.FREE.value: SubscriptionPlan(
                tier=SubscriptionTier.FREE,
                name="Free Plan",
                description="Basic features for individual users",
                price_monthly=0.0,
                price_yearly=0.0,
                features=[
                    "5 predictions per month",
                    "Basic patient management",
                    "Email support",
                    "Standard API access"
                ],
                limits={
                    "predictions_per_month": 5,
                    "patients": 10,
                    "api_calls_per_day": 100,
                    "storage_gb": 1
                },
                stripe_price_id="price_free"
            ),
            SubscriptionTier.BASIC.value: SubscriptionPlan(
                tier=SubscriptionTier.BASIC,
                name="Basic Plan",
                description="Essential features for small practices",
                price_monthly=29.99,
                price_yearly=299.99,
                features=[
                    "100 predictions per month",
                    "Advanced patient management",
                    "Priority email support",
                    "Enhanced API access",
                    "Basic analytics"
                ],
                limits={
                    "predictions_per_month": 100,
                    "patients": 100,
                    "api_calls_per_day": 1000,
                    "storage_gb": 10
                },
                stripe_price_id="price_basic_monthly"
            ),
            SubscriptionTier.PROFESSIONAL.value: SubscriptionPlan(
                tier=SubscriptionTier.PROFESSIONAL,
                name="Professional Plan",
                description="Advanced features for growing practices",
                price_monthly=99.99,
                price_yearly=999.99,
                features=[
                    "Unlimited predictions",
                    "Advanced analytics",
                    "Phone support",
                    "Custom integrations",
                    "Team management",
                    "Advanced security features"
                ],
                limits={
                    "predictions_per_month": -1,  # Unlimited
                    "patients": 1000,
                    "api_calls_per_day": 10000,
                    "storage_gb": 100
                },
                stripe_price_id="price_professional_monthly"
            ),
            SubscriptionTier.ENTERPRISE.value: SubscriptionPlan(
                tier=SubscriptionTier.ENTERPRISE,
                name="Enterprise Plan",
                description="Custom solutions for large organizations",
                price_monthly=299.99,
                price_yearly=2999.99,
                features=[
                    "Everything in Professional",
                    "Custom AI models",
                    "Dedicated support",
                    "On-premise deployment",
                    "Custom integrations",
                    "SLA guarantees",
                    "Advanced compliance"
                ],
                limits={
                    "predictions_per_month": -1,  # Unlimited
                    "patients": -1,  # Unlimited
                    "api_calls_per_day": -1,  # Unlimited
                    "storage_gb": -1  # Unlimited
                },
                stripe_price_id="price_enterprise_monthly"
            )
        }
    
    def create_user(self, email: str, password: str, name: str, organization: str = None) -> Dict[str, Any]:
        """Create new user with free subscription"""
        try:
            # Check if user exists
            existing_user = self.db.query(User).filter(User.email == email).first()
            if existing_user:
                return {"success": False, "error": "User already exists"}
            
            # Create user
            password_hash = pwd_context.hash(password)
            user = User(
                email=email,
                password_hash=password_hash,
                name=name,
                organization=organization
            )
            self.db.add(user)
            self.db.commit()
            self.db.refresh(user)
            
            # Create free subscription
            free_plan = self.plans[SubscriptionTier.FREE.value]
            subscription = Subscription(
                user_id=user.id,
                tier=free_plan.tier.value,
                status="active",
                current_period_start=datetime.utcnow(),
                current_period_end=datetime.utcnow() + timedelta(days=30)
            )
            self.db.add(subscription)
            self.db.commit()
            
            return {
                "success": True,
                "user_id": user.id,
                "subscription": {
                    "tier": free_plan.tier.value,
                    "status": "active",
                    "features": free_plan.features,
                    "limits": free_plan.limits
                }
            }
            
        except Exception as e:
            self.db.rollback()
            logger.error(f"Error creating user: {e}")
            return {"success": False, "error": str(e)}
    
    def authenticate_user(self, email: str, password: str) -> Dict[str, Any]:
        """Authenticate user and return subscription info"""
        try:
            user = self.db.query(User).filter(User.email == email).first()
            if not user or not pwd_context.verify(password, user.password_hash):
                return {"success": False, "error": "Invalid credentials"}
            
            # Get current subscription
            subscription = self.db.query(Subscription).filter(
                Subscription.user_id == user.id,
                Subscription.status == "active"
            ).first()
            
            if not subscription:
                return {"success": False, "error": "No active subscription"}
            
            plan = self.plans[subscription.tier]
            
            return {
                "success": True,
                "user": {
                    "id": user.id,
                    "email": user.email,
                    "name": user.name,
                    "organization": user.organization,
                    "role": user.role
                },
                "subscription": {
                    "tier": subscription.tier,
                    "status": subscription.status,
                    "current_period_end": subscription.current_period_end.isoformat(),
                    "features": plan.features,
                    "limits": plan.limits
                }
            }
            
        except Exception as e:
            logger.error(f"Error authenticating user: {e}")
            return {"success": False, "error": str(e)}
    
    def create_subscription(self, user_id: int, tier: str, payment_method_id: str) -> Dict[str, Any]:
        """Create paid subscription"""
        try:
            user = self.db.query(User).filter(User.id == user_id).first()
            if not user:
                return {"success": False, "error": "User not found"}
            
            plan = self.plans.get(tier)
            if not plan:
                return {"success": False, "error": "Invalid plan"}
            
            # Create Stripe customer if not exists
            if not user.stripe_customer_id:
                customer = stripe.Customer.create(
                    email=user.email,
                    name=user.name,
                    payment_method=payment_method_id
                )
                user.stripe_customer_id = customer.id
                self.db.commit()
            
            # Create Stripe subscription
            stripe_subscription = stripe.Subscription.create(
                customer=user.stripe_customer_id,
                items=[{"price": plan.stripe_price_id}],
                payment_behavior='default_incomplete',
                expand=['latest_invoice.payment_intent']
            )
            
            # Create local subscription
            subscription = Subscription(
                user_id=user_id,
                tier=tier,
                status="active",
                current_period_start=datetime.fromtimestamp(stripe_subscription.current_period_start),
                current_period_end=datetime.fromtimestamp(stripe_subscription.current_period_end),
                stripe_subscription_id=stripe_subscription.id,
                stripe_customer_id=user.stripe_customer_id
            )
            self.db.add(subscription)
            self.db.commit()
            
            return {
                "success": True,
                "subscription_id": subscription.id,
                "stripe_subscription_id": stripe_subscription.id,
                "client_secret": stripe_subscription.latest_invoice.payment_intent.client_secret
            }
            
        except Exception as e:
            self.db.rollback()
            logger.error(f"Error creating subscription: {e}")
            return {"success": False, "error": str(e)}
    
    def check_usage_limit(self, user_id: int, feature: str) -> Dict[str, Any]:
        """Check if user has exceeded usage limits"""
        try:
            user = self.db.query(User).filter(User.id == user_id).first()
            if not user:
                return {"success": False, "error": "User not found"}
            
            subscription = self.db.query(Subscription).filter(
                Subscription.user_id == user_id,
                Subscription.status == "active"
            ).first()
            
            if not subscription:
                return {"success": False, "error": "No active subscription"}
            
            plan = self.plans[subscription.tier]
            limit = plan.limits.get(feature, 0)
            
            # Unlimited
            if limit == -1:
                return {"success": True, "allowed": True, "remaining": -1}
            
            # Get current usage
            usage = self.db.query(Usage).filter(
                Usage.user_id == user_id,
                Usage.feature == feature
            ).first()
            
            if not usage:
                usage = Usage(
                    user_id=user_id,
                    feature=feature,
                    usage_count=0,
                    limit=limit,
                    reset_date=datetime.utcnow() + timedelta(days=30)
                )
                self.db.add(usage)
                self.db.commit()
            
            remaining = max(0, limit - usage.usage_count)
            allowed = remaining > 0
            
            return {
                "success": True,
                "allowed": allowed,
                "remaining": remaining,
                "limit": limit,
                "used": usage.usage_count
            }
            
        except Exception as e:
            logger.error(f"Error checking usage limit: {e}")
            return {"success": False, "error": str(e)}
    
    def increment_usage(self, user_id: int, feature: str, count: int = 1) -> bool:
        """Increment usage counter"""
        try:
            usage = self.db.query(Usage).filter(
                Usage.user_id == user_id,
                Usage.feature == feature
            ).first()
            
            if usage:
                usage.usage_count += count
                usage.updated_at = datetime.utcnow()
            else:
                usage = Usage(
                    user_id=user_id,
                    feature=feature,
                    usage_count=count,
                    limit=0,
                    reset_date=datetime.utcnow() + timedelta(days=30)
                )
                self.db.add(usage)
            
            self.db.commit()
            return True
            
        except Exception as e:
            self.db.rollback()
            logger.error(f"Error incrementing usage: {e}")
            return False
    
    def get_subscription_plans(self) -> Dict[str, Any]:
        """Get all subscription plans"""
        return {
            "success": True,
            "plans": {
                tier: {
                    "name": plan.name,
                    "description": plan.description,
                    "price_monthly": plan.price_monthly,
                    "price_yearly": plan.price_yearly,
                    "features": plan.features,
                    "limits": plan.limits
                }
                for tier, plan in self.plans.items()
            }
        }
    
    def cancel_subscription(self, user_id: int) -> Dict[str, Any]:
        """Cancel subscription at period end"""
        try:
            subscription = self.db.query(Subscription).filter(
                Subscription.user_id == user_id,
                Subscription.status == "active"
            ).first()
            
            if not subscription:
                return {"success": False, "error": "No active subscription"}
            
            # Cancel in Stripe
            if subscription.stripe_subscription_id:
                stripe.Subscription.modify(
                    subscription.stripe_subscription_id,
                    cancel_at_period_end=True
                )
            
            # Update local subscription
            subscription.cancel_at_period_end = True
            subscription.updated_at = datetime.utcnow()
            self.db.commit()
            
            return {"success": True, "message": "Subscription will be cancelled at period end"}
            
        except Exception as e:
            self.db.rollback()
            logger.error(f"Error cancelling subscription: {e}")
            return {"success": False, "error": str(e)}

class SaaSSubscriptionAPI:
    """Flask API for SaaS subscription management"""
    
    def __init__(self):
        self.app = Flask(__name__)
        CORS(self.app)
        self.manager = SaaSSubscriptionManager()
        self._setup_routes()
    
    def _setup_routes(self):
        """Setup API routes"""
        
        @self.app.route('/api/saas/register', methods=['POST'])
        def register():
            """Register new user"""
            data = request.get_json()
            result = self.manager.create_user(
                email=data.get('email'),
                password=data.get('password'),
                name=data.get('name'),
                organization=data.get('organization')
            )
            return jsonify(result)
        
        @self.app.route('/api/saas/login', methods=['POST'])
        def login():
            """Login user"""
            data = request.get_json()
            result = self.manager.authenticate_user(
                email=data.get('email'),
                password=data.get('password')
            )
            return jsonify(result)
        
        @self.app.route('/api/saas/plans', methods=['GET'])
        def get_plans():
            """Get subscription plans"""
            result = self.manager.get_subscription_plans()
            return jsonify(result)
        
        @self.app.route('/api/saas/subscribe', methods=['POST'])
        def subscribe():
            """Create subscription"""
            data = request.get_json()
            result = self.manager.create_subscription(
                user_id=data.get('user_id'),
                tier=data.get('tier'),
                payment_method_id=data.get('payment_method_id')
            )
            return jsonify(result)
        
        @self.app.route('/api/saas/usage/<feature>', methods=['GET'])
        def check_usage(feature):
            """Check usage limits"""
            user_id = request.args.get('user_id', type=int)
            result = self.manager.check_usage_limit(user_id, feature)
            return jsonify(result)
        
        @self.app.route('/api/saas/usage/<feature>', methods=['POST'])
        def increment_usage(feature):
            """Increment usage"""
            data = request.get_json()
            success = self.manager.increment_usage(
                user_id=data.get('user_id'),
                feature=feature,
                count=data.get('count', 1)
            )
            return jsonify({"success": success})
        
        @self.app.route('/api/saas/cancel', methods=['POST'])
        def cancel_subscription():
            """Cancel subscription"""
            data = request.get_json()
            result = self.manager.cancel_subscription(data.get('user_id'))
            return jsonify(result)
        
        @self.app.route('/api/saas/dashboard')
        def dashboard():
            """Subscription dashboard"""
            return render_template('saas_dashboard.html')
    
    def run(self, host='0.0.0.0', port=8082, debug=False):
        """Run the SaaS API server"""
        print(f"💳 SaaS Subscription System running at: http://{host}:{port}")
        print(f"📊 Dashboard: http://{host}:{port}/api/saas/dashboard")
        self.app.run(host=host, port=port, debug=debug)

def main():
    """Main entry point"""
    saas_api = SaaSSubscriptionAPI()
    saas_api.run()

if __name__ == "__main__":
    main() 