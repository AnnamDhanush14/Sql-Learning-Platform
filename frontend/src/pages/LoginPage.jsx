import React, { useState } from 'react';
import { useNavigate, useLocation, Link } from 'react-router-dom';
import { useAuthStore } from '../store/authStore';
import { PATHS } from '../routes/paths';
import Input from '../components/ui/Input';
import Button from '../components/ui/Button';

export default function LoginPage() {
  const navigate = useNavigate();
  const location = useLocation();
  const { login, isLoading, error } = useAuthStore();

  const [form, setForm] = useState({ username: '', password: '' });
  const [fieldErrors, setFieldErrors] = useState({});

  const redirectTo = location.state?.from?.pathname || PATHS.dashboard;

  const validate = () => {
    const errors = {};
    if (!form.username.trim()) errors.username = 'Username or email is required';
    if (!form.password) errors.password = 'Password is required';
    return errors;
  };

  const handleChange = (e) => {
    const { name, value } = e.target;
    setForm((prev) => ({ ...prev, [name]: value }));
    if (fieldErrors[name]) setFieldErrors((prev) => ({ ...prev, [name]: '' }));
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    const errors = validate();
    if (Object.keys(errors).length) {
      setFieldErrors(errors);
      return;
    }
    try {
      await login({ username: form.username, password: form.password });
      navigate(redirectTo, { replace: true });
    } catch (_) {
      // error displayed from store
    }
  };

  const handleKeyDown = (e) => {
    if (e.key === 'Enter') handleSubmit(e);
  };

  return (
    <div className="min-h-screen bg-zinc-950 flex items-center justify-center p-4 relative overflow-hidden">
      {/* Background orbs */}
      <div className="fixed inset-0 pointer-events-none">
        <div className="absolute top-[-10%] left-[10%] w-96 h-96 rounded-full bg-emerald-500/5 blur-3xl" />
        <div className="absolute bottom-[10%] right-[10%] w-80 h-80 rounded-full bg-violet-500/5 blur-3xl" />
      </div>

      {/* Geometric grid pattern */}
      <div
        className="fixed inset-0 pointer-events-none opacity-[0.03]"
        style={{
          backgroundImage: 'linear-gradient(rgba(255,255,255,.1) 1px, transparent 1px), linear-gradient(90deg, rgba(255,255,255,.1) 1px, transparent 1px)',
          backgroundSize: '60px 60px',
        }}
      />

      {/* Card */}
      <div className="relative w-full max-w-md">
        {/* Glow border effect */}
        <div className="absolute -inset-px rounded-2xl bg-gradient-to-br from-emerald-500/20 via-transparent to-violet-500/20 blur-sm" />
        
        <div className="relative rounded-2xl bg-zinc-900/80 backdrop-blur-xl border border-zinc-800/80 p-8 shadow-2xl">
          {/* Logo */}
          <div className="flex justify-center mb-8">
            <div className="flex items-center gap-2">
              <div className="w-9 h-9 rounded-xl bg-gradient-to-br from-emerald-400 to-teal-600 flex items-center justify-center shadow-lg shadow-emerald-900/50">
                <span className="text-white font-bold text-sm font-mono">{'>'}_</span>
              </div>
              <span className="font-display font-bold text-xl text-zinc-100">SQLQuest</span>
            </div>
          </div>

          <h1 className="text-xl font-display font-bold text-zinc-100 text-center mb-1">
            Welcome back
          </h1>
          <p className="text-sm text-zinc-500 text-center mb-8">
            Continue your SQL journey
          </p>

          {/* Global error */}
          {error && (
            <div className="mb-4 p-3 rounded-lg bg-red-900/30 border border-red-500/30 text-sm text-red-400">
              {error}
            </div>
          )}

          <form id="login-form" onSubmit={handleSubmit} className="space-y-5">
            <Input
              id="login-username"
              name="username"
              label="Username or Email"
              placeholder="Enter your username or email"
              value={form.username}
              onChange={handleChange}
              onKeyDown={handleKeyDown}
              error={fieldErrors.username}
              autoFocus
              autoComplete="username"
            />

            <Input
              id="login-password"
              name="password"
              type="password"
              label="Password"
              placeholder="Enter your password"
              value={form.password}
              onChange={handleChange}
              onKeyDown={handleKeyDown}
              error={fieldErrors.password}
              autoComplete="current-password"
            />

            <div className="flex justify-end">
              <Link
                to="/forgot-password"
                className="text-xs text-zinc-500 hover:text-emerald-400 transition-colors"
              >
                Forgot password?
              </Link>
            </div>

            <Button
              id="login-submit-btn"
              type="submit"
              fullWidth
              isLoading={isLoading}
              size="lg"
            >
              {isLoading ? 'Signing in…' : 'Sign In'}
            </Button>
          </form>

          <div className="mt-6 text-center">
            <span className="text-sm text-zinc-500">
              Don't have an account?{' '}
              <Link
                to={PATHS.register}
                className="text-emerald-400 hover:text-emerald-300 font-medium transition-colors"
              >
                Create one free
              </Link>
            </span>
          </div>
        </div>
      </div>
    </div>
  );
}
