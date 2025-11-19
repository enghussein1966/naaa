import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { getMySubscription, getUsage, cancelSubscription } from '../services/subscription';
import LoadingSpinner from '../components/LoadingSpinner';
import ProgressBar from '../components/ProgressBar';
import './MySubscription.css';

const MySubscription = () => {
  const [subscription, setSubscription] = useState(null);
  const [usage, setUsage] = useState(null);
  const [loading, setLoading] = useState(true);
  const navigate = useNavigate();

  useEffect(() => {
    loadData();
  }, []);

  const loadData = async () => {
    try {
      const [subData, usageData] = await Promise.all([
        getMySubscription(),
        getUsage()
      ]);
      setSubscription(subData);
      setUsage(usageData);
    } catch (err) {
      if (err.response?.status === 404) {
        navigate('/subscription/plans');
      }
    } finally {
      setLoading(false);
    }
  };

  const handleCancel = async () => {
    if (!window.confirm('هل أنت متأكد من إلغاء الاشتراك؟')) return;
    
    try {
      await cancelSubscription();
      alert('تم إلغاء الاشتراك بنجاح');
      loadData();
    } catch (err) {
      alert('فشل إلغاء الاشتراك');
    }
  };

  const handleUpgrade = () => {
    navigate('/subscription/plans');
  };

  if (loading) return <LoadingSpinner />;
  if (!subscription) return null;

  const getUsagePercentage = (used, limit) => {
    if (limit === -1) return 0;
    return (used / limit) * 100;
  };

  return (
    <div className="my-subscription-page">
      <h1>اشتراكي</h1>

      <div className="subscription-card">
        <div className="subscription-header">
          <div>
            <h2>{subscription.plan.name}</h2>
            <p className="subscription-status">{subscription.status}</p>
          </div>
          <div className="subscription-price">
            <span className="amount">${subscription.plan.price_monthly}</span>
            <span className="period">/شهر</span>
          </div>
        </div>

        <div className="subscription-dates">
          <div>
            <strong>تاريخ البدء:</strong>
            {new Date(subscription.start_date).toLocaleDateString('ar')}
          </div>
          <div>
            <strong>تاريخ التجديد:</strong>
            {new Date(subscription.end_date).toLocaleDateString('ar')}
          </div>
        </div>

        <div className="subscription-actions">
          <button onClick={handleUpgrade} className="btn-primary">
            ترقية الخطة
          </button>
          <button onClick={handleCancel} className="btn-danger">
            إلغاء الاشتراك
          </button>
        </div>
      </div>

      {usage && (
        <div className="usage-card">
          <h2>الاستخدام الشهري</h2>
          <p className="usage-month">{usage.month}</p>

          <div className="usage-item">
            <div className="usage-header">
              <span>التحاليل</span>
              <span>
                {usage.analyses_count} / {usage.analyses_limit === -1 ? '∞' : usage.analyses_limit}
              </span>
            </div>
            {usage.analyses_limit !== -1 && (
              <ProgressBar
                progress={getUsagePercentage(usage.analyses_count, usage.analyses_limit)}
              />
            )}
          </div>

          <div className="usage-item">
            <div className="usage-header">
              <span>التخزين</span>
              <span>
                {usage.storage_used_gb.toFixed(2)} / {usage.storage_limit_gb} GB
              </span>
            </div>
            <ProgressBar
              progress={getUsagePercentage(usage.storage_used_gb, usage.storage_limit_gb)}
            />
          </div>

          <div className="usage-item">
            <div className="usage-header">
              <span>وظائف التدريب</span>
              <span>
                {usage.training_jobs_count} / {usage.training_jobs_limit === -1 ? '∞' : usage.training_jobs_limit}
              </span>
            </div>
            {usage.training_jobs_limit !== -1 && (
              <ProgressBar
                progress={getUsagePercentage(usage.training_jobs_count, usage.training_jobs_limit)}
              />
            )}
          </div>

          <div className="usage-item">
            <div className="usage-header">
              <span>النماذج</span>
              <span>
                {usage.models_count} / {usage.models_limit === -1 ? '∞' : usage.models_limit}
              </span>
            </div>
            {usage.models_limit !== -1 && (
              <ProgressBar
                progress={getUsagePercentage(usage.models_count, usage.models_limit)}
              />
            )}
          </div>
        </div>
      )}
    </div>
  );
};

export default MySubscription;
