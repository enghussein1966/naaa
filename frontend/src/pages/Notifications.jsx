import React, { useState, useEffect } from 'react';
import { getNotifications, markAsRead } from '../services/api';
import LoadingSpinner from '../components/LoadingSpinner';

const Notifications = () => {
  const [notifications, setNotifications] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadNotifications();
  }, []);

  const loadNotifications = async () => {
    try {
      const data = await getNotifications();
      setNotifications(data);
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  const handleMarkAsRead = async (notificationId) => {
    try {
      await markAsRead(notificationId);
      loadNotifications();
    } catch (err) {
      console.error(err);
    }
  };

  if (loading) return <LoadingSpinner />;

  return (
    <div className="notifications-page">
      <h1>الإشعارات</h1>
      
      <div className="notifications-list">
        {notifications.map(notif => (
          <div key={notif.id} className={`notification-item ${!notif.is_read ? 'unread' : ''}`}>
            <div className="notification-icon">
              {notif.type === 'success' && '✅'}
              {notif.type === 'warning' && '⚠️'}
              {notif.type === 'error' && '❌'}
              {notif.type === 'info' && 'ℹ️'}
            </div>
            <div className="notification-content">
              <h3>{notif.title}</h3>
              <p>{notif.message}</p>
              <span className="notification-time">
                {new Date(notif.created_at).toLocaleString('ar')}
              </span>
            </div>
            {!notif.is_read && (
              <button onClick={() => handleMarkAsRead(notif.id)} className="mark-read-btn">
                تم القراءة
              </button>
            )}
          </div>
        ))}
      </div>
    </div>
  );
};

export default Notifications;
