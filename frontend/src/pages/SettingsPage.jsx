import React, { useState } from 'react';
import { useProfile, useUpdateProfile } from '../hooks/profile/useProfile';
import { useAuthStore } from '../store/authStore';
import { SectionLoader } from '../components/ui/PageLoader';
import Input from '../components/ui/Input';
import Button from '../components/ui/Button';
import toast from 'react-hot-toast';

const TABS = [
  { id: 'account', label: '👤 Account', icon: '👤' },
  { id: 'preferences', label: '🎨 Preferences', icon: '🎨' },
  { id: 'notifications', label: '🔔 Notifications', icon: '🔔' },
];

function TabContent({ tab, profile, form, setForm, onSave, isSaving }) {
  if (tab === 'account') {
    return (
      <div className="space-y-5">
        <h2 className="font-display font-semibold text-zinc-200">Account Settings</h2>
        <Input
          id="settings-display-name"
          label="Display Name"
          value={form.display_name || ''}
          onChange={(e) => setForm((f) => ({ ...f, display_name: e.target.value }))}
          placeholder="Your display name"
        />
        <Input
          id="settings-email"
          type="email"
          label="Email Address"
          value={form.email || ''}
          onChange={(e) => setForm((f) => ({ ...f, email: e.target.value }))}
          placeholder="your@email.com"
        />
        <Input
          id="settings-bio"
          label="Bio"
          value={form.bio || ''}
          onChange={(e) => setForm((f) => ({ ...f, bio: e.target.value }))}
          placeholder="Tell us about yourself"
          helperText="Displayed on your public profile"
        />
        <Input
          id="settings-country"
          label="Country"
          value={form.country || ''}
          onChange={(e) => setForm((f) => ({ ...f, country: e.target.value }))}
          placeholder="e.g. United States"
        />
        <div>
          <h3 className="text-sm font-medium text-zinc-300 mb-3">Change Password</h3>
          <div className="space-y-3">
            <Input
              id="settings-current-password"
              type="password"
              label="Current Password"
              placeholder="Enter current password"
            />
            <Input
              id="settings-new-password"
              type="password"
              label="New Password"
              placeholder="Enter new password"
            />
            <Input
              id="settings-confirm-new-password"
              type="password"
              label="Confirm New Password"
              placeholder="Repeat new password"
            />
          </div>
        </div>
      </div>
    );
  }

  if (tab === 'preferences') {
    const prefs = form.preferences || {};
    const setPrefs = (key, val) => setForm((f) => ({ ...f, preferences: { ...f.preferences, [key]: val } }));

    return (
      <div className="space-y-6">
        <h2 className="font-display font-semibold text-zinc-200">Preferences</h2>

        {/* Theme */}
        <div>
          <label className="block text-sm font-medium text-zinc-300 mb-2">Theme</label>
          <div className="grid grid-cols-3 gap-3">
            {['dark', 'light', 'system'].map((theme) => (
              <button
                key={theme}
                onClick={() => setPrefs('theme_preference', theme)}
                className={`
                  py-3 rounded-xl border text-sm font-medium capitalize transition-all
                  ${prefs.theme_preference === theme
                    ? 'border-brand-emerald bg-emerald-900/20 text-emerald-400'
                    : 'border-zinc-700 bg-zinc-800/40 text-zinc-400 hover:border-zinc-600'
                  }
                `}
              >
                {theme === 'dark' ? '🌙' : theme === 'light' ? '☀️' : '💻'} {theme}
              </button>
            ))}
          </div>
        </div>

        {/* Language */}
        <div>
          <label className="block text-sm font-medium text-zinc-300 mb-2">Language</label>
          <select
            value={prefs.preferred_language || 'en'}
            onChange={(e) => setPrefs('preferred_language', e.target.value)}
            className="w-full bg-zinc-800/60 border border-zinc-700/60 rounded-xl px-3 py-2.5 text-sm text-zinc-200 outline-none focus:border-emerald-600/60 transition-colors"
          >
            <option value="en">🇬🇧 English</option>
            <option value="es">🇪🇸 Spanish</option>
            <option value="fr">🇫🇷 French</option>
            <option value="de">🇩🇪 German</option>
            <option value="pt">🇧🇷 Portuguese</option>
            <option value="ja">🇯🇵 Japanese</option>
          </select>
        </div>

        {/* Leaderboard visibility */}
        <ToggleRow
          label="Show on Leaderboard"
          description="Allow other users to see you in rankings"
          value={prefs.show_on_leaderboard !== false}
          onChange={(v) => setPrefs('show_on_leaderboard', v)}
        />
      </div>
    );
  }

  if (tab === 'notifications') {
    const prefs = form.preferences || {};
    const setPrefs = (key, val) => setForm((f) => ({ ...f, preferences: { ...f.preferences, [key]: val } }));

    return (
      <div className="space-y-5">
        <h2 className="font-display font-semibold text-zinc-200">Notification Preferences</h2>
        <ToggleRow
          label="Email Notifications"
          description="Receive general platform updates by email"
          value={prefs.email_notifications !== false}
          onChange={(v) => setPrefs('email_notifications', v)}
        />
        <ToggleRow
          label="XP Award Alerts"
          description="Notify me when I earn XP"
          value={prefs.notify_xp_awards !== false}
          onChange={(v) => setPrefs('notify_xp_awards', v)}
        />
        <ToggleRow
          label="Streak Break Warnings"
          description="Remind me before my streak expires"
          value={prefs.notify_streak_breaks !== false}
          onChange={(v) => setPrefs('notify_streak_breaks', v)}
        />
        <ToggleRow
          label="Daily Challenge Alerts"
          description="Notify me when a new daily challenge is available"
          value={prefs.notify_daily_challenges !== false}
          onChange={(v) => setPrefs('notify_daily_challenges', v)}
        />
        <ToggleRow
          label="AI Tutor Recommendations"
          description="Get personalized learning suggestions from the tutor"
          value={prefs.notify_recommendations !== false}
          onChange={(v) => setPrefs('notify_recommendations', v)}
        />
      </div>
    );
  }

  return null;
}

function ToggleRow({ label, description, value, onChange }) {
  return (
    <div className="flex items-center justify-between py-3 border-b border-zinc-800/40">
      <div>
        <p className="text-sm text-zinc-200">{label}</p>
        <p className="text-xs text-zinc-500 mt-0.5">{description}</p>
      </div>
      <button
        onClick={() => onChange(!value)}
        className={`
          relative w-11 h-6 rounded-full transition-colors flex-shrink-0
          ${value ? 'bg-brand-emerald' : 'bg-zinc-700'}
        `}
      >
        <span
          className={`absolute top-1 left-1 w-4 h-4 rounded-full bg-white transition-transform ${value ? 'translate-x-5' : 'translate-x-0'}`}
        />
      </button>
    </div>
  );
}

export default function SettingsPage() {
  const [activeTab, setActiveTab] = useState('account');
  const { data: profile, isLoading } = useProfile();
  const updateMutation = useUpdateProfile();
  const { logout } = useAuthStore();

  const [form, setForm] = useState(() => ({
    display_name: profile?.display_name || '',
    email: profile?.email || '',
    bio: profile?.bio || '',
    country: profile?.country || '',
    preferences: profile?.preferences || {},
  }));

  // Keep form in sync once profile loads
  React.useEffect(() => {
    if (profile) {
      setForm({
        display_name: profile.display_name || '',
        email: profile.email || '',
        bio: profile.bio || '',
        country: profile.country || '',
        preferences: profile.preferences || {},
      });
    }
  }, [profile]);

  const handleSave = async () => {
    try {
      await updateMutation.mutateAsync(form);
      toast.success('Settings saved!');
    } catch (err) {
      toast.error(err.response?.data?.error?.message || 'Failed to save settings');
    }
  };

  if (isLoading) return <SectionLoader />;

  return (
    <div className="max-w-2xl mx-auto space-y-6">
      {/* Header */}
      <div>
        <h1 className="text-2xl font-display font-bold text-zinc-100">Settings</h1>
        <p className="text-sm text-zinc-500 mt-1">Manage your account and preferences</p>
      </div>

      {/* Tab nav */}
      <div className="flex gap-1 p-1 rounded-xl bg-zinc-900/60 border border-zinc-800/60">
        {TABS.map((tab) => (
          <button
            key={tab.id}
            onClick={() => setActiveTab(tab.id)}
            className={`
              flex-1 py-2 rounded-lg text-xs font-medium transition-all
              ${activeTab === tab.id
                ? 'bg-brand-emerald text-white shadow-md'
                : 'text-zinc-400 hover:text-zinc-200'
              }
            `}
          >
            {tab.label}
          </button>
        ))}
      </div>

      {/* Tab content */}
      <div className="p-6 rounded-2xl bg-zinc-900/60 border border-zinc-800/60">
        <TabContent
          tab={activeTab}
          profile={profile}
          form={form}
          setForm={setForm}
          onSave={handleSave}
          isSaving={updateMutation.isPending}
        />
      </div>

      {/* Save button */}
      <div className="flex justify-end">
        <Button onClick={handleSave} isLoading={updateMutation.isPending}>
          Save Changes
        </Button>
      </div>

      {/* Danger zone */}
      <div className="p-5 rounded-2xl border border-red-900/40 bg-red-900/10">
        <h3 className="font-display font-semibold text-red-400 mb-2">Danger Zone</h3>
        <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-3">
          <div>
            <p className="text-sm text-zinc-400">Sign out of your account</p>
            <p className="text-xs text-zinc-600">You'll need to log in again to access your data.</p>
          </div>
          <Button variant="danger" size="sm" onClick={logout}>
            Sign Out
          </Button>
        </div>
      </div>
    </div>
  );
}
