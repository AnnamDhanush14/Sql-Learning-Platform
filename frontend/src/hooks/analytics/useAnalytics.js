import { useQuery } from '@tanstack/react-query';
import client from '../../api/client';

export const useAnalyticsDashboard = () =>
  useQuery({
    queryKey: ['analytics'],
    queryFn: () => client.get('/analytics/dashboard/').then((r) => r.data.data),
    staleTime: 5 * 60 * 1000,
  });
