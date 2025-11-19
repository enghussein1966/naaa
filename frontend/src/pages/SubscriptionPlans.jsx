import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { getPlans } from '../services/subscription';
import LoadingSpinner from '../components/LoadingSpinner';
import './SubscriptionPlans.css';

const SubscriptionPlans = () => {
  const [plans, setPlans] = useState([]);
  const [loading, setLoading] = useState(true);
  const [billingCycle, setBillingCycle] = useState('monthly');
  const navigate = useNavigate();

  useEffect(() => {
    loadPlans();
  }, []);

  const loadPlans = async () => {
    try {
      const data = await getPlans();
      setPlans(data);
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  const handleSelectPlan = (planId) => {
    navigate(`/checkout/${planId}?billing=${billingCycle}`);
  };

  const getPrice = (plan) => {
    return billingCycle === 'yearly' ? plan.price_yearly : plan.price_monthly;
  };

  if (loading) return <LoadingSpinner />;

  return (
    <div className="subscription-plans-page">
      <div className="plans-header">
        <h1>اختر خطة الاشتراك المناسبة</h1>
        <p>جميع الخطط تشمل تحديثات مجانية ودعم فني</p>
        
        <div className="billing-toggle">
          <button
            className={billingCycle === 'monthly' ? 'active' : ''}
            onClick={() => setBillingCycle('monthly')}
          >
            شهري
          </button>
          <button
            className={billingCycle === 'yearly' ? 'active' : ''}
            onClick={() => setBillingCycle('yearly')}
          >
            سنوي <span className="discount-badge">وفر شهرين</span>
          </button>
        </div>
      </div>

      <div className="plans-grid">
        {plans.map(plan => (
          <div key={plan.id} className={`plan-card ${plan.tier.toLowerCase()}`}>
            <div className="plan-header">
              <h2>{plan.name}</h2>
              <div className="plan-price">
                <span className="currency">$</span>
                <span className="amount">{getPrice(plan)}</span>
                <span className="period">/{billingCycle === 'yearly' ? 'سنة' : 'شهر'}</span>
              </div>
            </div>

            <div className="plan-features">
              <h3>الميزات:</h3>
              <ul>
                <li>
                  ✓ {plan.max_analyses_per_month === -1 ? 'غير محدود' : plan.max_analyses_per_month} تحليل شهرياً
                </li>
                <li>✓ {plan.max_storage_gb} GB مساحة تخزين</li>
                <li>
                  ✓ {plan.max_training_jobs === -1 ? 'غير محدود' : plan.max_training_jobs} وظيفة تدريب
                </li>
                <li>
                  ✓ {plan.max_models === -1 ? 'غير محدود' : plan.max_models} نموذج AI
                </li>
                {plan.priority_support && <li>✓ دعم فني ذو أولوية</li>}
                {plan.api_access && <li>✓ وصول API</li>}
                {plan.custom_models && <li>✓ نماذج مخصصة</li>}
              </ul>

              <div className="supported-analyses">
                <h4>التحاليل المدعومة:</h4>
                <div className="analysis-tags">
                  {plan.features.includes('all') ? (
                    <span className="tag">جميع التحاليل</span>
                  ) : (
                    plan.features.map((feature, idx) => (
                      <span key={idx} className="tag">{feature}</span>
                    ))
                  )}
                </div>
              </div>
            </div>

            <button
              className="select-plan-btn"
              onClick={() => handleSelectPlan(plan.id)}
            >
              اختر هذه الخطة
            </button>
          </div>
        ))}
      </div>

      <div className="plans-footer">
        <p>جميع الأسعار بالدولار الأمريكي. يمكن الإلغاء في أي وقت.</p>
      </div>
    </div>
  );
};

export default SubscriptionPlans;
