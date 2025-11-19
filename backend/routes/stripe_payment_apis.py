"""
Stripe Payment Integration APIs
"""

from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import Optional
import stripe
import os
from datetime import datetime

# إعداد Stripe
stripe.api_key = os.getenv("STRIPE_SECRET_KEY", "sk_test_...")
STRIPE_WEBHOOK_SECRET = os.getenv("STRIPE_WEBHOOK_SECRET", "whsec_...")

router = APIRouter(prefix="/api/payments", tags=["Payments"])

# ============= Pydantic Models =============

class CreatePaymentIntentRequest(BaseModel):
    plan_id: int
    billing_cycle: str = "monthly"  # monthly, yearly

class CreatePaymentIntentResponse(BaseModel):
    client_secret: str
    payment_intent_id: str
    amount: float
    currency: str

class ConfirmPaymentRequest(BaseModel):
    payment_intent_id: str
    subscription_id: int

# ============= Endpoints =============

@router.post("/create-payment-intent", response_model=CreatePaymentIntentResponse)
async def create_payment_intent(
    request: CreatePaymentIntentRequest,
    current_user = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """إنشاء Payment Intent لـ Stripe"""
    
    # الحصول على الخطة
    plan = db.query(SubscriptionPlan).filter(SubscriptionPlan.id == request.plan_id).first()
    if not plan:
        raise HTTPException(status_code=404, detail="Plan not found")
    
    # حساب المبلغ
    if request.billing_cycle == "yearly":
        amount = plan.price_yearly or (plan.price_monthly * 12)
    else:
        amount = plan.price_monthly
    
    # تحويل إلى cents (Stripe يستخدم أصغر وحدة عملة)
    amount_cents = int(amount * 100)
    
    try:
        # إنشاء أو الحصول على Stripe Customer
        stripe_customer_id = None
        if hasattr(current_user, 'stripe_customer_id') and current_user.stripe_customer_id:
            stripe_customer_id = current_user.stripe_customer_id
        else:
            customer = stripe.Customer.create(
                email=current_user.email,
                name=current_user.name,
                metadata={
                    "user_id": current_user.id
                }
            )
            stripe_customer_id = customer.id
            
            # حفظ في قاعدة البيانات
            current_user.stripe_customer_id = stripe_customer_id
            db.commit()
        
        # إنشاء Payment Intent
        payment_intent = stripe.PaymentIntent.create(
            amount=amount_cents,
            currency="usd",
            customer=stripe_customer_id,
            metadata={
                "user_id": current_user.id,
                "plan_id": plan.id,
                "billing_cycle": request.billing_cycle
            },
            description=f"MANO Subscription - {plan.name} ({request.billing_cycle})"
        )
        
        # حفظ سجل الدفع
        payment = Payment(
            user_id=current_user.id,
            amount=amount,
            currency="USD",
            status=PaymentStatus.PENDING,
            stripe_payment_intent_id=payment_intent.id,
            description=f"{plan.name} subscription ({request.billing_cycle})"
        )
        db.add(payment)
        db.commit()
        
        return CreatePaymentIntentResponse(
            client_secret=payment_intent.client_secret,
            payment_intent_id=payment_intent.id,
            amount=amount,
            currency="USD"
        )
        
    except stripe.error.StripeError as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.post("/confirm-payment")
async def confirm_payment(
    request: ConfirmPaymentRequest,
    current_user = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """تأكيد الدفع وتفعيل الاشتراك"""
    
    try:
        # التحقق من Payment Intent
        payment_intent = stripe.PaymentIntent.retrieve(request.payment_intent_id)
        
        if payment_intent.status != "succeeded":
            raise HTTPException(status_code=400, detail="Payment not completed")
        
        # تحديث سجل الدفع
        payment = db.query(Payment).filter(
            Payment.stripe_payment_intent_id == request.payment_intent_id
        ).first()
        
        if not payment:
            raise HTTPException(status_code=404, detail="Payment record not found")
        
        payment.status = PaymentStatus.COMPLETED
        payment.paid_at = datetime.utcnow()
        payment.stripe_charge_id = payment_intent.charges.data[0].id if payment_intent.charges.data else None
        payment.receipt_url = payment_intent.charges.data[0].receipt_url if payment_intent.charges.data else None
        payment.subscription_id = request.subscription_id
        
        db.commit()
        
        # تفعيل الاشتراك
        subscription = db.query(UserSubscription).filter(
            UserSubscription.id == request.subscription_id
        ).first()
        
        if subscription:
            subscription.status = SubscriptionStatus.ACTIVE
            db.commit()
        
        return {
            "success": True,
            "message": "Payment confirmed and subscription activated",
            "receipt_url": payment.receipt_url
        }
        
    except stripe.error.StripeError as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.post("/create-subscription")
async def create_stripe_subscription(
    plan_id: int,
    payment_method_id: str,
    billing_cycle: str = "monthly",
    current_user = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """إنشاء اشتراك متكرر في Stripe"""
    
    plan = db.query(SubscriptionPlan).filter(SubscriptionPlan.id == plan_id).first()
    if not plan:
        raise HTTPException(status_code=404, detail="Plan not found")
    
    try:
        # الحصول على أو إنشاء Customer
        stripe_customer_id = None
        if hasattr(current_user, 'stripe_customer_id') and current_user.stripe_customer_id:
            stripe_customer_id = current_user.stripe_customer_id
        else:
            customer = stripe.Customer.create(
                email=current_user.email,
                name=current_user.name,
                payment_method=payment_method_id,
                invoice_settings={
                    "default_payment_method": payment_method_id
                }
            )
            stripe_customer_id = customer.id
            current_user.stripe_customer_id = stripe_customer_id
            db.commit()
        
        # إنشاء Price في Stripe (إذا لم يكن موجوداً)
        if billing_cycle == "yearly":
            amount = plan.price_yearly or (plan.price_monthly * 12)
            interval = "year"
        else:
            amount = plan.price_monthly
            interval = "month"
        
        price = stripe.Price.create(
            unit_amount=int(amount * 100),
            currency="usd",
            recurring={"interval": interval},
            product_data={
                "name": f"MANO {plan.name} Plan"
            }
        )
        
        # إنشاء Subscription
        stripe_subscription = stripe.Subscription.create(
            customer=stripe_customer_id,
            items=[{"price": price.id}],
            metadata={
                "user_id": current_user.id,
                "plan_id": plan.id
            }
        )
        
        # حفظ في قاعدة البيانات
        from datetime import timedelta
        start_date = datetime.utcnow()
        end_date = start_date + timedelta(days=365 if billing_cycle == "yearly" else 30)
        
        subscription = UserSubscription(
            user_id=current_user.id,
            plan_id=plan.id,
            status=SubscriptionStatus.ACTIVE,
            start_date=start_date,
            end_date=end_date,
            billing_cycle=billing_cycle,
            auto_renew=True,
            stripe_subscription_id=stripe_subscription.id,
            stripe_customer_id=stripe_customer_id
        )
        
        db.add(subscription)
        db.commit()
        db.refresh(subscription)
        
        return {
            "success": True,
            "subscription_id": subscription.id,
            "stripe_subscription_id": stripe_subscription.id
        }
        
    except stripe.error.StripeError as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.post("/cancel-stripe-subscription")
async def cancel_stripe_subscription(
    current_user = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """إلغاء الاشتراك المتكرر في Stripe"""
    
    subscription = db.query(UserSubscription).filter(
        UserSubscription.user_id == current_user.id,
        UserSubscription.status == SubscriptionStatus.ACTIVE
    ).first()
    
    if not subscription:
        raise HTTPException(status_code=404, detail="No active subscription")
    
    if not subscription.stripe_subscription_id:
        raise HTTPException(status_code=400, detail="No Stripe subscription found")
    
    try:
        # إلغاء في Stripe
        stripe.Subscription.delete(subscription.stripe_subscription_id)
        
        # تحديث في قاعدة البيانات
        subscription.status = SubscriptionStatus.CANCELLED
        subscription.cancelled_at = datetime.utcnow()
        subscription.auto_renew = False
        
        db.commit()
        
        return {"success": True, "message": "Subscription cancelled"}
        
    except stripe.error.StripeError as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.post("/webhook")
async def stripe_webhook(request: Request, db: Session = Depends(get_db)):
    """معالجة Stripe Webhooks"""
    
    payload = await request.body()
    sig_header = request.headers.get("stripe-signature")
    
    try:
        event = stripe.Webhook.construct_event(
            payload, sig_header, STRIPE_WEBHOOK_SECRET
        )
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid payload")
    except stripe.error.SignatureVerificationError:
        raise HTTPException(status_code=400, detail="Invalid signature")
    
    # معالجة الأحداث
    if event.type == "payment_intent.succeeded":
        payment_intent = event.data.object
        
        # تحديث سجل الدفع
        payment = db.query(Payment).filter(
            Payment.stripe_payment_intent_id == payment_intent.id
        ).first()
        
        if payment:
            payment.status = PaymentStatus.COMPLETED
            payment.paid_at = datetime.utcnow()
            db.commit()
    
    elif event.type == "payment_intent.payment_failed":
        payment_intent = event.data.object
        
        payment = db.query(Payment).filter(
            Payment.stripe_payment_intent_id == payment_intent.id
        ).first()
        
        if payment:
            payment.status = PaymentStatus.FAILED
            db.commit()
    
    elif event.type == "customer.subscription.deleted":
        subscription = event.data.object
        
        db_subscription = db.query(UserSubscription).filter(
            UserSubscription.stripe_subscription_id == subscription.id
        ).first()
        
        if db_subscription:
            db_subscription.status = SubscriptionStatus.CANCELLED
            db_subscription.cancelled_at = datetime.utcnow()
            db.commit()
    
    elif event.type == "invoice.payment_succeeded":
        invoice = event.data.object
        
        # تجديد الاشتراك
        if invoice.subscription:
            db_subscription = db.query(UserSubscription).filter(
                UserSubscription.stripe_subscription_id == invoice.subscription
            ).first()
            
            if db_subscription:
                # تمديد تاريخ الانتهاء
                from datetime import timedelta
                if db_subscription.billing_cycle == "yearly":
                    db_subscription.end_date = db_subscription.end_date + timedelta(days=365)
                else:
                    db_subscription.end_date = db_subscription.end_date + timedelta(days=30)
                
                db.commit()
    
    return {"success": True}

@router.get("/config")
async def get_stripe_config():
    """الحصول على Stripe Publishable Key"""
    return {
        "publishable_key": os.getenv("STRIPE_PUBLISHABLE_KEY", "pk_test_...")
    }

print("✅ تم إنشاء Stripe Payment APIs بنجاح!")
print(f"📡 عدد Endpoints: 7")
