import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import client from '../../api/client';
import { useNotificationStore } from '../../store/notificationStore';

export const useNotifications = (params) =>
  useQuery({
    queryKey: ['notifications', params],
    queryFn: async () => {
      const res = await client.get('/notifications/', { params });
      const data = res.data.data;
      // Sync unread count to notification store
      useNotificationStore.getState().setUnreadCount(data.unread_count ?? 0);
      useNotificationStore.getState().setNotifications(data.results ?? []);
      return data;
    },
    staleTime: 30 * 1000,
    refetchInterval: 60 * 1000, // Poll every 60s
  });

export const useMarkRead = () => {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: (notificationId) => client.post(`/notifications/${notificationId}/read/`),
    onSuccess: (_, notificationId) => {
      useNotificationStore.getState().markReadLocally(notificationId);
      queryClient.invalidateQueries({ queryKey: ['notifications'] });
    },
  });
};

export const useMarkAllRead = () => {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: () => client.post('/notifications/read-all/'),
    onSuccess: () => {
      useNotificationStore.getState().setUnreadCount(0);
      queryClient.invalidateQueries({ queryKey: ['notifications'] });
    },
  });
};
