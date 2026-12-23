import React, { useEffect, useMemo, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { ChevronRight, Search } from 'lucide-react';
import { adminApi } from '../../services/adminApi';
import { resolveMediaUrl } from '../../services/httpClient';
import type { AdminUserSummary } from '../../types';

export const AdminUsersPage: React.FC = () => {
  const navigate = useNavigate();
  const [roleTab, setRoleTab] = useState<'User' | 'Delivery'>('User');
  const [users, setUsers] = useState<AdminUserSummary[]>([]);
  const [loading, setLoading] = useState(true);
  const [query, setQuery] = useState('');

  useEffect(() => {
    setLoading(true);
    adminApi
      .getUsersByRole(roleTab)
      .then((res) => setUsers(res.success && Array.isArray(res.data) ? res.data : []))
      .catch(() => setUsers([]))
      .finally(() => setLoading(false));
  }, [roleTab]);

  const filtered = useMemo(() => {
    return users.filter(
      (u) =>
        u.name.toLowerCase().includes(query.toLowerCase()) ||
        u.email.toLowerCase().includes(query.toLowerCase())
    );
  }, [users, query]);

  return (
    <div className="space-y-5">
      <div className="rounded-3xl bg-admin-green-dark text-white p-6 space-y-4">
        <h1 className="text-2xl font-bold">User Management</h1>
        <div className="inline-flex p-1 rounded-2xl bg-white/20">
          {(['User', 'Delivery'] as const).map((r) => (
            <button
              key={r}
              type="button"
              onClick={() => setRoleTab(r)}
              className={`px-4 py-1.5 rounded-xl text-xs font-semibold cursor-pointer ${
                roleTab === r ? 'bg-white text-admin-green-dark' : 'text-white'
              }`}
            >
              {r === 'User' ? 'Customers' : 'Delivery Partners'}
            </button>
          ))}
        </div>
      </div>

      <div className="relative">
        <Search className="w-4 h-4 text-ink-muted absolute left-3.5 top-1/2 -translate-y-1/2" />
        <input type="text" value={query} onChange={(e) => setQuery(e.target.value)} placeholder={`Search ${roleTab.toLowerCase()}s by name or email...`} className="w-full pl-10 pr-4 py-2.5 rounded-2xl bg-surface-card border border-gray-200 text-sm" />
      </div>

      {loading ? (
        <div className="p-8 text-center text-sm text-ink-muted">Loading users...</div>
      ) : filtered.length === 0 ? (
        <div className="p-8 text-center text-sm text-ink-muted bg-surface-card rounded-2xl border border-gray-200">
          No {roleTab.toLowerCase()}s found.
        </div>
      ) : (
        <div className="space-y-2.5">
          {filtered.map((u) => {
            const avatar = resolveMediaUrl(u.profile_image_full);
            return (
              <button
                key={u.id}
                type="button"
                onClick={() => navigate(`/admin/users/${u.id}`)}
                className="w-full bg-surface-card rounded-2xl border border-gray-200 p-4 flex items-center justify-between hover:bg-gray-50 text-left cursor-pointer"
              >
                <div className="flex items-center gap-3">
                  <div className="w-10 h-10 rounded-xl bg-green-50 text-admin-green-dark flex items-center justify-center font-bold overflow-hidden">
                    {avatar ? <img src={avatar} alt={u.name} className="w-full h-full object-cover" /> : u.name.charAt(0)}
                  </div>
                  <div>
                    <p className="text-sm font-bold text-ink-primary">{u.name}</p>
                    <p className="text-xs text-ink-muted">{u.email} {u.phone ? `• ${u.phone}` : ''}</p>
                  </div>
                </div>
                <ChevronRight className="w-4 h-4 text-ink-muted" />
              </button>
            );
          })}
        </div>
      )}
    </div>
  );
};
