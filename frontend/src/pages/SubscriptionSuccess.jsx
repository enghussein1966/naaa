import React from 'react';
import { useNavigate } from 'react-router-dom';
import './SubscriptionSuccess.css';

const SubscriptionSuccess = () => {
  const navigate = useNavigate();

  return (
    <div className="subscription-success-page">
      <div className="success-card">
        <div className="success-icon">✅</div>
        <h1>تم الاشتراك بنجاح!</h1>
        <p>شكراً لك على الاشتراك في MANO</p>
        <p>يمكنك الآن الوصول إلى جميع ميزات خطتك</p>
        
        <div className="success-actions">
          <button onClick={() => navigate('/dashboard')} className="btn-primary">
            الذهاب إلى لوحة التحكم
          </button>
          <button onClick={() => navigate('/subscription/my')} className="btn-secondary">
            عرض اشتراكي
          </button>
        </div>
      </div>
    </div>
  );
};

export default SubscriptionSuccess;
