import { useQuery } from '@tanstack/react-query';
import client from '../../api/client';

export const useLeaderboard = (slug = 'global') =>
  useQuery({
    queryKey: ['leaderboard', slug],
    queryFn: () => client.get(`/leaderboards/${slug}/`).then((r) => r.data.data),
    staleTime: 2 * 60 * 1000,
  });
