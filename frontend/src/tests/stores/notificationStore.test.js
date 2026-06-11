/**
 * Unit tests for useNotificationStore
 */
import { describe, it, expect, beforeEach } from 'vitest';
import { act } from '@testing-library/react';
import { useNotificationStore } from '../../store/notificationStore';

beforeEach(() => {
  useNotificationStore.getState().resetStore();
});

describe('useNotificationStore', () => {
  describe('initial state', () => {
    it('starts with empty notifications and zero unread count', () => {
      const { notifications, unreadCount } = useNotificationStore.getState();
      expect(notifications).toEqual([]);
      expect(unreadCount).toBe(0);
    });
  });

  describe('setNotifications', () => {
    it('stores notification list and syncs unread count', () => {
      const mockNotifications = [
        { id: 1, title: 'XP Earned', is_read: false },
        { id: 2, title: 'Badge Unlocked', is_read: true },
        { id: 3, title: 'Level Done', is_read: false },
      ];
      act(() => {
        useNotificationStore.getState().setNotifications(mockNotifications, 2);
      });
      const { notifications, unreadCount } = useNotificationStore.getState();
      expect(notifications).toHaveLength(3);
      expect(unreadCount).toBe(2);
    });
  });

  describe('setUnreadCount', () => {
    it('updates the unread badge count independently', () => {
      act(() => {
        useNotificationStore.getState().setUnreadCount(5);
      });
      expect(useNotificationStore.getState().unreadCount).toBe(5);
    });
  });

  describe('markRead', () => {
    it('marks a specific notification as read and decrements unread count', () => {
      const mockNotifications = [
        { id: 1, is_read: false },
        { id: 2, is_read: false },
      ];
      act(() => {
        useNotificationStore.getState().setNotifications(mockNotifications, 2);
        useNotificationStore.getState().markRead(1);
      });
      const { notifications, unreadCount } = useNotificationStore.getState();
      expect(notifications.find((n) => n.id === 1).is_read).toBe(true);
      expect(notifications.find((n) => n.id === 2).is_read).toBe(false);
      expect(unreadCount).toBe(1);
    });

    it('does not go below 0 unread count', () => {
      act(() => {
        useNotificationStore.getState().setUnreadCount(0);
        useNotificationStore.getState().markRead(99);
      });
      expect(useNotificationStore.getState().unreadCount).toBe(0);
    });
  });

  describe('markAllRead', () => {
    it('marks all notifications as read and resets unread count to 0', () => {
      const mockNotifications = [
        { id: 1, is_read: false },
        { id: 2, is_read: false },
        { id: 3, is_read: true },
      ];
      act(() => {
        useNotificationStore.getState().setNotifications(mockNotifications, 2);
        useNotificationStore.getState().markAllRead();
      });
      const { notifications, unreadCount } = useNotificationStore.getState();
      expect(notifications.every((n) => n.is_read)).toBe(true);
      expect(unreadCount).toBe(0);
    });
  });
});
