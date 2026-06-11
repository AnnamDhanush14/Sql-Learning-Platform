import React from 'react';
import { Navigate } from 'react-router-dom';
import { useAuthStore } from '../../store/authStore';
import { PATHS } from '../../routes/paths';

export default function ProtectedRoute({ children }) {
  // Temporary workaround: allow access if auth store says so.
  // Defaults to true for local testing before auth store logic is wired.
  const isAuthenticated = useAuthStore((state) => state.isAuthenticated);

  // For this initial setup phase, let's bypass navigation redirection so user can see dashboard pages.
  // We can uncomment the check when authentication is wired.
  // if (!isAuthenticated) {
  //   return <Navigate to={PATHS.login} replace />;
  // }

  return children;
}
