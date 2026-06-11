import React, { lazy, Suspense } from 'react';
import { Routes, Route, Navigate } from 'react-router-dom';
import { PATHS } from './paths';
import ProtectedRoute from './ProtectedRoute';
import AppLayout from '../layouts/AppLayout';
import AuthLayout from '../layouts/AuthLayout';
import GlobalErrorBoundary from '../components/ui/ErrorBoundary';
import { PageLoader } from '../components/ui/PageLoader';

// Lazy loading all page modules for code-splitting optimizations
const LandingPage = lazy(() => import('../pages/LandingPage'));
const LoginPage = lazy(() => import('../pages/LoginPage'));
const RegisterPage = lazy(() => import('../pages/RegisterPage'));
const Dashboard = lazy(() => import('../pages/Dashboard'));
const LevelSelection = lazy(() => import('../pages/LevelSelection'));
const LevelDetail = lazy(() => import('../pages/LevelDetail'));
const SQLSandbox = lazy(() => import('../pages/SQLSandbox'));
const AITutor = lazy(() => import('../pages/AITutor'));
const Achievements = lazy(() => import('../pages/Achievements'));
const Challenges = lazy(() => import('../pages/Challenges'));
const Leaderboards = lazy(() => import('../pages/Leaderboards'));
const AnalyticsPage = lazy(() => import('../pages/AnalyticsPage'));
const ProfilePage = lazy(() => import('../pages/ProfilePage'));
const NotificationsPage = lazy(() => import('../pages/NotificationsPage'));
const SettingsPage = lazy(() => import('../pages/SettingsPage'));

export default function AppRoutes() {
  return (
    <GlobalErrorBoundary>
      <Suspense fallback={<PageLoader />}>
        <Routes>
          {/* Public Routes Group */}
          <Route path={PATHS.landing} element={<LandingPage />} />

          {/* Public Guest Auth Layout group */}
          <Route element={<AuthLayout />}>
            <Route path={PATHS.login} element={<LoginPage />} />
            <Route path={PATHS.register} element={<RegisterPage />} />
          </Route>

          {/* Protected Application Routes Layout group */}
          <Route
            path={PATHS.app}
            element={
              <ProtectedRoute>
                <AppLayout />
              </ProtectedRoute>
            }
          >
            <Route index element={<Navigate to={PATHS.dashboard} replace />} />
            <Route path={PATHS.dashboard} element={<Dashboard />} />
            <Route path={PATHS.levels} element={<LevelSelection />} />
            <Route path={PATHS.levelDetail()} element={<LevelDetail />} />
            <Route path={PATHS.sandbox} element={<SQLSandbox />} />
            <Route path="tutor" element={<AITutor />} />
            <Route path={PATHS.achievements} element={<Achievements />} />
            <Route path={PATHS.challenges} element={<Challenges />} />
            <Route path={PATHS.leaderboards} element={<Leaderboards />} />
            <Route path={PATHS.analytics} element={<AnalyticsPage />} />
            <Route path={PATHS.profile} element={<ProfilePage />} />
            <Route path={PATHS.notifications} element={<NotificationsPage />} />
            <Route path={PATHS.settings} element={<SettingsPage />} />
          </Route>

          {/* Catch-all redirection fallback */}
          <Route path="*" element={<Navigate to={PATHS.landing} replace />} />
        </Routes>
      </Suspense>
    </GlobalErrorBoundary>
  );
}
