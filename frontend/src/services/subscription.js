/**
 * خدمات الاشتراكات للـ Frontend
 * /frontend/src/services/subscription.js
 */

import axios from 'axios';

const API_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000';

// إعداد axios مع JWT token
const getAuthHeader = () => {
  const token = localStorage.getItem('token');
  return token ? { Authorization: `Bearer ${token}` } : {};
};

// ============= خطط الاشتراك =============

export const getPlans = async () => {
  const response = await axios.get(`${API_URL}/api/subscriptions/plans`);
  return response.data;
};

export const getPlan = async (planId) => {
  const response = await axios.get(`${API_URL}/api/subscriptions/plans/${planId}`);
  return response.data;
};

// ============= الاشتراكات =============

export const createSubscription = async (data) => {
  const response = await axios.post(
    `${API_URL}/api/subscriptions/subscribe`,
    data,
    { headers: getAuthHeader() }
  );
  return response.data;
};

export const getMySubscription = async () => {
  const response = await axios.get(
    `${API_URL}/api/subscriptions/my-subscription`,
    { headers: getAuthHeader() }
  );
  return response.data;
};

export const getUsage = async () => {
  const response = await axios.get(
    `${API_URL}/api/subscriptions/usage`,
    { headers: getAuthHeader() }
  );
  return response.data;
};

export const cancelSubscription = async () => {
  const response = await axios.post(
    `${API_URL}/api/subscriptions/cancel`,
    {},
    { headers: getAuthHeader() }
  );
  return response.data;
};

export const upgradeSubscription = async (newPlanId) => {
  const response = await axios.post(
    `${API_URL}/api/subscriptions/upgrade`,
    { new_plan_id: newPlanId },
    { headers: getAuthHeader() }
  );
  return response.data;
};

// ============= الدفع =============

export const createPaymentIntent = async (data) => {
  const response = await axios.post(
    `${API_URL}/api/payments/create-payment-intent`,
    data,
    { headers: getAuthHeader() }
  );
  return response.data;
};

export const confirmPayment = async (data) => {
  const response = await axios.post(
    `${API_URL}/api/payments/confirm-payment`,
    data,
    { headers: getAuthHeader() }
  );
  return response.data;
};

export const getPayments = async () => {
  const response = await axios.get(
    `${API_URL}/api/subscriptions/payments`,
    { headers: getAuthHeader() }
  );
  return response.data;
};

export const getStripeConfig = async () => {
  const response = await axios.get(`${API_URL}/api/payments/config`);
  return response.data;
};

// ============= التحقق من الحدود =============

export const checkLimits = async (feature) => {
  const response = await axios.post(
    `${API_URL}/api/subscriptions/check-limits`,
    { feature },
    { headers: getAuthHeader() }
  );
  return response.data;
};

// ============= Interceptor للتحقق من الاشتراك =============

export const setupSubscriptionInterceptor = () => {
  axios.interceptors.response.use(
    (response) => response,
    (error) => {
      if (error.response?.status === 403) {
        const detail = error.response.data?.detail || '';
        
        if (detail.includes('subscription')) {
          // إعادة توجيه إلى صفحة الاشتراكات
          window.location.href = '/subscription/plans';
        }
      }
      return Promise.reject(error);
    }
  );
};

export default {
  getPlans,
  getPlan,
  createSubscription,
  getMySubscription,
  getUsage,
  cancelSubscription,
  upgradeSubscription,
  createPaymentIntent,
  confirmPayment,
  getPayments,
  getStripeConfig,
  checkLimits,
  setupSubscriptionInterceptor
};
