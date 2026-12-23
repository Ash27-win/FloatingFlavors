import React, { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { CalendarCheck, ChevronRight, MapPin, Package } from 'lucide-react';
import { useSession } from '../../context/SessionContext';
import { userFeaturesApi } from '../../services/userFeaturesApi';
import type { Booking, Order } from '../../types';

export const UserOrdersPage: React.FC = () => {
  const navigate = useNavigate();
  const { user } = useSession();
  const [tab, setTab] = useState<'FOOD' | 'CATERING'>('FOOD');
  const [orders, setOrders] = useState<Order[]>([]);
  const [bookings, setBookings] = useState<Booking[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    setLoading(true);
    Promise.all([
      user?.id
        ? userFeaturesApi
            .getOrders(user.id)
            .then((res) => setOrders(res.data ?? res.orders ?? []))
            .catch(() => setOrders([]))
        : Promise.resolve(),
      user?.id
        ? userFeaturesApi
            .getAllBookings()
            .then(async (res) => {
              const all = res.data ?? [];
              const mine = all.filter((b) => Number(b.user_id) === Number(user.id));
              if (mine.length > 0) {
                setBookings(
                  mine.map((b) => ({
                    ...b,
                    id: Number(b.id ?? b.booking_id ?? 0),
                  }))
                );
                return;
              }
              const activeRes = await userFeaturesApi.getUserActiveBooking(user.id);
              if (activeRes.data) {
                const normalizedId = Number(activeRes.data.id ?? activeRes.data.booking_id ?? 0);
                setBookings([{ ...activeRes.data, id: normalizedId }]);
              } else {
                setBookings([]);
              }
            })
            .catch(() => setBookings([]))
        : Promise.resolve(),
    ]).finally(() => setLoading(false));
  }, [user?.id]);

  return (
    <div className="space-y-5">
      <div>
        <h1 className="text-2xl font-bold text-ink-primary">My Orders</h1>
        <p className="text-sm text-ink-secondary">Track active deliveries and review past bookings</p>
      </div>

      <div className="inline-flex p-1 rounded-2xl bg-gray-200/70">
        {(['FOOD', 'CATERING'] as const).map((t) => (
          <button
            key={t}
            type="button"
            onClick={() => setTab(t)}
            className={`px-4 py-2 rounded-xl text-xs font-semibold transition-colors cursor-pointer ${
              tab === t ? 'bg-white text-ink-primary shadow-xs' : 'text-ink-secondary'
            }`}
          >
            {t === 'FOOD' ? 'Food Orders' : 'Catering Bookings'}
          </button>
        ))}
      </div>

      {loading ? (
        <div className="p-8 text-center text-sm text-ink-muted">Loading orders...</div>
      ) : tab === 'FOOD' ? (
        orders.length === 0 ? (
          <div className="p-8 text-center text-sm text-ink-muted bg-surface-card rounded-2xl border border-gray-200">
            No food orders yet.
          </div>
        ) : (
          <div className="space-y-3">
            {orders.map((order) => (
              <div key={order.id} className="bg-surface-card rounded-2xl border border-gray-200 p-4 sm:p-5 flex flex-col sm:flex-row sm:items-center justify-between gap-4">
                <div className="space-y-1">
                  <div className="flex items-center gap-2.5">
                    <Package className="w-4 h-4 text-brand-orange" />
                    <span className="font-bold text-ink-primary">Order #{order.id}</span>
                    <span className="px-2.5 py-0.5 rounded-full text-[11px] font-bold bg-orange-50 text-brand-orange">
                      {order.status.replace(/_/g, ' ')}
                    </span>
                  </div>
                  <p className="text-xs text-ink-secondary">{order.delivery_address}</p>
                  <p className="text-xs text-ink-muted">
                    {order.items?.map((i) => `${i.qty}× ${i.name}`).join(', ')} {order.time_ago ? `• ${order.time_ago}` : ''}
                  </p>
                </div>

                <div className="flex items-center gap-2 sm:shrink-0">
                  <span className="text-base font-bold text-ink-primary mr-2">₹{order.amount}</span>
                  {order.status === 'OUT_FOR_DELIVERY' && (
                    <button
                      type="button"
                      onClick={() => navigate(`/user/tracking/${order.id}/INDIVIDUAL`)}
                      className="px-3.5 py-2 rounded-xl bg-accent-teal text-white text-xs font-semibold inline-flex items-center gap-1 cursor-pointer"
                    >
                      <MapPin className="w-3.5 h-3.5" />
                      <span>Track</span>
                    </button>
                  )}
                  <button
                    type="button"
                    onClick={() => navigate(`/user/orders/${order.id}`)}
                    className="px-3.5 py-2 rounded-xl bg-gray-100 hover:bg-gray-200 text-ink-primary text-xs font-semibold inline-flex items-center gap-1 cursor-pointer"
                  >
                    <span>Details</span>
                    <ChevronRight className="w-3.5 h-3.5" />
                  </button>
                </div>
              </div>
            ))}
          </div>
        )
      ) : bookings.length === 0 ? (
        <div className="p-8 text-center text-sm text-ink-muted bg-surface-card rounded-2xl border border-gray-200">
          No catering bookings found.
        </div>
      ) : (
        <div className="space-y-3">
          {bookings.map((booking, idx) => {
            const bid = booking.id || (booking as Booking & { booking_id?: number }).booking_id || idx;
            return (
            <div key={bid} className="bg-surface-card rounded-2xl border border-gray-200 p-4 sm:p-5 flex flex-col sm:flex-row sm:items-center justify-between gap-4">
              <div className="space-y-1">
                <div className="flex items-center gap-2.5">
                  <CalendarCheck className="w-4 h-4 text-catering-purple" />
                  <span className="font-bold text-ink-primary">{booking.event_name ?? booking.company_name}</span>
                  <span className="px-2.5 py-0.5 rounded-full text-[11px] font-bold bg-green-50 text-admin-green-dark">
                    {booking.status}
                  </span>
                </div>
                <p className="text-xs text-ink-secondary">
                  {booking.event_type ?? booking.booking_type} • {booking.people_count ?? booking.employee_count ?? 0} guests • {booking.event_date ?? 'TBD'}
                </p>
              </div>
              <div className="flex items-center gap-3">
                {booking.total_amount !== undefined && (
                  <span className="text-base font-bold text-ink-primary">₹{booking.total_amount.toLocaleString('en-IN')}</span>
                )}
                <button type="button" onClick={() => navigate(`/user/booking/${bid}/menu`)} className="px-3.5 py-2 rounded-xl bg-purple-50 text-catering-purple text-xs font-semibold cursor-pointer">
                  View Menu
                </button>
              </div>
            </div>
            );
          })}
        </div>
      )}
    </div>
  );
};
