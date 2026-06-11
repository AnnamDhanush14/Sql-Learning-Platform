import { useQuery } from '@tanstack/react-query';
import client from '../../api/client';

export const useWallet = () =>
  useQuery({
    queryKey: ['wallet'],
    queryFn: () => client.get('/gamification/coins/history/').then((r) => r.data.data),
    staleTime: 30 * 1000,
  });

export const useXPHistory = () =>
  useQuery({
    queryKey: ['xpHistory'],
    queryFn: () => client.get('/gamification/xp/history/').then((r) => r.data.data),
    staleTime: 30 * 1000,
  });
