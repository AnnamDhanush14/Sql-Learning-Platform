import React from 'react';
import { useProfile } from '../hooks/profile/useProfile';
import { useAuthStore } from '../store/authStore';
import { useGamificationStore } from '../store/gamificationStore';
import { useProgress } from '../hooks/progress/useProgress';
import { useAchievements } from '../hooks/achievements/useAchievements';
import XPProgressBar from '../components/gamification/XPProgressBar';
import CoinDisplay from '../components/gamification/CoinDisplay';
import StreakIndicator from '../components/gamification/StreakIndicator';
import { SectionLoader } from '../components/ui/PageLoader';
import Badge from '../components/ui/Badge';

const DIFF_BADGE = { beginner: 'success', intermediate: 'warning', advanced: 'danger', expert: 'neutral' };

export default function ProfilePage() {
  const user = useAuthStore((s) => s.user);
  const { data: profile, isLoading } = useProfile();
  const { xp, coins, streak } = useGamificationStore();
  const { data: progress } = useProgress();
  const { data: achievements } = useAchievements();

  if (isLoading) return <SectionLoader />;

  const achievementArr = Array.isArray(achievements) ? achievements : achievements?.results || [];
  const earnedAchievements = achievementArr.filter((a) => a.is_earned).slice(0, 12);

  const displayName = profile?.display_name || user?.display_name || user?.username || 'Player';
  const username = profile?.username || user?.username;
  const joinDate = profile?.date_joined || user?.date_joined;
  const initials = displayName.slice(0, 2).toUpperCase();

  return (
    <div className="max-w-4xl mx-auto space-y-6">
      {/* Header card */}
      <div className="p-6 rounded-2xl bg-gradient-to-br from-zinc-900/80 to-zinc-800/30 border border-zinc-800/60">
        <div className="flex flex-col sm:flex-row items-start sm:items-center gap-5">
          {/* Avatar */}
          <div className="relative">
            <div className="w-20 h-20 rounded-2xl bg-gradient-to-br from-emerald-500 to-teal-600 flex items-center justify-center text-3xl font-bold text-white shadow-lg shadow-emerald-900/40 font-display">
              {initials}
            </div>
            <div className="absolute -bottom-1 -right-1 w-5 h-5 rounded-full bg-emerald-400 border-2 border-zinc-900" />
          </div>

          {/* Info */}
          <div className="flex-1">
            <h1 className="text-2xl font-display font-bold text-zinc-100">{displayName}</h1>
            <p className="text-sm text-zinc-500">@{username}</p>
            {profile?.bio && <p className="text-sm text-zinc-400 mt-1 leading-relaxed">{profile.bio}</p>}
            <div className="flex flex-wrap items-center gap-3 mt-2">
              {profile?.country && (
                <span className="text-xs text-zinc-500 flex items-center gap-1">
                  🌍 {profile.country}
                </span>
              )}
              {joinDate && (
                <span className="text-xs text-zinc-500">
                  📅 Joined {new Date(joinDate).toLocaleDateString('en-US', { month: 'long', year: 'numeric' })}
                </span>
              )}
            </div>
          </div>

          {/* Gamification summary */}
          <div className="flex flex-col items-end gap-2">
            <CoinDisplay coins={coins} variant="standard" />
            <StreakIndicator streak={streak?.current_streak || 0} isActive />
          </div>
        </div>

        {/* XP Progress */}
        <div className="mt-5">
          <XPProgressBar currentXP={xp} requiredXP={progress?.next_level_xp || 1000} showValues />
        </div>
      </div>

      {/* Stats grid */}
      <div className="grid grid-cols-2 sm:grid-cols-4 gap-4">
        {[
          { label: 'Levels Done', value: progress?.levels_completed || 0, icon: '🎯', color: 'text-emerald-400' },
          { label: 'XP Earned', value: (xp || 0).toLocaleString(), icon: '⚡', color: 'text-amber-400' },
          { label: 'Best Streak', value: `${streak?.longest_streak || 0}d`, icon: '🔥', color: 'text-orange-400' },
          { label: 'Achievements', value: earnedAchievements.length, icon: '🏅', color: 'text-violet-400' },
        ].map(({ label, value, icon, color }) => (
          <div key={label} className="p-4 rounded-xl bg-zinc-900/60 border border-zinc-800/60 text-center">
            <p className="text-xl mb-1">{icon}</p>
            <p className={`text-xl font-bold font-display ${color}`}>{value}</p>
            <p className="text-xs text-zinc-500 mt-1">{label}</p>
          </div>
        ))}
      </div>

      {/* Achievements showcase */}
      {earnedAchievements.length > 0 && (
        <div className="p-5 rounded-2xl bg-zinc-900/60 border border-zinc-800/60">
          <h2 className="font-display font-semibold text-zinc-200 mb-4">🏅 Achievements</h2>
          <div className="grid grid-cols-4 sm:grid-cols-6 gap-3">
            {earnedAchievements.map((a, i) => (
              <div
                key={a.id || i}
                title={a.name}
                className={`
                  aspect-square rounded-xl border flex items-center justify-center text-2xl cursor-default transition-transform hover:scale-110
                  ${a.tier === 'gold' ? 'bg-amber-900/30 border-amber-500/40' :
                    a.tier === 'silver' ? 'bg-zinc-800/60 border-zinc-600/40' :
                    'bg-orange-900/20 border-orange-600/30'}
                `}
              >
                {a.icon || '🏅'}
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Preferences */}
      {profile?.preferences && (
        <div className="p-5 rounded-2xl bg-zinc-900/60 border border-zinc-800/60">
          <h2 className="font-display font-semibold text-zinc-200 mb-4">⚙️ Preferences</h2>
          <div className="grid sm:grid-cols-2 gap-3 text-sm">
            <div className="flex justify-between py-2 border-b border-zinc-800/40">
              <span className="text-zinc-500">Theme</span>
              <span className="text-zinc-300 capitalize">{profile.preferences.theme_preference || 'dark'}</span>
            </div>
            <div className="flex justify-between py-2 border-b border-zinc-800/40">
              <span className="text-zinc-500">Language</span>
              <span className="text-zinc-300">{profile.preferences.preferred_language || 'English'}</span>
            </div>
            <div className="flex justify-between py-2 border-b border-zinc-800/40">
              <span className="text-zinc-500">Leaderboard</span>
              <Badge variant={profile.preferences.show_on_leaderboard ? 'success' : 'neutral'}>
                {profile.preferences.show_on_leaderboard ? 'Visible' : 'Hidden'}
              </Badge>
            </div>
            <div className="flex justify-between py-2 border-b border-zinc-800/40">
              <span className="text-zinc-500">Notifications</span>
              <Badge variant={profile.preferences.email_notifications ? 'success' : 'neutral'}>
                {profile.preferences.email_notifications ? 'Enabled' : 'Disabled'}
              </Badge>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
