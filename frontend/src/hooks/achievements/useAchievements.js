import { useQuery } from '@tanstack/react-query';
import client from '../../api/client';

export const useAchievements = () =>
  useQuery({
    queryKey: ['achievements'],
    queryFn: () => client.get('/achievements/').then((r) => r.data.data),
    staleTime: 5 * 60 * 1000,
  });

export const useBadges = () =>
  useQuery({
    queryKey: ['badges'],
    queryFn: () => client.get('/achievements/badges/').then((r) => r.data.data),
    staleTime: 5 * 60 * 1000,
  });
