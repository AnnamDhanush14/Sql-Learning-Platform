import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { getProfile, updateProfile } from '../../api/profiles';
import { useProfileStore } from '../../store/profileStore';

export const useProfile = () =>
  useQuery({
    queryKey: ['profile'],
    queryFn: async () => {
      const res = await getProfile();
      const data = res.data.data;
      useProfileStore.getState().setProfile(data);
      return data;
    },
    staleTime: 5 * 60 * 1000,
  });

export const useUpdateProfile = () => {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: (data) => updateProfile(data).then((r) => r.data.data),
    onSuccess: (data) => {
      useProfileStore.getState().setProfile(data);
      queryClient.invalidateQueries({ queryKey: ['profile'] });
    },
  });
};

export const useUnlockHint = () => {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: ({ levelId, ...data }) =>
      import('../../api/levels').then((m) =>
        m.unlockHint(levelId, data).then((r) => r.data.data)
      ),
    onSuccess: (_, { levelId }) => {
      queryClient.invalidateQueries({ queryKey: ['level', levelId] });
      queryClient.invalidateQueries({ queryKey: ['wallet'] });
    },
  });
};
