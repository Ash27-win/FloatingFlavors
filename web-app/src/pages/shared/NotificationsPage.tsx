import React, { useEffect, useState } from 'react';
import { Bell, CheckCheck, Trash2 } from 'lucide-react';
import { userFeaturesApi } from '../../services/userFeaturesApi';
import type { NotificationItem } from '../../types';

export const NotificationsPage: React.FC<{ roleLabel?: string }> = ({ roleLabel = 'Your' }) => {
  const [items, setItems] = useState<NotificationItem[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    setLoading(true);
    userFeaturesApi
      .getNotifications()
      .then((res) => setItems(res.success && Array.isArray(res.data) ? res.data : []))
      .catch(() => setItems([]))
      .finally(() => setLoading(false));
  }, []);

  const unreadCount = items.filter((n) => n.is_read === 0).length;

  const markAllRead = () => {
    setItems((prev) => prev.map((n) => ({ ...n, is_read: 1 })));
    void userFeaturesApi.markNotificationRead(null).catch(() => {});
  };

  const markRead = (id: number) => {
    setItems((prev) => prev.map((n) => (n.id === id ? { ...n, is_read: 1 } : n)));
    void userFeaturesApi.markNotificationRead(id).catch(() => {});
  };

  const remove = (id: number) => {
    setItems((prev) => prev.filter((n) => n.id !== id));
    void userFeaturesApi.deleteNotification(id).catch(() => {});
  };

  return (
    <div className="max-w-3xl mx-auto space-y-5">
      <div className="flex items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold text-ink-primary">Notifications</h1>
          <p className="text-xs sm:text-sm text-ink-secondary">
            {roleLabel} updates • {unreadCount} unread
          </p>
        </div>
        {unreadCount > 0 && (
          <button type="button" onClick={markAllRead} className="inline-flex items-center gap-1.5 px-3.5 py-2 rounded-xl bg-white border border-gray-200 hover:bg-gray-50 text-xs font-semibold cursor-pointer">
            <CheckCheck className="w-4 h-4 text-accent-teal" />
            <span>Mark all read</span>
          </button>
        )}
      </div>

      {loading ? (
        <div className="p-10 text-center text-sm text-ink-muted">Loading notifications...</div>
      ) : items.length === 0 ? (
        <div className="bg-surface-card rounded-3xl border border-gray-200 p-10 text-center">
          <Bell className="w-10 h-10 text-gray-300 mx-auto mb-2" />
          <p className="text-sm font-semibold text-ink-primary">All caught up!</p>
          <p className="text-xs text-ink-muted mt-1">No notifications to display.</p>
        </div>
      ) : (
        <div className="space-y-2.5">
          {items.map((n) => (
            <div
              key={n.id}
              onClick={() => markRead(n.id)}
              className={`p-4 rounded-2xl border transition-colors flex items-start justify-between gap-3 cursor-pointer ${
                n.is_read === 0 ? 'bg-brand-orange-soft/40 border-brand-orange/30' : 'bg-surface-card border-gray-200'
              }`}
            >
              <div className="space-y-1">
                <div className="flex items-center gap-2">
                  {n.is_read === 0 && <span className="w-2 h-2 rounded-full bg-brand-orange" />}
                  <h2 className="text-sm font-bold text-ink-primary">{n.title}</h2>
                </div>
                <p className="text-xs text-ink-secondary">{n.body}</p>
                <p className="text-[11px] text-ink-muted">{n.time_ago ?? n.created_at}</p>
              </div>
              <button
                type="button"
                aria-label="Delete notification"
                onClick={(e) => {
                  e.stopPropagation();
                  remove(n.id);
                }}
                className="p-1.5 rounded-lg text-ink-muted hover:text-red-600 hover:bg-red-50 cursor-pointer"
              >
                <Trash2 className="w-4 h-4" />
              </button>
            </div>
          ))}
        </div>
      )}
    </div>
  );
};
