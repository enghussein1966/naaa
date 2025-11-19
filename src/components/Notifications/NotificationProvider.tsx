
import React, { createContext, useContext } from 'react';
import { useNotifications } from '@/hooks/useNotifications';

interface NotificationContextType {
  addNotification: (title: string, message: string, options?: any) => string;
  showSuccess: (title: string, message: string, options?: any) => string;
  showError: (title: string, message: string, options?: any) => string;
  showWarning: (title: string, message: string, options?: any) => string;
  showInfo: (title: string, message: string, options?: any) => string;
}

const NotificationContext = createContext<NotificationContextType | undefined>(undefined);

export const NotificationProvider: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const { addNotification, showSuccess, showError, showWarning, showInfo } = useNotifications();

  const value = {
    addNotification,
    showSuccess,
    showError,
    showWarning,
    showInfo,
  };

  return (
    <NotificationContext.Provider value={value}>
      {children}
    </NotificationContext.Provider>
  );
};

export const useNotificationContext = () => {
  const context = useContext(NotificationContext);
  if (context === undefined) {
    throw new Error('useNotificationContext must be used within a NotificationProvider');
  }
  return context;
};
