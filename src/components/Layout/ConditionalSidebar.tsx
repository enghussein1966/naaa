import React from 'react';
import { useLocation } from 'react-router-dom';
import { useLocalAuth } from '@/hooks/useLocalAuth';
import AppSidebar from './AppSidebar';

const ConditionalSidebar: React.FC = () => {
  const { user, loading } = useLocalAuth();
  const location = useLocation();

  // قائمة بالمسارات التي لا يجب أن يظهر فيها الشريط الجانبي
  const publicRoutes = ['/auth', '/local-login'];

  if (loading) {
    return null; // لا تعرض شيئًا أثناء التحقق من المصادقة
  }

  if (!user || publicRoutes.includes(location.pathname)) {
    return null; // لا تعرض الشريط الجانبي إذا لم يتم تسجيل الدخول أو كان المسار عامًا
  }

  return <AppSidebar />;
};

export default ConditionalSidebar;
