import { useQuery } from '@tanstack/react-query';
import { getLevels, getArcs, getLevelDetail } from '../../api/levels';

export const useLevels = (params) =>
  useQuery({
    queryKey: ['levels', params],
    queryFn: () => getLevels(params).then((r) => r.data.data),
    staleTime: 5 * 60 * 1000,
  });

export const useArcs = () =>
  useQuery({
    queryKey: ['arcs'],
    queryFn: () => getArcs().then((r) => r.data.data),
    staleTime: 10 * 60 * 1000,
  });

export const useLevelDetail = (levelId) =>
  useQuery({
    queryKey: ['level', levelId],
    queryFn: () => getLevelDetail(levelId).then((r) => r.data.data),
    enabled: !!levelId,
    staleTime: 2 * 60 * 1000,
  });
