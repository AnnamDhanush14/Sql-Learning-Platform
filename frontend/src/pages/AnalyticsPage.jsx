import React from 'react';
import {
  LineChart, Line, BarChart, Bar, PieChart, Pie, Cell,
  XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, Legend,
} from 'recharts';
import { useAnalyticsDashboard } from '../hooks/analytics/useAnalytics';
import { SectionLoader } from '../components/ui/PageLoader';

const COLORS = ['#10B981', '#8B5CF6', '#F59E0B', '#3B82F6', '#EF4444'];

function ChartCard({ title, children, className = '' }) {
  return (
    <div className={`p-5 rounded-2xl bg-zinc-900/60 border border-zinc-800/60 ${className}`}>
      <h3 className="font-display font-semibold text-zinc-200 mb-4 text-sm">{title}</h3>
      {children}
    </div>
  );
}

const CustomTooltipStyle = {
  contentStyle: {
    background: '#18181B',
    border: '1px solid #3F3F46',
    borderRadius: '8px',
    fontSize: '12px',
    color: '#E4E4E7',
  },
  cursor: { stroke: '#52525B' },
};

export default function AnalyticsPage() {
  const { data, isLoading } = useAnalyticsDashboard();

  if (isLoading) return <SectionLoader />;

  const xpHistory = data?.xp_history || data?.timeline || [];
  const hintUsage = data?.hint_usage || [];
  const levelAttempts = data?.level_attempts || data?.level_stats || [];
  const conceptMastery = data?.concept_mastery || [];

  // Mock data fallback if API returns nothing
  const mockXP = xpHistory.length ? xpHistory : [
    { date: 'Mon', xp: 120, time_spent: 25 },
    { date: 'Tue', xp: 240, time_spent: 45 },
    { date: 'Wed', xp: 180, time_spent: 30 },
    { date: 'Thu', xp: 310, time_spent: 60 },
    { date: 'Fri', xp: 280, time_spent: 50 },
    { date: 'Sat', xp: 420, time_spent: 80 },
    { date: 'Sun', xp: 380, time_spent: 70 },
  ];

  const mockHints = hintUsage.length ? hintUsage : [
    { name: 'Tier 1', value: 42 },
    { name: 'Tier 2', value: 28 },
    { name: 'Tier 3', value: 15 },
    { name: 'No Hint', value: 95 },
  ];

  const mockAttempts = levelAttempts.length ? levelAttempts : [
    { level: 'L1-5', attempts: 1.2, success_rate: 92 },
    { level: 'L6-10', attempts: 1.8, success_rate: 78 },
    { level: 'L11-15', attempts: 2.5, success_rate: 65 },
    { level: 'L16-20', attempts: 3.1, success_rate: 51 },
    { level: 'L21-25', attempts: 2.8, success_rate: 58 },
  ];

  const mockMastery = conceptMastery.length ? conceptMastery : [
    { concept: 'SELECT', mastery: 95 },
    { concept: 'JOIN', mastery: 72 },
    { concept: 'GROUP BY', mastery: 65 },
    { concept: 'Subquery', mastery: 48 },
    { concept: 'Window Fn', mastery: 30 },
    { concept: 'Indexes', mastery: 22 },
  ];

  // Summary stats
  const stats = [
    { label: 'Total XP', value: (data?.total_xp || 0).toLocaleString(), color: 'text-emerald-400', icon: '⚡' },
    { label: 'Levels Done', value: data?.levels_completed || 0, color: 'text-amber-400', icon: '🎯' },
    { label: 'Study Time', value: `${data?.total_time_spent_minutes || 0}m`, color: 'text-violet-400', icon: '⏱️' },
    { label: 'Success Rate', value: `${data?.success_rate || 0}%`, color: 'text-blue-400', icon: '📈' },
  ];

  return (
    <div className="max-w-7xl mx-auto space-y-6">
      {/* Header */}
      <div>
        <h1 className="text-2xl font-display font-bold text-zinc-100">Analytics</h1>
        <p className="text-sm text-zinc-500 mt-1">Your learning progress and performance metrics</p>
      </div>

      {/* Summary stats */}
      <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
        {stats.map(({ label, value, color, icon }) => (
          <div key={label} className="p-5 rounded-2xl bg-zinc-900/60 border border-zinc-800/60 text-center">
            <p className="text-2xl mb-1">{icon}</p>
            <p className={`text-2xl font-bold font-display ${color}`}>{value}</p>
            <p className="text-xs text-zinc-500 mt-1">{label}</p>
          </div>
        ))}
      </div>

      {/* Charts grid */}
      <div className="grid lg:grid-cols-2 gap-6">
        {/* XP over time */}
        <ChartCard title="📈 XP Earned Over Time" className="lg:col-span-2">
          <ResponsiveContainer width="100%" height={220}>
            <LineChart data={mockXP}>
              <CartesianGrid strokeDasharray="3 3" stroke="#27272A" />
              <XAxis dataKey="date" tick={{ fill: '#71717A', fontSize: 11 }} axisLine={false} tickLine={false} />
              <YAxis tick={{ fill: '#71717A', fontSize: 11 }} axisLine={false} tickLine={false} />
              <Tooltip {...CustomTooltipStyle} />
              <Legend />
              <Line
                type="monotone"
                dataKey="xp"
                stroke="#10B981"
                strokeWidth={2}
                dot={{ fill: '#10B981', r: 4 }}
                activeDot={{ r: 6 }}
                name="XP Earned"
              />
              <Line
                type="monotone"
                dataKey="time_spent"
                stroke="#8B5CF6"
                strokeWidth={2}
                dot={{ fill: '#8B5CF6', r: 4 }}
                name="Time (min)"
              />
            </LineChart>
          </ResponsiveContainer>
        </ChartCard>

        {/* Hint usage pie */}
        <ChartCard title="💡 Hint Usage Distribution">
          <ResponsiveContainer width="100%" height={220}>
            <PieChart>
              <Pie
                data={mockHints}
                cx="50%"
                cy="50%"
                innerRadius={55}
                outerRadius={90}
                paddingAngle={3}
                dataKey="value"
              >
                {mockHints.map((_, i) => (
                  <Cell key={i} fill={COLORS[i % COLORS.length]} />
                ))}
              </Pie>
              <Tooltip {...CustomTooltipStyle} />
              <Legend iconType="circle" iconSize={8} wrapperStyle={{ fontSize: '11px', color: '#A1A1AA' }} />
            </PieChart>
          </ResponsiveContainer>
        </ChartCard>

        {/* Level success rate */}
        <ChartCard title="🎯 Level Attempt Success Rate">
          <ResponsiveContainer width="100%" height={220}>
            <BarChart data={mockAttempts} barSize={28}>
              <CartesianGrid strokeDasharray="3 3" stroke="#27272A" vertical={false} />
              <XAxis dataKey="level" tick={{ fill: '#71717A', fontSize: 11 }} axisLine={false} tickLine={false} />
              <YAxis tick={{ fill: '#71717A', fontSize: 11 }} axisLine={false} tickLine={false} domain={[0, 100]} />
              <Tooltip {...CustomTooltipStyle} />
              <Bar dataKey="success_rate" fill="#10B981" radius={[4, 4, 0, 0]} name="Success %" />
            </BarChart>
          </ResponsiveContainer>
        </ChartCard>

        {/* Concept mastery */}
        <ChartCard title="🧠 Concept Mastery" className="lg:col-span-2">
          <div className="space-y-3">
            {mockMastery.map(({ concept, mastery }) => (
              <div key={concept} className="flex items-center gap-4">
                <span className="text-xs text-zinc-400 w-20 text-right">{concept}</span>
                <div className="flex-1 h-2.5 bg-zinc-800 rounded-full overflow-hidden">
                  <div
                    className={`h-full rounded-full transition-all duration-700 ${
                      mastery >= 80 ? 'bg-emerald-500' :
                      mastery >= 50 ? 'bg-amber-500' : 'bg-red-500'
                    }`}
                    style={{ width: `${mastery}%` }}
                  />
                </div>
                <span className="text-xs font-mono text-zinc-400 w-8">{mastery}%</span>
              </div>
            ))}
          </div>
        </ChartCard>
      </div>
    </div>
  );
}
