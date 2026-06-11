import { useMutation, useQueryClient } from '@tanstack/react-query';
import { executeQuery, submitSolution } from '../../api/sandbox';

export const useExecuteQuery = () =>
  useMutation({
    mutationFn: (data) => executeQuery(data).then((r) => r.data.data),
  });

export const useSubmitSolution = () => {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: (data) => submitSolution(data).then((r) => r.data.data),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['progress'] });
      queryClient.invalidateQueries({ queryKey: ['wallet'] });
      queryClient.invalidateQueries({ queryKey: ['achievements'] });
    },
  });
};
