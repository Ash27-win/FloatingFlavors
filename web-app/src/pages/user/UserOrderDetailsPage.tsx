import React, { useEffect, useState } from 'react';
import { useNavigate, useParams } from 'react-router-dom';
import { ArrowLeft, MapPin, Printer } from 'lucide-react';
import { userFeaturesApi } from '../../services/userFeaturesApi';
import type { Order } from '../../types';

export const UserOrderDetailsPage: React.FC = () => {
  const { orderId = '' } = useParams();
  const navigate = useNavigate();

  const [order, setOrder] = useState<Order | null>(null);
  const [loading, setLoading] = useState(true);
  const isNumericId = /^\d+$/.test(orderId);

  useEffect(() => {
    if (!orderId) return;
    setLoading(true);
    userFeaturesApi
      .getOrderDetail(orderId)
      .then((res) => setOrder(res.data ?? null))
      .catch(() => setOrder(null))
      .finally(() => setLoading(false));
  }, [orderId]);

  return (
    <div className="max-w-2xl mx-auto space-y-5">
      <div className="flex items-center justify-between gap-3">
        <div className="flex items-center gap-3">
          <button type="button" onClick={() => navigate(-1)} className="p-2 rounded-xl bg-white border border-gray-200 hover:bg-gray-50 cursor-pointer">
            <ArrowLeft className="w-4 h-4" />
          </button>
          <div>
            <h1 className="text-xl font-bold text-ink-primary">Order #{orderId}</h1>
            <p className="text-xs text-ink-secondary">{order?.time_ago ?? order?.created_at ?? ''}</p>
          </div>
        </div>

        <button type="button" onClick={() => window.print()} className="inline-flex items-center gap-1.5 px-3.5 py-2 rounded-xl bg-white border border-gray-200 hover:bg-gray-50 text-xs font-semibold cursor-pointer">
          <Printer className="w-4 h-4" />
          <span>Invoice PDF</span>
        </button>
      </div>

      {loading ? (
        <div className="p-8 text-center text-sm text-ink-muted">Loading order details...</div>
      ) : !order ? (
        <div className="p-8 text-center text-sm text-ink-muted bg-surface-card rounded-3xl border border-gray-200">
          Order details not found.
        </div>
      ) : (
        <div className="bg-surface-card rounded-3xl border border-gray-200 p-6 space-y-5">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-xs text-ink-muted">Order Status</p>
              <p className="text-sm font-bold text-brand-orange mt-0.5">{order.status.replace(/_/g, ' ')}</p>
            </div>
            {isNumericId && (
              <button type="button" onClick={() => navigate(`/user/tracking/${orderId}/INDIVIDUAL`)} className="px-4 py-2 rounded-xl bg-accent-teal text-white text-xs font-semibold inline-flex items-center gap-1.5 cursor-pointer">
                <MapPin className="w-3.5 h-3.5" />
                <span>Live Track</span>
              </button>
            )}
          </div>

          <div className="p-3.5 rounded-2xl bg-gray-50 text-xs space-y-1">
            <p className="font-semibold text-ink-primary">Delivery Address</p>
            <p className="text-ink-secondary">{order.delivery_address || 'Not provided'}</p>
          </div>

          <div className="divide-y divide-gray-100">
            {(order.items ?? []).map((item) => (
              <div key={item.name} className="py-3 flex justify-between text-sm">
                <span>{item.qty}× {item.name}</span>
                {item.price ? <span className="font-semibold">₹{item.price * item.qty}</span> : null}
              </div>
            ))}
          </div>

          <div className="pt-3 border-t border-gray-100 flex justify-between text-base font-bold">
            <span>Total Paid</span>
            <span className="text-ink-primary">₹{order.amount}</span>
          </div>
        </div>
      )}
    </div>
  );
};
