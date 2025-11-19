
import { useState, useEffect, useCallback } from 'react';

export interface Notification {
  id: string;
  title: string;
  message: string;
  type: 'success' | 'error' | 'warning' | 'info';
  timestamp: Date;
  read: boolean;
  persistent?: boolean;
}

interface NotificationOptions {
  type?: 'success' | 'error' | 'warning' | 'info';
  persistent?: boolean;
  showBrowserNotification?: boolean;
}

export const useNotifications = () => {
  const [notifications, setNotifications] = useState<Notification[]>([]);

  const unreadCount = notifications.filter(n => !n.read).length;

  // طلب إذن الإشعارات من المتصفح
  const requestNotificationPermission = useCallback(async () => {
    if ('Notification' in window && Notification.permission === 'default') {
      const permission = await Notification.requestPermission();
      return permission === 'granted';
    }
    return Notification.permission === 'granted';
  }, []);

  // إرسال إشعار متصفح
  const sendBrowserNotification = useCallback((title: string, message: string, type: string) => {
    if ('Notification' in window && Notification.permission === 'granted') {
      const notification = new Notification(title, {
        body: message,
        icon: '/favicon.ico',
        badge: '/favicon.ico',
        tag: `notification-${Date.now()}`,
        dir: 'rtl',
        lang: 'ar',
      });

      // إغلاق الإشعار تلقائياً بعد 5 ثوان
      setTimeout(() => {
        notification.close();
      }, 5000);

      return notification;
    }
    return null;
  }, []);

  // إضافة إشعار جديد
  const addNotification = useCallback((
    title: string, 
    message: string, 
    options: NotificationOptions = {}
  ) => {
    const notification: Notification = {
      id: `notification-${Date.now()}-${Math.random().toString(36).substr(2, 9)}`,
      title,
      message,
      type: options.type || 'info',
      timestamp: new Date(),
      read: false,
      persistent: options.persistent || false,
    };

    setNotifications(prev => [notification, ...prev]);

    // إرسال إشعار متصفح إذا كان مطلوباً
    if (options.showBrowserNotification !== false) {
      sendBrowserNotification(title, message, notification.type);
    }

    // إزالة الإشعار تلقائياً بعد 10 ثوان إذا لم يكن دائماً
    if (!notification.persistent) {
      setTimeout(() => {
        setNotifications(prev => prev.filter(n => n.id !== notification.id));
      }, 10000);
    }

    return notification.id;
  }, [sendBrowserNotification]);

  // تحديد إشعار كمقروء
  const markAsRead = useCallback((id: string) => {
    setNotifications(prev => 
      prev.map(n => n.id === id ? { ...n, read: true } : n)
    );
  }, []);

  // تحديد جميع الإشعارات كمقروءة
  const markAllAsRead = useCallback(() => {
    setNotifications(prev => prev.map(n => ({ ...n, read: true })));
  }, []);

  // حذف إشعار
  const clearNotification = useCallback((id: string) => {
    setNotifications(prev => prev.filter(n => n.id !== id));
  }, []);

  // حذف جميع الإشعارات
  const clearAllNotifications = useCallback(() => {
    setNotifications([]);
  }, []);

  // إشعارات سريعة مع أنواع محددة
  const showSuccess = useCallback((title: string, message: string, options?: Omit<NotificationOptions, 'type'>) => {
    return addNotification(title, message, { ...options, type: 'success' });
  }, [addNotification]);

  const showError = useCallback((title: string, message: string, options?: Omit<NotificationOptions, 'type'>) => {
    return addNotification(title, message, { ...options, type: 'error' });
  }, [addNotification]);

  const showWarning = useCallback((title: string, message: string, options?: Omit<NotificationOptions, 'type'>) => {
    return addNotification(title, message, { ...options, type: 'warning' });
  }, [addNotification]);

  const showInfo = useCallback((title: string, message: string, options?: Omit<NotificationOptions, 'type'>) => {
    return addNotification(title, message, { ...options, type: 'info' });
  }, [addNotification]);

  // طلب إذن الإشعارات عند التحميل
  useEffect(() => {
    requestNotificationPermission();
  }, [requestNotificationPermission]);

  return {
    notifications,
    unreadCount,
    addNotification,
    markAsRead,
    markAllAsRead,
    clearNotification,
    clearAllNotifications,
    showSuccess,
    showError,
    showWarning,
    showInfo,
    requestNotificationPermission,
  };
};
