import React, { useEffect, useState } from 'react';
import { AlertTriangle, Bell, IndianRupee, Package, ShoppingBag, TrendingUp, Users } from 'lucide-react';
import { useNavigate } from 'react-router-dom';
import { adminApi } from '../../services/adminApi';
import type { AdminAnalytics } from '../../types';

type Period = 'today' | 'week' | 'month' | 'year';

export const AdminDashboardPage: React.FC = () => {
  const navigate = useNavigate();
  const [period, setPeriod] = useState<Period>('week');
  const [analytics, setAnalytics] = useState<AdminAnalytics>({
    revenue: 0,
    orders: 0,
    active_orders: 0,
    users: 0,
    low_stock: 0,
    revenue_graph: [],
  });
  const [counts, setCounts] = useState({ total: 0, pending: 0, active: 0, completed: 0 });
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    setLoading(true);
    setError(null);
    Promise.all([
      adminApi
        .getAnalytics(period)
        .then((res) => {
          if (!res.success || !res.totals) throw new Error('Failed to load analytics');
          setAnalytics({
            revenue: Number(res.totals.revenue) || 0,
            orders: Number(res.totals.orders) || 0,
            active_orders: Number(res.totals.active_orders) || 0,
            users: Number(res.totals.users) || 0,
            low_stock: Number(res.totals.low_stock) || 0,
            revenue_graph: res.revenue_graph ?? [],
          });
        })
        .catch((err) => setError(err instanceof Error ? err.message : 'Unable to load dashboard analytics')),
      adminApi
        .getOrdersCounts()
        .then((res) => {
          if (res.success && res.data) setCounts(res.data);
        })
        .catch(() => {}),
    ]).finally(() => setLoading(false));
  }, [period]);

  const maxRevenue = Math.max(...analytics.revenue_graph.map((p) => Number(p.value) || 0), 1);

  const kpis = [
    { label: 'Total Revenue', value: `₹${analytics.revenue.toLocaleString('en-IN')}`, icon: IndianRupee, color: 'bg-orange-50 text-brand-orange' },
    { label: 'Period Orders', value: String(analytics.orders), icon: ShoppingBag, color: 'bg-green-50 text-admin-green-dark' },
    { label: 'Active Orders', value: String(analytics.active_orders), icon: Package, color: 'bg-blue-50 text-blue-600' },
    { label: 'Customers', value: String(analytics.users), icon: Users, color: 'bg-purple-50 text-catering-purple' },
    { label: 'Low Stock Items', value: String(analytics.low_stock), icon: AlertTriangle, color: 'bg-red-50 text-red-600' },
  ];

  return (
    <div className="space-y-6">
      <div className="rounded-3xl bg-linear-to-r from-brand-orange to-brand-orange-dark text-white p-6 flex items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold">Admin Dashboard</h1>
          <p className="text-xs text-white/90 mt-1">Live Overview • Kitchen &amp; Delivery Operations</p>
        </div>
        <button type="button" onClick={() => navigate('/admin/notifications')} className="px-4 py-2 rounded-xl bg-white/20 hover:bg-white/30 text-xs font-semibold inline-flex items-center gap-1.5 cursor-pointer">
          <Bell className="w-4 h-4" />
          <span>Broadcast &amp; Alerts</span>
        </button>
      </div>

      {error && (
        <div className="p-3 rounded-2xl bg-red-50 border border-red-200 text-xs font-medium text-red-700">
          {error}
        </div>
      )}

      {/* Period Selector */}
      <div className="inline-flex p-1 rounded-2xl bg-gray-200/70">
        {(['today', 'week', 'month', 'year'] as const).map((p) => (
          <button
            key={p}
            type="button"
            onClick={() => setPeriod(p)}
            className={`px-3.5 py-1.5 rounded-xl text-xs font-semibold capitalize cursor-pointer ${
              period === p ? 'bg-white text-ink-primary shadow-xs' : 'text-ink-secondary'
            }`}
          >
            {p}
          </button>
        ))}
      </div>

      <div className="grid grid-cols-2 lg:grid-cols-5 gap-3">
        {kpis.map((kpi) => {
          const Icon = kpi.icon;
          return (
            <div key={kpi.label} className="bg-surface-card rounded-2xl border border-gray-200 p-4 space-y-2">
              <div className={`w-9 h-9 rounded-xl ${kpi.color} flex items-center justify-center`}>
                <Icon className="w-4 h-4" />
              </div>
              <p className="text-xs text-ink-muted">{kpi.label}</p>
              <p className="text-xl font-bold text-ink-primary">{loading ? '...' : kpi.value}</p>
            </div>
          );
        })}
      </div>

      {/* Live Order Summary */}
      <div className="bg-surface-card rounded-3xl border border-gray-200 p-5 space-y-3">
        <h2 className="text-base font-bold text-ink-primary">Live Order Summary</h2>
        <div className="grid grid-cols-2 sm:grid-cols-4 gap-3 text-center">
          <div className="p-3 rounded-2xl bg-gray-50">
            <p className="text-xs text-ink-muted">All Time</p>
            <p className="text-lg font-bold text-ink-primary">{counts.total}</p>
          </div>
          <div className="p-3 rounded-2xl bg-amber-50">
            <p className="text-xs text-amber-700">Pending</p>
            <p className="text-lg font-bold text-amber-700">{counts.pending}</p>
          </div>
          <div className="p-3 rounded-2xl bg-blue-50">
            <p className="text-xs text-blue-700">Active</p>
            <p className="text-lg font-bold text-blue-700">{counts.active}</p>
          </div>
          <div className="p-3 rounded-2xl bg-green-50">
            <p className="text-xs text-admin-green-dark">Completed</p>
            <p className="text-lg font-bold text-admin-green-dark">{counts.completed}</p>
          </div>
        </div>
      </div>

      {/* Revenue Graph */}
      <div className="bg-surface-card rounded-3xl border border-gray-200 p-6 space-y-4">
        <div className="flex items-center justify-between">
          <div>
            <h2 className="text-base font-bold text-ink-primary">Revenue Insights ({period})</h2>
            <p className="text-xs text-ink-muted">Delivered &amp; completed orders</p>
          </div>
          <TrendingUp className="w-5 h-5 text-admin-green-dark" />
        </div>

        {analytics.revenue_graph.length === 0 ? (
          <p className="text-xs text-ink-muted py-6 text-center">No revenue data for this period.</p>
        ) : (
          <div className="h-52 flex items-end justify-between gap-2 sm:gap-4 pt-4">
            {analytics.revenue_graph.map((point) => {
              const val = Number(point.value) || 0;
              const heightPct = Math.round((val / maxRevenue) * 100);
              return (
                <div key={point.label} className="flex-1 flex flex-col items-center gap-2 h-full justify-end">
                  <span className="text-[10px] font-semibold text-ink-secondary">
                    ₹{val >= 1000 ? `${Math.round(val / 1000)}k` : val}
                  </span>
                  <div className="w-full max-w-10 bg-gray-100 rounded-t-xl h-36 flex items-end overflow-hidden">
                    <div className="w-full bg-brand-orange rounded-t-xl transition-all" style={{ height: `${heightPct}%` }} />
                  </div>
                  <span className="text-xs font-medium text-ink-muted truncate max-w-full">{point.label}</span>
                </div>
              );
            })}
          </div>
        )}
      </div>
    </div>
  );
};
