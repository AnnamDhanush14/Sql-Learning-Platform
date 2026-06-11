import { useQuery } from '@tanstack/react-query';
import client from '../../api/client';

export const useTodayChallenge = () =>
  useQuery({
    queryKey: ['challenges'],
    queryFn: () => client.get('/challenges/today/').then((r) => r.data.data),
    staleTime: 5 * 60 * 1000,
    refetchOnWindowFocus: true,
  });
