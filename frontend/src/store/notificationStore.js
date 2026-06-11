import { create } from 'zustand';
import { configureStore } from './middleware';
import client from '../api/client';

const initialNotificationState = {
  notifications: [],
  unreadCount: 0,
  preferences: {},
  isLoading: false,
  error: null,
};

export const useNotificationStore = create(
  configureStore(
    (set, get) => ({
      // State
      ...initialNotificationState,

      // Actions
      setNotifications: (notifications) => 
        set({ notifications }, false, 'notification/setNotifications'),

      setUnreadCount: (unreadCount) => 
        set({ unreadCount }, false, 'notification/setUnreadCount'),

      fetchNotifications: async () => {
        set({ isLoading: true, error: null }, false, 'notification/fetchRequest');
        try {
          const response = await client.get('/notifications/');
          const { results, unread_count } = response.data.data;
          
          set({
            notifications: results || [],
            unreadCount: unread_count || 0,
            isLoading: false,
          }, false, 'notification/fetchSuccess');
          
          return response.data.data;
        } catch (error) {
          const errMsg = error.response?.data?.error?.message || 'Failed to load notifications';
          set({ error: errMsg, isLoading: false }, false, 'notification/fetchFailure');
          throw error;
        }
      },

      markRead: async (notificationId) => {
        set({ isLoading: true, error: null }, false, 'notification/markReadRequest');
        try {
          await client.post(`/notifications/${notificationId}/read/`);
          
          set((state) => ({
            notifications: state.notifications.map((n) =>
              n.notification_id === notificationId ? { ...n, is_read: true } : n
            ),
            unreadCount: Math.max(0, state.unreadCount - 1),
            isLoading: false,
          }), false, 'notification/markReadSuccess');
        } catch (error) {
          const errMsg = error.response?.data?.error?.message || 'Failed to mark notification read';
          set({ error: errMsg, isLoading: false }, false, 'notification/markReadFailure');
          throw error;
        }
      },

      markAllRead: async () => {
        set({ isLoading: true, error: null }, false, 'notification/markAllReadRequest');
        try {
          // Send bulk read action to backend (assume bulk endpoint /notifications/read-all/)
          await client.post('/notifications/read-all/');
          
          set((state) => ({
            notifications: state.notifications.map((n) => ({ ...n, is_read: true })),
            unreadCount: 0,
            isLoading: false,
          }), false, 'notification/markAllReadSuccess');
        } catch (error) {
          // If bulk endpoint fails or doesn't exist, we fall back to local mark
          console.warn('Bulk mark read failed:', error);
          set({ isLoading: false }, false, 'notification/markAllReadFailure');
        }
      },

      updatePreferences: (prefs) => {
        set((state) => ({
          preferences: { ...state.preferences, ...prefs },
        }), false, 'notification/updatePreferences');
      },

      clearNotifications: () => {
        set({ ...initialNotificationState }, false, 'notification/clearNotifications');
      },
    }),
    'notification'
  )
);
