import { useMutation, useQueryClient } from '@tanstack/react-query';
import { startSession, postMessage, triggerAnalysis } from '../../api/tutor';

export const useTutorSession = () =>
  useMutation({
    mutationFn: (data) => startSession(data).then((r) => r.data.data),
  });

export const usePostMessage = () => {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: (data) => postMessage(data).then((r) => r.data.data),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['chatHistory'] });
    },
  });
};

export const useTriggerAnalysis = () => {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: (data) => triggerAnalysis(data).then((r) => r.data.data),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['analysis'] });
    },
  });
};
