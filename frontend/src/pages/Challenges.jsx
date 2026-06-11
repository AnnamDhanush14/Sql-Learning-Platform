import React from 'react';
import { useTodayChallenge } from '../hooks/challenges/useChallenges';
import { useGamificationStore } from '../store/gamificationStore';
import { SectionLoader } from '../components/ui/PageLoader';
import Badge from '../components/ui/Badge';

// Generate last 30 days calendar
function buildCalendar(completedDates = []) {
  const completedSet = new Set(completedDates.map((d) => d.slice(0, 10)));
  const days = [];
  for (let i = 29; i >= 0; i--) {
    const date = new Date();
    date.setDate(date.getDate() - i);
    const key = date.toISOString().slice(0, 10);
    days.push({ date, key, completed: completedSet.has(key), isToday: i === 0 });
  }
  return days;
}

function CalendarGrid({ days }) {
  const weekDays = ['Su', 'Mo', 'Tu', 'We', 'Th', 'Fr', 'Sa'];
  
  return (
    <div>
      <div className="grid grid-cols-7 gap-1 mb-2">
        {weekDays.map((d) => (
          <p key={d} className="text-center text-xs text-zinc-600 font-medium">{d}</p>
        ))}
      </div>
      {/* Pad start */}
      <div className="grid grid-cols-7 gap-1">
        {/* Empty cells to align the first day */}
        {Array.from({ length: days[0].date.getDay() }).map((_, i) => (
          <div key={`empty-${i}`} />
        ))}
        {days.map(({ key, date, completed, isToday }) => (
          <div
            key={key}
            title={key}
            className={`
              aspect-square rounded-lg flex items-center justify-center text-xs font-medium transition-all
              ${isToday ? 'ring-2 ring-emerald-500' : ''}
              ${completed
                ? 'bg-gradient-to-br from-emerald-500 to-teal-600 text-white shadow-md shadow-emerald-900/30'
                : 'bg-zinc-800/60 text-zinc-600'
              }
            `}
          >
            {completed ? '🔥' : date.getDate()}
          </div>
        ))}
      </div>
    </div>
  );
}

function ChallengeProgressBar({ current, target, color = 'bg-amber-500' }) {
  const pct = Math.min(100, target > 0 ? (current / target) * 100 : 0);
  return (
    <div className="space-y-1.5">
      <div className="flex justify-between text-xs text-zinc-500">
        <span>Progress</span>
        <span>{current} / {target}</span>
      </div>
      <div className="h-3 bg-zinc-800 rounded-full overflow-hidden">
        <div
          className={`h-full ${color} rounded-full transition-all duration-700 ease-out`}
          style={{ width: `${pct}%` }}
        />
      </div>
    </div>
  );
}

export default function Challenges() {
  const { data: challenge, isLoading } = useTodayChallenge();
  const { streak } = useGamificationStore();

  const calendarDays = buildCalendar(challenge?.completed_dates || []);
  const currentStreak = streak?.current_streak || 0;
  const longestStreak = streak?.longest_streak || 0;

  if (isLoading) return <SectionLoader />;

  return (
    <div className="max-w-4xl mx-auto space-y-6">
      {/* Header */}
      <div>
        <h1 className="text-2xl font-display font-bold text-zinc-100">Daily Challenges</h1>
        <p className="text-sm text-zinc-500 mt-1">Complete daily challenges to build and maintain your streak</p>
      </div>

      {/* Streak stats row */}
      <div className="grid sm:grid-cols-3 gap-4">
        <div className="p-5 rounded-2xl bg-gradient-to-br from-orange-900/30 to-red-900/10 border border-orange-700/30 text-center">
          <p className="text-4xl font-bold font-display text-orange-400">{currentStreak}</p>
          <p className="text-xs text-zinc-500 mt-1">Current Streak</p>
          <div className="mt-2 flex justify-center">
            <span className="text-2xl">{'🔥'.repeat(Math.min(3, Math.ceil(currentStreak / 7)))}</span>
          </div>
        </div>
        <div className="p-5 rounded-2xl bg-zinc-900/60 border border-zinc-800/60 text-center">
          <p className="text-4xl font-bold font-display text-zinc-300">{longestStreak}</p>
          <p className="text-xs text-zinc-500 mt-1">Best Streak</p>
        </div>
        <div className="p-5 rounded-2xl bg-zinc-900/60 border border-zinc-800/60 text-center">
          <p className="text-4xl font-bold font-display text-emerald-400">
            {challenge?.completed_dates?.length || 0}
          </p>
          <p className="text-xs text-zinc-500 mt-1">Days Completed (30d)</p>
        </div>
      </div>

      {/* Today's challenge */}
      {challenge ? (
        <div className="p-6 rounded-2xl bg-gradient-to-br from-amber-900/30 to-orange-900/10 border border-amber-700/30">
          <div className="flex items-start justify-between gap-4 mb-4">
            <div className="flex items-center gap-3">
              <div className="w-12 h-12 rounded-xl bg-amber-500/20 border border-amber-500/30 flex items-center justify-center text-2xl">
                🎯
              </div>
              <div>
                <div className="flex items-center gap-2 mb-1">
                  <Badge variant="warning">Today's Challenge</Badge>
                  {challenge.is_completed && <Badge variant="success">✓ Complete</Badge>}
                </div>
                <h2 className="font-display font-bold text-zinc-100">{challenge.title || 'Daily SQL Challenge'}</h2>
              </div>
            </div>
            <div className="text-right">
              <p className="text-xs text-zinc-500">Multipliers</p>
              <p className="text-sm font-bold text-amber-400">{challenge.xp_multiplier || 1}x XP</p>
              <p className="text-sm font-bold text-yellow-400">{challenge.coin_multiplier || 1}x Coins</p>
            </div>
          </div>

          <p className="text-sm text-zinc-300 mb-5 leading-relaxed">
            {challenge.description || 'Complete today\'s SQL challenge to earn bonus XP and coins!'}
          </p>

          <ChallengeProgressBar
            current={challenge.current_count || 0}
            target={challenge.target_count || 1}
          />

          {challenge.is_completed && (
            <div className="mt-4 p-3 rounded-xl bg-emerald-900/20 border border-emerald-500/30 text-center">
              <p className="text-sm font-semibold text-emerald-400">🎉 Challenge complete! Come back tomorrow.</p>
            </div>
          )}
        </div>
      ) : (
        <div className="p-6 rounded-2xl bg-zinc-900/60 border border-zinc-800/60 text-center py-10">
          <p className="text-4xl mb-3">📅</p>
          <p className="text-zinc-500">No active challenge today. Check back tomorrow!</p>
        </div>
      )}

      {/* 30-day calendar */}
      <div className="p-6 rounded-2xl bg-zinc-900/60 border border-zinc-800/60">
        <h2 className="font-display font-semibold text-zinc-200 mb-4">30-Day Activity</h2>
        <CalendarGrid days={calendarDays} />
        <div className="flex items-center gap-6 mt-4 text-xs text-zinc-600">
          <span className="flex items-center gap-1.5">
            <span className="w-4 h-4 rounded bg-gradient-to-br from-emerald-500 to-teal-600 flex items-center justify-center text-[10px]">🔥</span>
            Completed
          </span>
          <span className="flex items-center gap-1.5">
            <span className="w-4 h-4 rounded bg-zinc-800/60" />
            Missed
          </span>
        </div>
      </div>

      {/* Milestone tracker */}
      <div className="p-5 rounded-2xl bg-zinc-900/60 border border-zinc-800/60">
        <h2 className="font-display font-semibold text-zinc-200 mb-4">Streak Milestones</h2>
        <div className="grid sm:grid-cols-3 gap-3">
          {[
            { days: 7, label: '1 Week', icon: '🌟', reward: '+100 XP' },
            { days: 30, label: '1 Month', icon: '💎', reward: '+500 XP' },
            { days: 100, label: '100 Days', icon: '🏆', reward: '+2000 XP' },
          ].map(({ days, label, icon, reward }) => (
            <div
              key={days}
              className={`
                p-4 rounded-xl border text-center transition-all
                ${currentStreak >= days
                  ? 'border-amber-500/40 bg-amber-900/20 shadow-amber-900/20 shadow-lg'
                  : 'border-zinc-700/40 bg-zinc-900/30'
                }
              `}
            >
              <p className="text-2xl mb-2">{currentStreak >= days ? icon : '🔒'}</p>
              <p className="text-sm font-bold font-display text-zinc-200">{label}</p>
              <p className="text-xs text-zinc-500">Streak: {days} days</p>
              <p className="text-xs text-emerald-400 mt-1">{reward}</p>
              {currentStreak < days && (
                <p className="text-[10px] text-zinc-600 mt-1">{days - currentStreak} days to go</p>
              )}
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}
