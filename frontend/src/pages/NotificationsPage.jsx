import React, { useState } from 'react';
import { useNotifications, useMarkRead, useMarkAllRead } from '../hooks/notifications/useNotifications';
import { SectionLoader } from '../components/ui/PageLoader';
import Button from '../components/ui/Button';
import Badge from '../components/ui/Badge';

const NOTIF_ICONS = {
  xp_reward: { icon: '⚡', color: 'text-emerald-400 bg-emerald-500/10 border-emerald-500/20' },
  badge_unlock: { icon: '🏅', color: 'text-amber-400 bg-amber-500/10 border-amber-500/20' },
  level_complete: { icon: '🎯', color: 'text-violet-400 bg-violet-500/10 border-violet-500/20' },
  streak_reminder: { icon: '🔥', color: 'text-orange-400 bg-orange-500/10 border-orange-500/20' },
  challenge_update: { icon: '📅', color: 'text-blue-400 bg-blue-500/10 border-blue-500/20' },
  system: { icon: '🔔', color: 'text-zinc-400 bg-zinc-500/10 border-zinc-500/20' },
};

function NotificationItem({ notification, onMarkRead }) {
  const { id, title, message, notification_type, is_read, created_at } = notification;
  const typeKey = notification_type || 'system';
  const { icon, color } = NOTIF_ICONS[typeKey] || NOTIF_ICONS.system;

  return (
    <div
      className={`
        flex items-start gap-4 p-4 rounded-xl border transition-all
        ${is_read
          ? 'bg-zinc-900/30 border-zinc-800/30 opacity-70'
          : 'bg-zinc-900/60 border-zinc-800/60 hover:border-zinc-700/60'
        }
      `}
    >
      {/* Icon */}
      <div className={`w-10 h-10 rounded-xl border flex items-center justify-center text-lg flex-shrink-0 ${color}`}>
        {icon}
      </div>

      {/* Content */}
      <div className="flex-1 min-w-0">
        <div className="flex items-start justify-between gap-2">
          <div>
            <p className={`text-sm font-medium ${is_read ? 'text-zinc-500' : 'text-zinc-200'}`}>
              {title || 'Notification'}
            </p>
            <p className="text-xs text-zinc-500 mt-0.5 leading-relaxed">{message}</p>
          </div>
          {!is_read && (
            <div className="w-2 h-2 rounded-full bg-emerald-400 flex-shrink-0 mt-1.5" />
          )}
        </div>
        <div className="flex items-center gap-3 mt-2">
          <p className="text-[10px] text-zinc-600">
            {created_at ? new Date(created_at).toLocaleString() : ''}
          </p>
          {!is_read && (
            <button
              onClick={() => onMarkRead(id)}
              className="text-[10px] text-zinc-500 hover:text-emerald-400 transition-colors"
            >
              Mark as read
            </button>
          )}
        </div>
      </div>
    </div>
  );
}

export default function NotificationsPage() {
  const [showUnread, setShowUnread] = useState(false);

  const { data, isLoading, refetch } = useNotifications(showUnread ? { unread: true } : undefined);
  const markReadMutation = useMarkRead();
  const markAllMutation = useMarkAllRead();

  const notifications = Array.isArray(data) ? data : data?.results || [];
  const unreadCount = data?.unread_count || notifications.filter((n) => !n.is_read).length;

  const displayedNotifications = showUnread ? notifications.filter((n) => !n.is_read) : notifications;

  const handleMarkAllRead = async () => {
    await markAllMutation.mutateAsync();
    refetch();
  };

  if (isLoading) return <SectionLoader />;

  return (
    <div className="max-w-2xl mx-auto space-y-6">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
        <div>
          <h1 className="text-2xl font-display font-bold text-zinc-100 flex items-center gap-2">
            Notifications
            {unreadCount > 0 && (
              <span className="px-2 py-0.5 rounded-full bg-emerald-500 text-xs text-white font-bold">
                {unreadCount}
              </span>
            )}
          </h1>
          <p className="text-sm text-zinc-500 mt-1">{unreadCount} unread messages</p>
        </div>

        <div className="flex items-center gap-2">
          <button
            onClick={() => setShowUnread(!showUnread)}
            className={`
              px-3 py-1.5 rounded-lg text-xs font-medium transition-colors border
              ${showUnread
                ? 'bg-brand-emerald text-white border-transparent'
                : 'border-zinc-700 text-zinc-400 hover:text-zinc-200'
              }
            `}
          >
            {showUnread ? '✓ Unread Only' : 'Show All'}
          </button>
          {unreadCount > 0 && (
            <Button
              variant="ghost"
              size="sm"
              isLoading={markAllMutation.isPending}
              onClick={handleMarkAllRead}
            >
              Mark all read
            </Button>
          )}
        </div>
      </div>

      {/* Notification list */}
      {displayedNotifications.length > 0 ? (
        <div className="space-y-2">
          {displayedNotifications.map((n, i) => (
            <NotificationItem
              key={n.id || i}
              notification={n}
              onMarkRead={(id) => markReadMutation.mutate(id)}
            />
          ))}
        </div>
      ) : (
        <div className="text-center py-20">
          <p className="text-4xl mb-3">🔔</p>
          <p className="text-zinc-500 text-sm">
            {showUnread ? 'No unread notifications!' : 'No notifications yet.'}
          </p>
          {showUnread && (
            <button onClick={() => setShowUnread(false)} className="mt-3 text-xs text-emerald-400 hover:text-emerald-300 transition-colors">
              View all notifications
            </button>
          )}
        </div>
      )}
    </div>
  );
}
