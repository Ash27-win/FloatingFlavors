import React, { useEffect, useMemo, useState } from 'react';
import { CalendarCheck, Check, Eye, Search, X } from 'lucide-react';
import { adminApi } from '../../services/adminApi';
import type { Booking, Order } from '../../types';

const STATUS_TABS = ['ALL', 'PENDING', 'CONFIRMED', 'PREPARING', 'OUT_FOR_DELIVERY', 'DELIVERED', 'REJECTED'];

type DetailedOrder = Order & { reject_reason?: string; payment_method?: string; txn_id?: string };

export const AdminOrdersPage: React.FC = () => {
  const [section, setSection] = useState<'ORDERS' | 'BOOKINGS'>('ORDERS');
  const [orders, setOrders] = useState<Order[]>([]);
  const [bookings, setBookings] = useState<(Booking & { booking_id?: number })[]>([]);
  const [loading, setLoading] = useState(true);
  const [statusFilter, setStatusFilter] = useState('ALL');
  const [query, setQuery] = useState('');
  const [rejectingOrderId, setRejectingOrderId] = useState<string | null>(null);
  const [rejectReason, setRejectReason] = useState('');
  const [detailOrder, setDetailOrder] = useState<DetailedOrder | null>(null);

  useEffect(() => {
    setLoading(true);
    adminApi
      .getOrdersServer(query, statusFilter)
      .then((res) => setOrders(res.data ?? res.orders ?? []))
      .catch(() => setOrders([]))
      .finally(() => setLoading(false));
  }, [query, statusFilter]);

  useEffect(() => {
    adminApi
      .getEventBookings()
      .then((res) => setBookings((res.data ?? res.bookings ?? []) as (Booking & { booking_id?: number })[]))
      .catch(() => setBookings([]));
  }, []);

  const filteredOrders = useMemo(() => {
    return orders.filter((o) => {
      const statusOk = statusFilter === 'ALL' || o.status.toUpperCase() === statusFilter;
      const qOk =
        !query.trim() ||
        String(o.id).includes(query) ||
        o.customer_name.toLowerCase().includes(query.toLowerCase());
      return statusOk && qOk;
    });
  }, [orders, statusFilter, query]);

  const updateOrderStatus = (id: string, status: string, reason?: string) => {
    setOrders((prev) => prev.map((o) => (o.id === id ? { ...o, status } : o)));
    void adminApi.updateOrderStatus(id, status, reason).catch(() => {});
  };

  const openOrderDetail = async (order: Order) => {
    setDetailOrder(order);
    try {
      const res = await adminApi.getOrderDetail(order.id);
      if (res.success && res.data) setDetailOrder(res.data);
    } catch {
      // keep summary
    }
  };

  const updateBooking = (id: number, status: string) => {
    setBookings((prev) => prev.map((b) => ((b.id ?? b.booking_id) === id ? { ...b, status } : b)));
    void adminApi.updateBookingStatus(id, status).catch(() => {});
  };

  const confirmReject = (e: React.FormEvent) => {
    e.preventDefault();
    if (!rejectingOrderId) return;
    updateOrderStatus(rejectingOrderId, 'REJECTED', rejectReason.trim());
    setRejectingOrderId(null);
    setRejectReason('');
  };

  return (
    <div className="space-y-5">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
        <div>
          <h1 className="text-2xl font-bold text-ink-primary">Orders &amp; Bookings</h1>
          <p className="text-sm text-ink-secondary">Manage live food orders and catering requests</p>
        </div>

        <div className="inline-flex p-1 rounded-2xl bg-gray-200/70 self-start">
          {(['ORDERS', 'BOOKINGS'] as const).map((s) => (
            <button
              key={s}
              type="button"
              onClick={() => setSection(s)}
              className={`px-4 py-1.5 rounded-xl text-xs font-semibold cursor-pointer ${
                section === s ? 'bg-white text-ink-primary shadow-xs' : 'text-ink-secondary'
              }`}
            >
              {s === 'ORDERS' ? 'Food Orders' : 'Catering Bookings'}
            </button>
          ))}
        </div>
      </div>

      {section === 'ORDERS' ? (
        <>
          <div className="relative">
            <Search className="w-4 h-4 text-ink-muted absolute left-3.5 top-1/2 -translate-y-1/2" />
            <input type="text" value={query} onChange={(e) => setQuery(e.target.value)} placeholder="Search orders by ID or customer..." className="w-full pl-10 pr-4 py-2.5 rounded-2xl bg-surface-card border border-gray-200 text-sm" />
          </div>

          <div className="flex gap-2 overflow-x-auto pb-1">
            {STATUS_TABS.map((st) => (
              <button
                key={st}
                type="button"
                onClick={() => setStatusFilter(st)}
                className={`px-3.5 py-1.5 rounded-full text-xs font-semibold border whitespace-nowrap cursor-pointer ${
                  statusFilter === st ? 'bg-brand-orange text-white border-brand-orange' : 'bg-white text-ink-secondary border-gray-200'
                }`}
              >
                {st.replace(/_/g, ' ')}
              </button>
            ))}
          </div>

          {loading ? (
            <div className="p-8 text-center text-sm text-ink-muted">Loading orders...</div>
          ) : filteredOrders.length === 0 ? (
            <div className="p-8 text-center text-sm text-ink-muted bg-surface-card rounded-2xl border border-gray-200">
              No orders found.
            </div>
          ) : (
            <div className="space-y-3">
              {filteredOrders.map((order) => (
                <div key={order.id} className="bg-surface-card rounded-2xl border border-gray-200 p-4 flex flex-col sm:flex-row sm:items-center justify-between gap-4">
                  <div className="space-y-1">
                    <div className="flex items-center gap-2">
                      <span className="font-bold text-ink-primary">#{order.id}</span>
                      <span className="text-sm font-medium text-ink-secondary">• {order.customer_name}</span>
                      <span className="px-2.5 py-0.5 rounded-full text-[11px] font-bold bg-orange-50 text-brand-orange">
                        {order.status.replace(/_/g, ' ')}
                      </span>
                    </div>
                    <p className="text-xs text-ink-muted">{order.delivery_address}</p>
                  </div>

                  <div className="flex flex-wrap items-center gap-2">
                    <span className="text-base font-bold text-ink-primary mr-2">₹{order.amount}</span>
                    <button type="button" onClick={() => void openOrderDetail(order)} className="px-3 py-1.5 rounded-xl bg-gray-100 text-ink-primary text-xs font-semibold inline-flex items-center gap-1 cursor-pointer">
                      <Eye className="w-3.5 h-3.5" />
                      <span>View</span>
                    </button>
                    <button type="button" onClick={() => updateOrderStatus(order.id, 'CONFIRMED')} className="px-3 py-1.5 rounded-xl bg-admin-green-dark text-white text-xs font-semibold inline-flex items-center gap-1 cursor-pointer">
                      <Check className="w-3.5 h-3.5" />
                      <span>Confirm</span>
                    </button>
                    <button type="button" onClick={() => setRejectingOrderId(order.id)} className="px-3 py-1.5 rounded-xl bg-red-50 text-red-700 text-xs font-semibold inline-flex items-center gap-1 cursor-pointer">
                      <X className="w-3.5 h-3.5" />
                      <span>Reject</span>
                    </button>
                  </div>
                </div>
              ))}
            </div>
          )}
        </>
      ) : bookings.length === 0 ? (
        <div className="p-8 text-center text-sm text-ink-muted bg-surface-card rounded-2xl border border-gray-200">
          No catering bookings found.
        </div>
      ) : (
        <div className="space-y-3">
          {bookings.map((b) => {
            const bid = Number(b.id ?? b.booking_id ?? 0);
            return (
              <div key={bid} className="bg-surface-card rounded-2xl border border-gray-200 p-4 flex flex-col sm:flex-row sm:items-center justify-between gap-4">
                <div className="space-y-1">
                  <div className="flex items-center gap-2">
                    <CalendarCheck className="w-4 h-4 text-catering-purple" />
                    <span className="font-bold text-ink-primary">#{bid} • {b.event_name ?? b.company_name}</span>
                    <span className="px-2.5 py-0.5 rounded-full text-[11px] font-bold bg-purple-50 text-catering-purple">
                      {b.status}
                    </span>
                  </div>
                  <p className="text-xs text-ink-secondary">
                    {b.booking_type} • {b.people_count ?? b.employee_count ?? 0} guests
                  </p>
                </div>
                <div className="flex items-center gap-2">
                  <button type="button" onClick={() => updateBooking(bid, 'APPROVED')} className="px-3 py-1.5 rounded-xl bg-admin-green-dark text-white text-xs font-semibold cursor-pointer">
                    Approve
                  </button>
                  <button type="button" onClick={() => updateBooking(bid, 'REJECTED')} className="px-3 py-1.5 rounded-xl bg-red-50 text-red-700 text-xs font-semibold cursor-pointer">
                    Reject
                  </button>
                </div>
              </div>
            );
          })}
        </div>
      )}

      {/* Order Detail Modal */}
      {detailOrder && (
        <div className="fixed inset-0 z-50 bg-black/50 flex items-center justify-center p-4">
          <div className="bg-white rounded-3xl max-w-lg w-full p-6 space-y-4">
            <div className="flex items-center justify-between">
              <h2 className="text-lg font-bold text-ink-primary">Order #{detailOrder.id}</h2>
              <button type="button" onClick={() => setDetailOrder(null)} className="p-1.5 rounded-xl hover:bg-gray-100 cursor-pointer">
                <X className="w-4 h-4" />
              </button>
            </div>
            <div className="text-xs space-y-1 text-ink-secondary">
              <p><strong className="text-ink-primary">Customer:</strong> {detailOrder.customer_name} {detailOrder.customer_phone ? `(${detailOrder.customer_phone})` : ''}</p>
              <p><strong className="text-ink-primary">Address:</strong> {detailOrder.delivery_address || 'N/A'}</p>
              <p><strong className="text-ink-primary">Status:</strong> {detailOrder.status}</p>
              {detailOrder.payment_method && (
                <p><strong className="text-ink-primary">Payment:</strong> {detailOrder.payment_method} {detailOrder.txn_id ? `(${detailOrder.txn_id})` : ''}</p>
              )}
              {detailOrder.reject_reason && (
                <p className="text-red-600"><strong>Reject Reason:</strong> {detailOrder.reject_reason}</p>
              )}
            </div>
            <div className="divide-y divide-gray-100 border-t border-b border-gray-100 py-2">
              {(detailOrder.items ?? []).map((it) => (
                <div key={it.name} className="py-1.5 flex justify-between text-xs">
                  <span>{it.qty}× {it.name}</span>
                </div>
              ))}
            </div>
            <div className="flex justify-between items-center">
              <span className="font-bold text-base">Total: ₹{detailOrder.amount}</span>
              <div className="flex gap-2">
                <button type="button" onClick={() => { updateOrderStatus(detailOrder.id, 'PREPARING'); setDetailOrder(null); }} className="px-3 py-1.5 rounded-xl bg-amber-500 text-white text-xs font-semibold cursor-pointer">Preparing</button>
                <button type="button" onClick={() => { updateOrderStatus(detailOrder.id, 'OUT_FOR_DELIVERY'); setDetailOrder(null); }} className="px-3 py-1.5 rounded-xl bg-accent-teal text-white text-xs font-semibold cursor-pointer">Out for Delivery</button>
              </div>
            </div>
          </div>
        </div>
      )}

      {/* Reject Reason Modal */}
      {rejectingOrderId && (
        <div className="fixed inset-0 z-50 bg-black/50 flex items-center justify-center p-4">
          <form onSubmit={confirmReject} className="bg-white rounded-3xl max-w-md w-full p-6 space-y-4">
            <h2 className="text-lg font-bold text-ink-primary">Reject Order #{rejectingOrderId}</h2>
            <textarea required rows={3} value={rejectReason} onChange={(e) => setRejectReason(e.target.value)} placeholder="Enter reason for rejection..." className="w-full rounded-xl border border-gray-200 p-3 text-sm" />
            <div className="flex justify-end gap-2">
              <button type="button" onClick={() => setRejectingOrderId(null)} className="px-4 py-2 rounded-xl bg-gray-100 text-xs font-semibold cursor-pointer">Cancel</button>
              <button type="submit" className="px-4 py-2 rounded-xl bg-red-600 text-white text-xs font-semibold cursor-pointer">Confirm Reject</button>
            </div>
          </form>
        </div>
      )}
    </div>
  );
};
