import React, { useState, useEffect } from 'react';
import { useParams, useSearchParams, useNavigate } from 'react-router-dom';
import { loadStripe } from '@stripe/stripe-js';
import { Elements, CardElement, useStripe, useElements } from '@stripe/react-stripe-js';
import { getPlan, createPaymentIntent, confirmPayment, createSubscription } from '../services/subscription';
import LoadingSpinner from '../components/LoadingSpinner';
import './Checkout.css';

const stripePromise = loadStripe(process.env.REACT_APP_STRIPE_PUBLISHABLE_KEY);

const CheckoutForm = ({ plan, billingCycle }) => {
  const stripe = useStripe();
  const elements = useElements();
  const navigate = useNavigate();
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  const handleSubmit = async (e) => {
    e.preventDefault();
    
    if (!stripe || !elements) return;

    setLoading(true);
    setError('');

    try {
      // إنشاء Payment Intent
      const { client_secret, payment_intent_id } = await createPaymentIntent({
        plan_id: plan.id,
        billing_cycle: billingCycle
      });

      // تأكيد الدفع
      const { error: stripeError, paymentIntent } = await stripe.confirmCardPayment(
        client_secret,
        {
          payment_method: {
            card: elements.getElement(CardElement)
          }
        }
      );

      if (stripeError) {
        setError(stripeError.message);
        return;
      }

      if (paymentIntent.status === 'succeeded') {
        // إنشاء الاشتراك
        const subscription = await createSubscription({
          plan_id: plan.id,
          billing_cycle: billingCycle
        });

        // تأكيد الدفع في Backend
        await confirmPayment({
          payment_intent_id: payment_intent_id,
          subscription_id: subscription.id
        });

        navigate('/subscription/success');
      }
    } catch (err) {
      setError(err.message || 'فشل إتمام الدفع');
    } finally {
      setLoading(false);
    }
  };

  const amount = billingCycle === 'yearly' ? plan.price_yearly : plan.price_monthly;

  return (
    <form onSubmit={handleSubmit} className="checkout-form">
      <div className="order-summary">
        <h3>ملخص الطلب</h3>
        <div className="summary-item">
          <span>الخطة:</span>
          <span>{plan.name}</span>
        </div>
        <div className="summary-item">
          <span>الفترة:</span>
          <span>{billingCycle === 'yearly' ? 'سنوي' : 'شهري'}</span>
        </div>
        <div className="summary-item total">
          <span>المجموع:</span>
          <span>${amount}</span>
        </div>
      </div>

      <div className="payment-details">
        <h3>معلومات الدفع</h3>
        <div className="card-element-container">
          <CardElement
            options={{
              style: {
                base: {
                  fontSize: '16px',
                  color: '#424770',
                  '::placeholder': {
                    color: '#aab7c4',
                  },
                },
                invalid: {
                  color: '#9e2146',
                },
              },
            }}
          />
        </div>
      </div>

      {error && <div className="error-message">{error}</div>}

      <button type="submit" disabled={!stripe || loading} className="pay-button">
        {loading ? 'جاري المعالجة...' : `ادفع $${amount}`}
      </button>

      <div className="secure-notice">
        🔒 الدفع آمن ومشفر بواسطة Stripe
      </div>
    </form>
  );
};

const Checkout = () => {
  const { planId } = useParams();
  const [searchParams] = useSearchParams();
  const billingCycle = searchParams.get('billing') || 'monthly';
  const [plan, setPlan] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadPlan();
  }, [planId]);

  const loadPlan = async () => {
    try {
      const data = await getPlan(planId);
      setPlan(data);
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  if (loading) return <LoadingSpinner />;
  if (!plan) return <div>الخطة غير موجودة</div>;

  return (
    <div className="checkout-page">
      <h1>إتمام الاشتراك</h1>
      <Elements stripe={stripePromise}>
        <CheckoutForm plan={plan} billingCycle={billingCycle} />
      </Elements>
    </div>
  );
};

export default Checkout;
