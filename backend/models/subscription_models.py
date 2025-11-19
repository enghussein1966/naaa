"""
نماذج قاعدة بيانات الاشتراكات والدفع
"""

from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime, ForeignKey, Text, Enum
from sqlalchemy.orm import relationship
from sqlalchemy.ext.declarative import declarative_base
from datetime import datetime
import enum

Base = declarative_base()

class SubscriptionTier(enum.Enum):
    """مستويات الاشتراك"""
    BASIC = "basic"
    PROFESSIONAL = "professional"
    ENTERPRISE = "enterprise"

class PaymentStatus(enum.Enum):
    """حالات الدفع"""
    PENDING = "pending"
    COMPLETED = "completed"
    FAILED = "failed"
    REFUNDED = "refunded"

class SubscriptionStatus(enum.Enum):
    """حالات الاشتراك"""
    ACTIVE = "active"
    CANCELLED = "cancelled"
    EXPIRED = "expired"
    TRIAL = "trial"

# ============= جدول خطط الاشتراك =============
class SubscriptionPlan(Base):
    """خطط الاشتراك المتاحة"""
    __tablename__ = 'subscription_plans'
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), unique=True, nullable=False)  # Basic, Professional, Enterprise
    tier = Column(Enum(SubscriptionTier), nullable=False)
    price_monthly = Column(Float, nullable=False)  # 50, 75, 100
    price_yearly = Column(Float, nullable=True)  # خصم سنوي
    
    # الحدود والميزات
    max_analyses_per_month = Column(Integer, default=0)  # عدد التحاليل الشهرية
    max_storage_gb = Column(Integer, default=5)  # مساحة التخزين
    max_training_jobs = Column(Integer, default=0)  # وظائف التدريب
    max_models = Column(Integer, default=0)  # عدد النماذج
    
    # الميزات المتاحة (JSON)
    features = Column(Text, nullable=True)  # JSON: ["xray", "mri", "ct", "ecg", ...]
    
    # الأولوية والدعم
    priority_support = Column(Boolean, default=False)
    api_access = Column(Boolean, default=False)
    custom_models = Column(Boolean, default=False)
    
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # العلاقات
    subscriptions = relationship("UserSubscription", back_populates="plan")

# ============= جدول اشتراكات المستخدمين =============
class UserSubscription(Base):
    """اشتراكات المستخدمين"""
    __tablename__ = 'user_subscriptions'
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey('users.id'), nullable=False)
    plan_id = Column(Integer, ForeignKey('subscription_plans.id'), nullable=False)
    
    status = Column(Enum(SubscriptionStatus), default=SubscriptionStatus.ACTIVE)
    
    # التواريخ
    start_date = Column(DateTime, default=datetime.utcnow)
    end_date = Column(DateTime, nullable=False)
    trial_end_date = Column(DateTime, nullable=True)
    cancelled_at = Column(DateTime, nullable=True)
    
    # الدفع
    billing_cycle = Column(String(20), default='monthly')  # monthly, yearly
    auto_renew = Column(Boolean, default=True)
    
    # Stripe
    stripe_subscription_id = Column(String(255), unique=True, nullable=True)
    stripe_customer_id = Column(String(255), nullable=True)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # العلاقات
    plan = relationship("SubscriptionPlan", back_populates="subscriptions")
    payments = relationship("Payment", back_populates="subscription")
    usage = relationship("UsageTracking", back_populates="subscription")

# ============= جدول الدفعات =============
class Payment(Base):
    """سجل الدفعات"""
    __tablename__ = 'payments'
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey('users.id'), nullable=False)
    subscription_id = Column(Integer, ForeignKey('user_subscriptions.id'), nullable=True)
    
    amount = Column(Float, nullable=False)
    currency = Column(String(3), default='USD')
    status = Column(Enum(PaymentStatus), default=PaymentStatus.PENDING)
    
    # Stripe
    stripe_payment_intent_id = Column(String(255), unique=True, nullable=True)
    stripe_charge_id = Column(String(255), nullable=True)
    
    # معلومات إضافية
    payment_method = Column(String(50), nullable=True)  # card, paypal, etc.
    description = Column(Text, nullable=True)
    receipt_url = Column(String(500), nullable=True)
    
    # التواريخ
    paid_at = Column(DateTime, nullable=True)
    refunded_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # العلاقات
    subscription = relationship("UserSubscription", back_populates="payments")

# ============= جدول تتبع الاستخدام =============
class UsageTracking(Base):
    """تتبع استخدام الميزات"""
    __tablename__ = 'usage_tracking'
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey('users.id'), nullable=False)
    subscription_id = Column(Integer, ForeignKey('user_subscriptions.id'), nullable=False)
    
    # العدادات الشهرية
    month = Column(String(7), nullable=False)  # YYYY-MM
    analyses_count = Column(Integer, default=0)
    storage_used_gb = Column(Float, default=0.0)
    training_jobs_count = Column(Integer, default=0)
    models_count = Column(Integer, default=0)
    api_calls_count = Column(Integer, default=0)
    
    # التفاصيل (JSON)
    analysis_breakdown = Column(Text, nullable=True)  # {"xray": 10, "mri": 5, ...}
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # العلاقات
    subscription = relationship("UserSubscription", back_populates="usage")

# ============= جدول الفواتير =============
class Invoice(Base):
    """الفواتير"""
    __tablename__ = 'invoices'
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey('users.id'), nullable=False)
    subscription_id = Column(Integer, ForeignKey('user_subscriptions.id'), nullable=True)
    payment_id = Column(Integer, ForeignKey('payments.id'), nullable=True)
    
    invoice_number = Column(String(50), unique=True, nullable=False)
    amount = Column(Float, nullable=False)
    currency = Column(String(3), default='USD')
    status = Column(String(20), default='draft')  # draft, paid, void
    
    # التواريخ
    issue_date = Column(DateTime, default=datetime.utcnow)
    due_date = Column(DateTime, nullable=False)
    paid_date = Column(DateTime, nullable=True)
    
    # Stripe
    stripe_invoice_id = Column(String(255), unique=True, nullable=True)
    invoice_pdf_url = Column(String(500), nullable=True)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

# ============= جدول كوبونات الخصم =============
class Coupon(Base):
    """كوبونات الخصم"""
    __tablename__ = 'coupons'
    
    id = Column(Integer, primary_key=True, index=True)
    code = Column(String(50), unique=True, nullable=False)
    
    # نوع الخصم
    discount_type = Column(String(20), nullable=False)  # percentage, fixed
    discount_value = Column(Float, nullable=False)
    
    # الصلاحية
    valid_from = Column(DateTime, default=datetime.utcnow)
    valid_until = Column(DateTime, nullable=True)
    max_uses = Column(Integer, nullable=True)
    uses_count = Column(Integer, default=0)
    
    # القيود
    min_purchase_amount = Column(Float, nullable=True)
    applicable_plans = Column(Text, nullable=True)  # JSON: ["basic", "professional"]
    
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

# ============= جدول استخدام الكوبونات =============
class CouponUsage(Base):
    """سجل استخدام الكوبونات"""
    __tablename__ = 'coupon_usage'
    
    id = Column(Integer, primary_key=True, index=True)
    coupon_id = Column(Integer, ForeignKey('coupons.id'), nullable=False)
    user_id = Column(Integer, ForeignKey('users.id'), nullable=False)
    payment_id = Column(Integer, ForeignKey('payments.id'), nullable=True)
    
    discount_amount = Column(Float, nullable=False)
    used_at = Column(DateTime, default=datetime.utcnow)

# ============= جدول سجل التغييرات =============
class SubscriptionHistory(Base):
    """سجل تغييرات الاشتراك"""
    __tablename__ = 'subscription_history'
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey('users.id'), nullable=False)
    subscription_id = Column(Integer, ForeignKey('user_subscriptions.id'), nullable=False)
    
    action = Column(String(50), nullable=False)  # created, upgraded, downgraded, cancelled, renewed
    old_plan_id = Column(Integer, nullable=True)
    new_plan_id = Column(Integer, nullable=True)
    
    details = Column(Text, nullable=True)  # JSON
    created_at = Column(DateTime, default=datetime.utcnow)


# ============= البيانات الأولية للخطط =============
INITIAL_PLANS = [
    {
        "name": "Basic",
        "tier": SubscriptionTier.BASIC,
        "price_monthly": 50.0,
        "price_yearly": 500.0,  # خصم 2 شهر
        "max_analyses_per_month": 100,
        "max_storage_gb": 10,
        "max_training_jobs": 5,
        "max_models": 3,
        "features": '["xray", "ecg", "lab_basic"]',
        "priority_support": False,
        "api_access": False,
        "custom_models": False
    },
    {
        "name": "Professional",
        "tier": SubscriptionTier.PROFESSIONAL,
        "price_monthly": 75.0,
        "price_yearly": 750.0,
        "max_analyses_per_month": 500,
        "max_storage_gb": 50,
        "max_training_jobs": 20,
        "max_models": 10,
        "features": '["xray", "mri", "ct", "ultrasound", "ecg", "eeg", "lab_full"]',
        "priority_support": True,
        "api_access": True,
        "custom_models": False
    },
    {
        "name": "Enterprise",
        "tier": SubscriptionTier.ENTERPRISE,
        "price_monthly": 100.0,
        "price_yearly": 1000.0,
        "max_analyses_per_month": -1,  # غير محدود
        "max_storage_gb": 200,
        "max_training_jobs": -1,
        "max_models": -1,
        "features": '["all"]',
        "priority_support": True,
        "api_access": True,
        "custom_models": True
    }
]

print("✅ تم تعريف نماذج قاعدة بيانات الاشتراكات بنجاح!")
print(f"📊 عدد الجداول: 9")
print(f"📋 الخطط المتاحة: {len(INITIAL_PLANS)}")
