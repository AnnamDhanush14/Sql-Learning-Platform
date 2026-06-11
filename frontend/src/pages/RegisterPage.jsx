import React, { useState } from 'react';
import { useNavigate, Link } from 'react-router-dom';
import { useAuthStore } from '../store/authStore';
import { PATHS } from '../routes/paths';
import Input from '../components/ui/Input';
import Button from '../components/ui/Button';
import * as authAPI from '../api/auth';

const PASSWORD_CHECKS = [
  { id: 'length', label: 'At least 8 characters', test: (p) => p.length >= 8 },
  { id: 'upper', label: 'Uppercase letter', test: (p) => /[A-Z]/.test(p) },
  { id: 'lower', label: 'Lowercase letter', test: (p) => /[a-z]/.test(p) },
  { id: 'number', label: 'Contains a number', test: (p) => /\d/.test(p) },
];

export default function RegisterPage() {
  const navigate = useNavigate();
  const { login } = useAuthStore();

  const [form, setForm] = useState({
    username: '',
    email: '',
    password: '',
    confirmPassword: '',
  });
  const [fieldErrors, setFieldErrors] = useState({});
  const [globalError, setGlobalError] = useState('');
  const [isLoading, setIsLoading] = useState(false);

  const passChecks = PASSWORD_CHECKS.map((c) => ({ ...c, passed: c.test(form.password) }));
  const allPassStrong = passChecks.every((c) => c.passed);

  const handleChange = (e) => {
    const { name, value } = e.target;
    setForm((prev) => ({ ...prev, [name]: value }));
    if (fieldErrors[name]) setFieldErrors((prev) => ({ ...prev, [name]: '' }));
    if (globalError) setGlobalError('');
  };

  const validate = () => {
    const errors = {};
    if (!form.username.trim()) errors.username = 'Username is required';
    else if (form.username.length < 3) errors.username = 'Username must be at least 3 characters';
    if (!form.email.trim()) errors.email = 'Email is required';
    else if (!/\S+@\S+\.\S+/.test(form.email)) errors.email = 'Enter a valid email address';
    if (!form.password) errors.password = 'Password is required';
    else if (!allPassStrong) errors.password = 'Password does not meet all requirements';
    if (!form.confirmPassword) errors.confirmPassword = 'Please confirm your password';
    else if (form.password !== form.confirmPassword) errors.confirmPassword = 'Passwords do not match';
    return errors;
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    const errors = validate();
    if (Object.keys(errors).length) {
      setFieldErrors(errors);
      return;
    }
    setIsLoading(true);
    try {
      // Register the user
      await authAPI.register({
        username: form.username,
        email: form.email,
        password: form.password,
        password_confirm: form.confirmPassword,
      });
      // Auto-login after registration
      await login({ username: form.username, password: form.password });
      navigate(PATHS.dashboard, { replace: true });
    } catch (err) {
      const data = err.response?.data;
      if (data?.errors) {
        // Map DRF field errors
        const mapped = {};
        Object.entries(data.errors).forEach(([k, v]) => {
          mapped[k] = Array.isArray(v) ? v[0] : v;
        });
        setFieldErrors(mapped);
      } else {
        setGlobalError(data?.error?.message || 'Registration failed. Please try again.');
      }
    } finally {
      setIsLoading(false);
    }
  };

  const strengthScore = passChecks.filter((c) => c.passed).length;
  const strengthColors = ['bg-red-500', 'bg-orange-500', 'bg-amber-500', 'bg-emerald-500', 'bg-emerald-400'];

  return (
    <div className="min-h-screen bg-zinc-950 flex items-center justify-center p-4 relative overflow-hidden">
      {/* Background orbs */}
      <div className="fixed inset-0 pointer-events-none">
        <div className="absolute top-[-5%] right-[10%] w-96 h-96 rounded-full bg-violet-500/5 blur-3xl" />
        <div className="absolute bottom-[5%] left-[5%] w-80 h-80 rounded-full bg-emerald-500/5 blur-3xl" />
      </div>

      <div className="relative w-full max-w-md">
        <div className="absolute -inset-px rounded-2xl bg-gradient-to-br from-violet-500/20 via-transparent to-emerald-500/20 blur-sm" />
        
        <div className="relative rounded-2xl bg-zinc-900/80 backdrop-blur-xl border border-zinc-800/80 p-8 shadow-2xl">
          {/* Logo */}
          <div className="flex justify-center mb-6">
            <div className="flex items-center gap-2">
              <div className="w-9 h-9 rounded-xl bg-gradient-to-br from-emerald-400 to-teal-600 flex items-center justify-center shadow-lg shadow-emerald-900/50">
                <span className="text-white font-bold text-sm font-mono">{'>'}_</span>
              </div>
              <span className="font-display font-bold text-xl text-zinc-100">SQLQuest</span>
            </div>
          </div>

          <h1 className="text-xl font-display font-bold text-zinc-100 text-center mb-1">
            Create your account
          </h1>
          <p className="text-sm text-zinc-500 text-center mb-6">
            Start your SQL mastery journey today
          </p>

          {globalError && (
            <div className="mb-4 p-3 rounded-lg bg-red-900/30 border border-red-500/30 text-sm text-red-400">
              {globalError}
            </div>
          )}

          <form id="register-form" onSubmit={handleSubmit} className="space-y-4">
            <Input
              id="register-username"
              name="username"
              label="Username"
              placeholder="Choose a unique username"
              value={form.username}
              onChange={handleChange}
              error={fieldErrors.username}
              autoFocus
              autoComplete="username"
              required
            />

            <Input
              id="register-email"
              name="email"
              type="email"
              label="Email"
              placeholder="your@email.com"
              value={form.email}
              onChange={handleChange}
              error={fieldErrors.email}
              autoComplete="email"
              required
            />

            <div>
              <Input
                id="register-password"
                name="password"
                type="password"
                label="Password"
                placeholder="Create a strong password"
                value={form.password}
                onChange={handleChange}
                error={fieldErrors.password}
                autoComplete="new-password"
                required
              />
              
              {/* Password strength meter */}
              {form.password && (
                <div className="mt-2">
                  <div className="flex gap-1 mb-2">
                    {[0, 1, 2, 3].map((i) => (
                      <div
                        key={i}
                        className={`h-1 flex-1 rounded-full transition-all duration-300 ${
                          i < strengthScore ? strengthColors[strengthScore] : 'bg-zinc-700'
                        }`}
                      />
                    ))}
                  </div>
                  <div className="grid grid-cols-2 gap-1">
                    {passChecks.map((c) => (
                      <div key={c.id} className="flex items-center gap-1.5">
                        <span className={`text-xs ${c.passed ? 'text-emerald-400' : 'text-zinc-600'}`}>
                          {c.passed ? '✓' : '○'}
                        </span>
                        <span className={`text-xs ${c.passed ? 'text-zinc-400' : 'text-zinc-600'}`}>
                          {c.label}
                        </span>
                      </div>
                    ))}
                  </div>
                </div>
              )}
            </div>

            <Input
              id="register-confirm-password"
              name="confirmPassword"
              type="password"
              label="Confirm Password"
              placeholder="Repeat your password"
              value={form.confirmPassword}
              onChange={handleChange}
              error={fieldErrors.confirmPassword}
              autoComplete="new-password"
              required
            />

            <Button
              id="register-submit-btn"
              type="submit"
              fullWidth
              isLoading={isLoading}
              size="lg"
              className="mt-2"
            >
              {isLoading ? 'Creating account…' : 'Create Account'}
            </Button>
          </form>

          <div className="mt-6 text-center">
            <span className="text-sm text-zinc-500">
              Already have an account?{' '}
              <Link to={PATHS.login} className="text-emerald-400 hover:text-emerald-300 font-medium transition-colors">
                Sign in
              </Link>
            </span>
          </div>
        </div>
      </div>
    </div>
  );
}
