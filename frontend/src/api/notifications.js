import client from './client';

export const getNotifications = () => client.get('/notifications/');
export const markNotificationRead = (notificationId) => client.post(`/notifications/${notificationId}/read/`);
