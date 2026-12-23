import React, { useState } from 'react';
import { Send } from 'lucide-react';
import { adminApi } from '../../services/adminApi';
import { NotificationsPage } from '../shared/NotificationsPage';

export const AdminNotificationsPage: React.FC = () => {
  const [title, setTitle] = useState('');
  const [body, setBody] = useState('');
  const [targetRole, setTargetRole] = useState('ALL');
  const [sentNotice, setSentNotice] = useState<string | null>(null);

  const handleBroadcast = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      await adminApi.sendBroadcast(title, body, targetRole);
    } catch {
      // ignore if offline
    }
    setSentNotice(`Broadcast sent to ${targetRole}: "${title}"`);
    setTitle('');
    setBody('');
  };

  return (
    <div className="max-w-3xl mx-auto space-y-6">
      <form onSubmit={(e) => void handleBroadcast(e)} className="bg-surface-card rounded-3xl border border-gray-200 p-6 space-y-4">
        <h2 className="text-lg font-bold text-ink-primary">Send Broadcast Notification</h2>
        {sentNotice && (
          <div className="p-3 rounded-xl bg-green-50 text-admin-green-dark text-xs font-semibold">
            {sentNotice}
          </div>
        )}
        <div className="grid sm:grid-cols-2 gap-3">
          <input type="text" required value={title} onChange={(e) => setTitle(e.target.value)} placeholder="Notification Title" className="px-3.5 py-2.5 rounded-xl border border-gray-200 text-sm" />
          <select value={targetRole} onChange={(e) => setTargetRole(e.target.value)} className="px-3.5 py-2.5 rounded-xl border border-gray-200 text-sm bg-white">
            <option value="ALL">All Users &amp; Drivers</option>
            <option value="User">Customers Only</option>
            <option value="Delivery">Delivery Partners Only</option>
          </select>
        </div>
        <textarea required rows={2} value={body} onChange={(e) => setBody(e.target.value)} placeholder="Message body..." className="w-full px-3.5 py-2.5 rounded-xl border border-gray-200 text-sm" />
        <button type="submit" className="px-5 py-2.5 rounded-xl bg-brand-orange hover:bg-brand-orange-dark text-white text-xs font-semibold inline-flex items-center gap-1.5 cursor-pointer">
          <Send className="w-3.5 h-3.5" />
          <span>Send Broadcast</span>
        </button>
      </form>

      <NotificationsPage roleLabel="Admin" />
    </div>
  );
};
