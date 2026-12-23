import React, { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { Bike, CheckCircle2, IndianRupee, MapPin, Navigation, Power } from 'lucide-react';
import { useSession } from '../../context/SessionContext';
import { deliveryApi } from '../../services/deliveryApi';
import type { Order } from '../../types';

export const DeliveryDashboardPage: React.FC = () => {
  const navigate = useNavigate();
  const { user } = useSession();

  const partnerId = user?.id ?? 0;
  const [isOnline, setIsOnline] = useState(true);
  const [earnings, setEarnings] = useState({ total_earnings: 0, total_deliveries: 0 });
  const [activeOrder, setActiveOrder] = useState<Order | null>(null);
  const [upcomingOrders, setUpcomingOrders] = useState<Order[]>([]);
  const [loading, setLoading] = useState(true);
  const [acceptError, setAcceptError] = useState<string | null>(null);

  useEffect(() => {
    if (!partnerId) return;
    setLoading(true);
    Promise.all([
      deliveryApi
        .getDashboard(partnerId)
        .then((res) => {
          if (!res.success) return;
          setActiveOrder(res.active_order ?? null);
          setUpcomingOrders(res.upcoming_orders ?? []);
        })
        .catch(() => {
          setActiveOrder(null);
          setUpcomingOrders([]);
        }),
      deliveryApi
        .getDriverEarnings(partnerId)
        .then((res) => {
          if (res.success) {
            setEarnings({
              total_earnings: Number(res.total_earnings) || 0,
              total_deliveries: Number(res.total_deliveries) || 0,
            });
          }
        })
        .catch(() => {}),
    ]).finally(() => setLoading(false));
  }, [partnerId]);

  const handleAccept = async (order: Order) => {
    if (!partnerId) return;
    setAcceptError(null);
    try {
      let accepted = false;
      const acceptRes = await deliveryApi.acceptOrder(Number(order.id), partnerId);
      if (acceptRes.success) {
        accepted = true;
      } else {
        // Fallback when order is already assigned to this delivery partner in CONFIRMED state
        const statusRes = await deliveryApi.updateOrderStatus(Number(order.id), 'OUT_FOR_DELIVERY', partnerId);
        accepted = Boolean(statusRes.success);
        if (!accepted) {
          setAcceptError(statusRes.message || acceptRes.message || 'Could not accept order.');
          return;
        }
      }

      if (accepted) {
        setActiveOrder({ ...order, status: 'OUT_FOR_DELIVERY' });
        setUpcomingOrders((prev) => prev.filter((o) => o.id !== order.id));
        navigate(`/delivery/tracking/${order.id}`);
      }
    } catch (err) {
      setAcceptError(err instanceof Error ? err.message : 'Failed to accept order.');
    }
  };

  return (
    <div className="space-y-6">
      <div className="bg-surface-card rounded-3xl border border-gray-200 p-5 flex items-center justify-between gap-4">
        <div className="flex items-center gap-3.5">
          <div className={`w-11 h-11 rounded-2xl flex items-center justify-center ${isOnline ? 'bg-teal-50 text-accent-teal' : 'bg-gray-100 text-ink-muted'}`}>
            <Power className="w-5 h-5" />
          </div>
          <div>
            <h1 className="text-lg font-bold text-ink-primary">
              {isOnline ? 'You are Online' : 'You are Offline'}
            </h1>
            <p className="text-xs text-ink-secondary">
              {isOnline ? 'Ready to accept nearby deliveries' : 'Toggle online to receive order requests'}
            </p>
          </div>
        </div>
        <button
          type="button"
          onClick={() => setIsOnline((v) => !v)}
          className={`px-4 py-2 rounded-xl text-xs font-semibold cursor-pointer ${
            isOnline ? 'bg-accent-teal text-white' : 'bg-gray-200 text-ink-primary'
          }`}
        >
          {isOnline ? 'Go Offline' : 'Go Online'}
        </button>
      </div>

      <div className="grid grid-cols-2 gap-4">
        <div className="bg-surface-card rounded-2xl border border-gray-200 p-4 flex items-center gap-3">
          <div className="w-10 h-10 rounded-xl bg-green-50 text-admin-green-dark flex items-center justify-center">
            <IndianRupee className="w-5 h-5" />
          </div>
          <div>
            <p className="text-xs text-ink-muted">Total Earnings</p>
            <p className="text-xl font-bold text-ink-primary">₹{Math.round(earnings.total_earnings).toLocaleString('en-IN')}</p>
          </div>
        </div>
        <div className="bg-surface-card rounded-2xl border border-gray-200 p-4 flex items-center gap-3">
          <div className="w-10 h-10 rounded-xl bg-teal-50 text-accent-teal flex items-center justify-center">
            <Bike className="w-5 h-5" />
          </div>
          <div>
            <p className="text-xs text-ink-muted">Completed Trips</p>
            <p className="text-xl font-bold text-ink-primary">{earnings.total_deliveries}</p>
          </div>
        </div>
      </div>

      {activeOrder && (
        <div className="rounded-3xl bg-linear-to-r from-accent-teal to-teal-700 text-white p-6 space-y-4 shadow-sm">
          <div className="flex items-center justify-between">
            <span className="text-xs font-semibold uppercase tracking-wider bg-white/20 px-2.5 py-1 rounded-full">
              Active Delivery #{activeOrder.id}
            </span>
            <span className="text-sm font-bold">₹{activeOrder.amount}</span>
          </div>
          <div>
            <h2 className="text-lg font-bold">{activeOrder.customer_name}</h2>
            <p className="text-xs text-white/85 flex items-center gap-1 mt-1">
              <MapPin className="w-3.5 h-3.5" />
              {activeOrder.delivery_address || 'See order details for address'}
            </p>
          </div>
          <div className="flex flex-wrap gap-2.5">
            <button type="button" onClick={() => navigate(`/delivery/tracking/${activeOrder.id}`)} className="px-4 py-2 rounded-xl bg-white text-accent-teal text-xs font-bold inline-flex items-center gap-1.5 cursor-pointer">
              <Navigation className="w-3.5 h-3.5" />
              <span>Live Tracking</span>
            </button>
            <button type="button" onClick={() => navigate(`/delivery/orders/${activeOrder.id}`)} className="px-4 py-2 rounded-xl bg-white/20 hover:bg-white/30 text-white text-xs font-semibold cursor-pointer">
              Order Details
            </button>
          </div>
        </div>
      )}

      <div className="space-y-3">
        <h2 className="text-lg font-bold text-ink-primary">Upcoming Orders</h2>
        {acceptError && (
          <div className="p-3 rounded-xl bg-red-50 border border-red-200 text-xs font-medium text-red-700">
            {acceptError}
          </div>
        )}
        {loading ? (
          <div className="p-8 text-center text-sm text-ink-muted">Loading delivery queue...</div>
        ) : upcomingOrders.length === 0 ? (
          <div className="p-8 text-center text-sm text-ink-muted bg-surface-card rounded-2xl border border-gray-200">
            No upcoming orders in your queue right now.
          </div>
        ) : (
          upcomingOrders.map((order) => (
            <div key={order.id} className="bg-surface-card rounded-2xl border border-gray-200 p-4 flex flex-col sm:flex-row sm:items-center justify-between gap-4">
              <div className="space-y-1">
                <div className="flex items-center gap-2">
                  <span className="font-bold text-ink-primary">Order #{order.id}</span>
                  {order.distance && <span className="text-xs text-ink-muted">• {order.distance}</span>}
                </div>
                <p className="text-xs text-ink-secondary">{order.customer_name} {order.delivery_address ? `• ${order.delivery_address}` : ''}</p>
              </div>
              <div className="flex items-center gap-2">
                <span className="text-base font-bold text-ink-primary mr-2">₹{order.amount}</span>
                <button type="button" onClick={() => navigate(`/delivery/orders/${order.id}`)} className="px-3 py-1.5 rounded-xl bg-gray-100 text-xs font-semibold cursor-pointer">
                  Details
                </button>
                <button type="button" onClick={() => void handleAccept(order)} className="px-3.5 py-1.5 rounded-xl bg-accent-teal text-white text-xs font-semibold inline-flex items-center gap-1 cursor-pointer">
                  <CheckCircle2 className="w-3.5 h-3.5" />
                  <span>Accept</span>
                </button>
              </div>
            </div>
          ))
        )}
      </div>
    </div>
  );
};
