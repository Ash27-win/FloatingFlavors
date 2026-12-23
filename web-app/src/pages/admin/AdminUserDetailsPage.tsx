import React, { useEffect, useState } from 'react';
import { useNavigate, useParams } from 'react-router-dom';
import { ArrowLeft, MapPin } from 'lucide-react';
import { adminApi } from '../../services/adminApi';
import type { AdminUserSummary, UserAddress } from '../../types';

export const AdminUserDetailsPage: React.FC = () => {
  const { userId = '' } = useParams();
  const navigate = useNavigate();

  const [user, setUser] = useState<AdminUserSummary | null>(null);
  const [addresses, setAddresses] = useState<UserAddress[]>([]);
  const [stats, setStats] = useState({ total_orders: 0, total_spent: 0, last_order_date: '—' });
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    if (!userId) return;
    setLoading(true);
    adminApi
      .getUserDetails(userId)
      .then((res) => {
        if (!res.success) return;
        setUser(res.user ?? null);
        setAddresses(res.addresses ?? []);
        if (res.stats) {
          setStats({
            total_orders: res.stats.total_orders,
            total_spent: res.stats.total_spent,
            last_order_date: res.stats.last_order_date || '—',
          });
        }
      })
      .catch(() => setUser(null))
      .finally(() => setLoading(false));
  }, [userId]);

  return (
    <div className="max-w-2xl mx-auto space-y-5">
      <div className="flex items-center gap-3">
        <button type="button" onClick={() => navigate(-1)} className="p-2 rounded-xl bg-white border border-gray-200 hover:bg-gray-50 cursor-pointer">
          <ArrowLeft className="w-4 h-4" />
        </button>
        <h1 className="text-xl font-bold text-ink-primary">User Details</h1>
      </div>

      {loading ? (
        <div className="p-8 text-center text-sm text-ink-muted">Loading user details...</div>
      ) : !user ? (
        <div className="p-8 text-center text-sm text-ink-muted bg-surface-card rounded-3xl border border-gray-200">
          User not found.
        </div>
      ) : (
        <div className="bg-surface-card rounded-3xl border border-gray-200 p-6 space-y-5">
          <div className="flex items-center gap-4">
            <div className="w-14 h-14 rounded-2xl bg-green-50 text-admin-green-dark flex items-center justify-center font-bold text-xl">
              {user.name.charAt(0)}
            </div>
            <div>
              <h2 className="text-lg font-bold text-ink-primary">{user.name}</h2>
              <p className="text-xs text-ink-secondary">{user.email} {user.phone ? `• ${user.phone}` : ''}</p>
              <span className="inline-block mt-1 px-2.5 py-0.5 rounded-full bg-gray-100 text-[11px] font-semibold">
                {user.role}
              </span>
            </div>
          </div>

          <div className="grid grid-cols-3 gap-3 text-center">
            <div className="p-3 rounded-2xl bg-gray-50">
              <p className="text-xs text-ink-muted">Total Orders</p>
              <p className="text-lg font-bold text-ink-primary mt-0.5">{stats.total_orders}</p>
            </div>
            <div className="p-3 rounded-2xl bg-gray-50">
              <p className="text-xs text-ink-muted">Total Spent</p>
              <p className="text-lg font-bold text-brand-orange mt-0.5">₹{stats.total_spent.toLocaleString('en-IN')}</p>
            </div>
            <div className="p-3 rounded-2xl bg-gray-50">
              <p className="text-xs text-ink-muted">Last Order</p>
              <p className="text-sm font-bold text-ink-primary mt-1">{stats.last_order_date}</p>
            </div>
          </div>

          <div className="space-y-2">
            <h3 className="text-sm font-bold text-ink-primary">Saved Addresses</h3>
            {addresses.length === 0 ? (
              <p className="text-xs text-ink-muted">No saved addresses.</p>
            ) : (
              addresses.map((a) => (
                <div key={a.id} className="p-3 rounded-2xl bg-gray-50 flex items-start gap-2.5 text-xs">
                  <MapPin className="w-4 h-4 text-brand-orange shrink-0 mt-0.5" />
                  <div>
                    <p className="font-bold text-ink-primary">{a.label}</p>
                    <p className="text-ink-secondary">{a.house}, {a.area}, {a.city}</p>
                  </div>
                </div>
              ))
            )}
          </div>
        </div>
      )}
    </div>
  );
};
