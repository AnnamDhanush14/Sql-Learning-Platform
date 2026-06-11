import client from './client';
import { useAuthStore } from '../store/authStore';
import { ENDPOINTS } from './endpoints';

let isRefreshing = false;
let failedQueue = [];

const processQueue = (error, token = null) => {
  failedQueue.forEach((prom) => {
    if (error) {
      prom.reject(error);
    } else {
      prom.resolve(token);
    }
  });
  failedQueue = [];
};

export const setupInterceptors = () => {
  // Request Interceptor
  client.interceptors.request.use(
    (config) => {
      // Read access token dynamically from Zustand store to prevent circular dependencies
      const token = useAuthStore.getState().accessToken;
      if (token) {
        config.headers.Authorization = `Bearer ${token}`;
      }
      return config;
    },
    (error) => Promise.reject(error)
  );

  // Response Interceptor
  client.interceptors.response.use(
    (response) => response,
    async (error) => {
      const originalRequest = error.config;

      // 1. Defensive handling: Timeout Failures
      if (error.code === 'ECONNABORTED' || error.message?.includes('timeout')) {
        return Promise.reject({
          ...error,
          customError: {
            code: 'ERR_SANDBOX_TIMEOUT',
            message: 'Request timed out. Please check query performance or network connection.',
          },
        });
      }

      // 2. Defensive handling: Network Failures
      if (!error.response) {
        return Promise.reject({
          ...error,
          customError: {
            code: 'ERR_NETWORK_FAILURE',
            message: 'Network error. Please check your internet connection and try again.',
          },
        });
      }

      // 3. HttpOnly token silent refresh interception (on 401 Unauthorized)
      const isRefreshRequest = originalRequest.url === ENDPOINTS.auth.refresh;
      const isLoginRequest = originalRequest.url === ENDPOINTS.auth.login;

      if (error.response?.status === 401 && !isLoginRequest && !isRefreshRequest) {
        if (originalRequest._retry) {
          // If already retried and failed, reject request to prevent infinite loops
          return Promise.reject(error);
        }

        if (isRefreshing) {
          // Queue this request while token refresh is in flight
          return new Promise((resolve, reject) => {
            failedQueue.push({ resolve, reject });
          })
            .then((token) => {
              originalRequest.headers.Authorization = `Bearer ${token}`;
              return client(originalRequest);
            })
            .catch((err) => Promise.reject(err));
        }

        originalRequest._retry = true;
        isRefreshing = true;

        try {
          // Trigger the Django silent HttpOnly cookie refresh endpoint
          const response = await client.post(ENDPOINTS.auth.refresh);
          const { access_token } = response.data.data;

          // Update store accessToken
          useAuthStore.getState().setAccessToken(access_token);

          processQueue(null, access_token);
          isRefreshing = false;

          // Replay the original request with the new access token
          originalRequest.headers.Authorization = `Bearer ${access_token}`;
          return client(originalRequest);
        } catch (refreshError) {
          processQueue(refreshError, null);
          isRefreshing = false;
          
          // Clear authentication states and run cleanups on refresh failure
          useAuthStore.getState().clearAuth();
          
          return Promise.reject({
            ...refreshError,
            customError: {
              code: 'ERR_AUTH_EXPIRED_TOKEN',
              message: 'Your session has expired. Please log in again.',
            },
          });
        }
      }

      return Promise.reject(error);
    }
  );
};
