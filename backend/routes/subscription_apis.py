"""
Backend APIs للاشتراكات والدفع
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime, timedelta
from pydantic import BaseModel
import json

router = APIRouter(prefix="/api/subscriptions", tags=["Subscriptions"])

# ============= Pydantic Models =============

class SubscriptionPlanResponse(BaseModel):
    id: int
    name: str
    tier: str
    price_monthly: float
    price_yearly: Optional[float]
    max_analyses_per_month: int
    max_storage_gb: int
    max_training_jobs: int
    max_models: int
    features: List[str]
    priority_support: bool
    api_access: bool
    custom_models: bool
    
    class Config:
        orm_mode = True

class CreateSubscriptionRequest(BaseModel):
    plan_id: int
    billing_cycle: str = "monthly"  # monthly, yearly
    payment_method_id: Optional[str] = None  # Stripe payment method

class SubscriptionResponse(BaseModel):
    id: int
    user_id: int
    plan: SubscriptionPlanResponse
    status: str
    start_date: datetime
    end_date: datetime
    billing_cycle: str
    auto_renew: bool
    
    class Config:
        orm_mode = True

class UsageResponse(BaseModel):
    month: str
    analyses_count: int
    analyses_limit: int
    storage_used_gb: float
    storage_limit_gb: int
    training_jobs_count: int
    training_jobs_limit: int
    models_count: int
    models_limit: int
    
class PaymentResponse(BaseModel):
    id: int
    amount: float
    currency: str
    status: str
    paid_at: Optional[datetime]
    receipt_url: Optional[str]
    
    class Config:
        orm_mode = True

# ============= Endpoints =============

@router.get("/plans", response_model=List[SubscriptionPlanResponse])
async def get_subscription_plans(db: Session = Depends(get_db)):
    """الحصول على جميع خطط الاشتراك المتاحة"""
    plans = db.query(SubscriptionPlan).filter(SubscriptionPlan.is_active == True).all()
    
    # تحويل features من JSON string إلى list
    for plan in plans:
        if plan.features:
            plan.features = json.loads(plan.features)
        else:
            plan.features = []
    
    return plans

@router.get("/plans/{plan_id}", response_model=SubscriptionPlanResponse)
async def get_subscription_plan(plan_id: int, db: Session = Depends(get_db)):
    """الحصول على تفاصيل خطة اشتراك محددة"""
    plan = db.query(SubscriptionPlan).filter(SubscriptionPlan.id == plan_id).first()
    if not plan:
        raise HTTPException(status_code=404, detail="Plan not found")
    
    if plan.features:
        plan.features = json.loads(plan.features)
    else:
        plan.features = []
    
    return plan

@router.post("/subscribe", response_model=SubscriptionResponse)
async def create_subscription(
    request: CreateSubscriptionRequest,
    current_user = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """إنشاء اشتراك جديد"""
    
    # التحقق من وجود اشتراك نشط
    existing = db.query(UserSubscription).filter(
        UserSubscription.user_id == current_user.id,
        UserSubscription.status == SubscriptionStatus.ACTIVE
    ).first()
    
    if existing:
        raise HTTPException(
            status_code=400,
            detail="You already have an active subscription"
        )
    
    # الحصول على الخطة
    plan = db.query(SubscriptionPlan).filter(SubscriptionPlan.id == request.plan_id).first()
    if not plan:
        raise HTTPException(status_code=404, detail="Plan not found")
    
    # حساب تاريخ الانتهاء
    start_date = datetime.utcnow()
    if request.billing_cycle == "yearly":
        end_date = start_date + timedelta(days=365)
        amount = plan.price_yearly or (plan.price_monthly * 12)
    else:
        end_date = start_date + timedelta(days=30)
        amount = plan.price_monthly
    
    # إنشاء الاشتراك
    subscription = UserSubscription(
        user_id=current_user.id,
        plan_id=plan.id,
        status=SubscriptionStatus.ACTIVE,
        start_date=start_date,
        end_date=end_date,
        billing_cycle=request.billing_cycle,
        auto_renew=True
    )
    
    db.add(subscription)
    db.commit()
    db.refresh(subscription)
    
    # إنشاء سجل الدفع
    payment = Payment(
        user_id=current_user.id,
        subscription_id=subscription.id,
        amount=amount,
        currency="USD",
        status=PaymentStatus.PENDING
    )
    
    db.add(payment)
    db.commit()
    
    # إنشاء سجل التغيير
    history = SubscriptionHistory(
        user_id=current_user.id,
        subscription_id=subscription.id,
        action="created",
        new_plan_id=plan.id
    )
    db.add(history)
    db.commit()
    
    return subscription

@router.get("/my-subscription", response_model=SubscriptionResponse)
async def get_my_subscription(
    current_user = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """الحصول على اشتراك المستخدم الحالي"""
    subscription = db.query(UserSubscription).filter(
        UserSubscription.user_id == current_user.id,
        UserSubscription.status == SubscriptionStatus.ACTIVE
    ).first()
    
    if not subscription:
        raise HTTPException(status_code=404, detail="No active subscription found")
    
    return subscription

@router.get("/usage", response_model=UsageResponse)
async def get_usage(
    current_user = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """الحصول على استخدام المستخدم الحالي"""
    
    # الحصول على الاشتراك النشط
    subscription = db.query(UserSubscription).filter(
        UserSubscription.user_id == current_user.id,
        UserSubscription.status == SubscriptionStatus.ACTIVE
    ).first()
    
    if not subscription:
        raise HTTPException(status_code=404, detail="No active subscription")
    
    # الحصول على الاستخدام الحالي
    current_month = datetime.utcnow().strftime("%Y-%m")
    usage = db.query(UsageTracking).filter(
        UsageTracking.user_id == current_user.id,
        UsageTracking.subscription_id == subscription.id,
        UsageTracking.month == current_month
    ).first()
    
    if not usage:
        # إنشاء سجل استخدام جديد
        usage = UsageTracking(
            user_id=current_user.id,
            subscription_id=subscription.id,
            month=current_month,
            analyses_count=0,
            storage_used_gb=0.0,
            training_jobs_count=0,
            models_count=0,
            api_calls_count=0
        )
        db.add(usage)
        db.commit()
        db.refresh(usage)
    
    plan = subscription.plan
    
    return UsageResponse(
        month=current_month,
        analyses_count=usage.analyses_count,
        analyses_limit=plan.max_analyses_per_month,
        storage_used_gb=usage.storage_used_gb,
        storage_limit_gb=plan.max_storage_gb,
        training_jobs_count=usage.training_jobs_count,
        training_jobs_limit=plan.max_training_jobs,
        models_count=usage.models_count,
        models_limit=plan.max_models
    )

@router.post("/cancel")
async def cancel_subscription(
    current_user = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """إلغاء الاشتراك"""
    subscription = db.query(UserSubscription).filter(
        UserSubscription.user_id == current_user.id,
        UserSubscription.status == SubscriptionStatus.ACTIVE
    ).first()
    
    if not subscription:
        raise HTTPException(status_code=404, detail="No active subscription")
    
    subscription.status = SubscriptionStatus.CANCELLED
    subscription.cancelled_at = datetime.utcnow()
    subscription.auto_renew = False
    
    db.commit()
    
    # إنشاء سجل التغيير
    history = SubscriptionHistory(
        user_id=current_user.id,
        subscription_id=subscription.id,
        action="cancelled",
        old_plan_id=subscription.plan_id
    )
    db.add(history)
    db.commit()
    
    return {"message": "Subscription cancelled successfully"}

@router.post("/upgrade")
async def upgrade_subscription(
    new_plan_id: int,
    current_user = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """ترقية الاشتراك"""
    subscription = db.query(UserSubscription).filter(
        UserSubscription.user_id == current_user.id,
        UserSubscription.status == SubscriptionStatus.ACTIVE
    ).first()
    
    if not subscription:
        raise HTTPException(status_code=404, detail="No active subscription")
    
    new_plan = db.query(SubscriptionPlan).filter(SubscriptionPlan.id == new_plan_id).first()
    if not new_plan:
        raise HTTPException(status_code=404, detail="Plan not found")
    
    old_plan_id = subscription.plan_id
    subscription.plan_id = new_plan_id
    
    db.commit()
    
    # إنشاء سجل التغيير
    history = SubscriptionHistory(
        user_id=current_user.id,
        subscription_id=subscription.id,
        action="upgraded",
        old_plan_id=old_plan_id,
        new_plan_id=new_plan_id
    )
    db.add(history)
    db.commit()
    
    return {"message": "Subscription upgraded successfully"}

@router.get("/payments", response_model=List[PaymentResponse])
async def get_payments(
    current_user = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """الحصول على سجل الدفعات"""
    payments = db.query(Payment).filter(
        Payment.user_id == current_user.id
    ).order_by(Payment.created_at.desc()).all()
    
    return payments

@router.get("/history")
async def get_subscription_history(
    current_user = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """الحصول على سجل تغييرات الاشتراك"""
    history = db.query(SubscriptionHistory).filter(
        SubscriptionHistory.user_id == current_user.id
    ).order_by(SubscriptionHistory.created_at.desc()).all()
    
    return history

@router.post("/check-limits")
async def check_limits(
    feature: str,  # "analysis", "training", "storage", "model"
    current_user = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """التحقق من الحدود قبل تنفيذ عملية"""
    
    subscription = db.query(UserSubscription).filter(
        UserSubscription.user_id == current_user.id,
        UserSubscription.status == SubscriptionStatus.ACTIVE
    ).first()
    
    if not subscription:
        raise HTTPException(
            status_code=403,
            detail="No active subscription. Please subscribe to continue."
        )
    
    # التحقق من انتهاء الصلاحية
    if subscription.end_date < datetime.utcnow():
        subscription.status = SubscriptionStatus.EXPIRED
        db.commit()
        raise HTTPException(
            status_code=403,
            detail="Subscription expired. Please renew."
        )
    
    plan = subscription.plan
    current_month = datetime.utcnow().strftime("%Y-%m")
    
    usage = db.query(UsageTracking).filter(
        UsageTracking.user_id == current_user.id,
        UsageTracking.subscription_id == subscription.id,
        UsageTracking.month == current_month
    ).first()
    
    if not usage:
        usage = UsageTracking(
            user_id=current_user.id,
            subscription_id=subscription.id,
            month=current_month
        )
        db.add(usage)
        db.commit()
        db.refresh(usage)
    
    # التحقق من الحدود
    if feature == "analysis":
        if plan.max_analyses_per_month != -1:  # -1 = unlimited
            if usage.analyses_count >= plan.max_analyses_per_month:
                raise HTTPException(
                    status_code=403,
                    detail=f"Monthly analysis limit reached ({plan.max_analyses_per_month})"
                )
        usage.analyses_count += 1
        
    elif feature == "training":
        if plan.max_training_jobs != -1:
            if usage.training_jobs_count >= plan.max_training_jobs:
                raise HTTPException(
                    status_code=403,
                    detail=f"Monthly training jobs limit reached ({plan.max_training_jobs})"
                )
        usage.training_jobs_count += 1
        
    elif feature == "model":
        if plan.max_models != -1:
            if usage.models_count >= plan.max_models:
                raise HTTPException(
                    status_code=403,
                    detail=f"Models limit reached ({plan.max_models})"
                )
        usage.models_count += 1
    
    db.commit()
    
    return {
        "allowed": True,
        "remaining": {
            "analyses": plan.max_analyses_per_month - usage.analyses_count if plan.max_analyses_per_month != -1 else -1,
            "training_jobs": plan.max_training_jobs - usage.training_jobs_count if plan.max_training_jobs != -1 else -1,
            "models": plan.max_models - usage.models_count if plan.max_models != -1 else -1
        }
    }

# ============= Middleware للتحقق من الاشتراك =============

async def require_subscription(
    current_user = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Middleware للتحقق من وجود اشتراك نشط"""
    subscription = db.query(UserSubscription).filter(
        UserSubscription.user_id == current_user.id,
        UserSubscription.status == SubscriptionStatus.ACTIVE
    ).first()
    
    if not subscription:
        raise HTTPException(
            status_code=403,
            detail="Active subscription required"
        )
    
    if subscription.end_date < datetime.utcnow():
        subscription.status = SubscriptionStatus.EXPIRED
        db.commit()
        raise HTTPException(
            status_code=403,
            detail="Subscription expired"
        )
    
    return subscription

print("✅ تم إنشاء Subscription APIs بنجاح!")
print(f"📡 عدد Endpoints: 12")
