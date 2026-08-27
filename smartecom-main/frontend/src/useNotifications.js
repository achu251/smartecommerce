import { useState, useEffect, useCallback } from 'react';
import { api } from './api';

export function useNotifications(user, token) {
  const [notifications, setNotifications] = useState([]);
  const [unreadCount, setUnreadCount] = useState(0);

  const fetchNotifications = useCallback(async () => {
    if (!token) return;
    try {
      const response = await fetch('http://127.0.0.1:8000/notifications', {
        headers: {
          'Authorization': `Bearer ${token}`
        }
      });
      if (response.ok) {
        const data = await response.json();
        setNotifications(data);
        setUnreadCount(data.filter(n => n.read_status === 'unread').length);
      }
    } catch (error) {
      console.error("Failed to fetch notifications:", error);
    }
  }, [token]);

  useEffect(() => {
    if (user && token) {
      fetchNotifications();
      
      const ws = new WebSocket(`ws://127.0.0.1:8000/notifications/ws/${user.id}`);
      
      ws.onmessage = (event) => {
        const newNotification = JSON.parse(event.data);
        setNotifications(prev => [newNotification, ...prev]);
        setUnreadCount(prev => prev + 1);
        
        // Use browser notification if permitted
        if (Notification.permission === "granted") {
          new Notification(newNotification.type, { body: newNotification.message });
        } else if (Notification.permission !== "denied") {
          Notification.requestPermission().then(permission => {
            if (permission === "granted") {
              new Notification(newNotification.type, { body: newNotification.message });
            }
          });
        }
      };

      return () => {
        ws.close();
      };
    }
  }, [user, token, fetchNotifications]);

  const markAsRead = async () => {
    if (!token) return;
    try {
      await fetch('http://127.0.0.1:8000/notifications/read', {
        method: 'POST',
        headers: {
          'Authorization': `Bearer ${token}`
        }
      });
      setNotifications(prev => prev.map(n => ({ ...n, read_status: 'read' })));
      setUnreadCount(0);
    } catch (error) {
      console.error("Failed to mark notifications as read:", error);
    }
  };

  return { notifications, unreadCount, markAsRead };
}
