import { create } from 'zustand';
import { configureStore } from './middleware';
import * as profilesAPI from '../api/profiles';

const initialProfileState = {
  profile: null,
  isLoading: false,
  error: null,
};

export const useProfileStore = create(
  configureStore(
    (set) => ({
      // State
      ...initialProfileState,

      // Actions
      setProfile: (profile) => 
        set({ profile }, false, 'profile/setProfile'),

      clearProfile: () => 
        set({ ...initialProfileState }, false, 'profile/clearProfile'),

      fetchProfile: async () => {
        set({ isLoading: true, error: null }, false, 'profile/fetchRequest');
        try {
          const response = await profilesAPI.getProfile();
          const profileData = response.data.data;
          
          set({ profile: profileData, isLoading: false }, false, 'profile/fetchSuccess');
          return profileData;
        } catch (error) {
          const errMsg = error.response?.data?.error?.message || 'Failed to load profile';
          set({ error: errMsg, isLoading: false }, false, 'profile/fetchFailure');
          throw error;
        }
      },

      updateProfile: async (profileUpdate) => {
        set({ isLoading: true, error: null }, false, 'profile/updateRequest');
        try {
          const response = await profilesAPI.updateProfile(profileUpdate);
          const updatedProfile = response.data.data;
          
          set({ profile: updatedProfile, isLoading: false }, false, 'profile/updateSuccess');
          return updatedProfile;
        } catch (error) {
          const errMsg = error.response?.data?.error?.message || 'Failed to update profile';
          set({ error: errMsg, isLoading: false }, false, 'profile/updateFailure');
          throw error;
        }
      },
    }),
    'profile'
  )
);
