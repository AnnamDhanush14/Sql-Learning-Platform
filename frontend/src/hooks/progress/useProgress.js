import { useQuery } from '@tanstack/react-query';
import client from '../../api/client';

export const useProgress = () =>
  useQuery({
    queryKey: ['progress'],
    queryFn: () => client.get('/progress/summary/').then((r) => r.data.data),
    staleTime: 60 * 1000,
  });
