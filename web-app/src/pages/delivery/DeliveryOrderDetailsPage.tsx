import React, { useEffect, useState } from 'react';
import { useNavigate, useParams } from 'react-router-dom';
import { ArrowLeft, MapPin, Navigation, Phone } from 'lucide-react';
import { useSession } from '../../context/SessionContext';
import { deliveryApi } from '../../services/deliveryApi';
import type { Order } from '../../types';

export const DeliveryOrderDetailsPage: React.FC = () => {
  const { orderId = '' } = useParams();
  const navigate = useNavigate();
  const { user } = useSession();

  const [order, setOrder] = useState<Order | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const numericId = Number(orderId);
    if (!numericId) return;
    setLoading(true);
    deliveryApi
      .getOrderDetails(numericId)
      .then((res) => setOrder(res.data ?? null))
      .catch(() => setOrder(null))
      .finally(() => setLoading(false));
  }, [orderId]);

  const handleStartDelivery = async () => {
    if (!user?.id) return;
    await deliveryApi.updateOrderStatus(Number(orderId), 'OUT_FOR_DELIVERY', user.id).catch(() => {});
    navigate(`/delivery/tracking/${orderId}`);
  };

  return (
    <div className="max-w-2xl mx-auto space-y-5">
      <div className="flex items-center gap-3">
        <button type="button" onClick={() => navigate(-1)} className="p-2 rounded-xl bg-white border border-gray-200 hover:bg-gray-50 cursor-pointer">
          <ArrowLeft className="w-4 h-4" />
        </button>
        <div>
          <h1 className="text-xl font-bold text-ink-primary">Delivery Order #{orderId}</h1>
          <p className="text-xs text-ink-secondary">{order?.time_ago ?? order?.created_at ?? ''}</p>
        </div>
      </div>

      {loading ? (
        <div className="p-8 text-center text-sm text-ink-muted">Loading order details...</div>
      ) : !order ? (
        <div className="p-8 text-center text-sm text-ink-muted bg-surface-card rounded-3xl border border-gray-200">
          Order details not found.
        </div>
      ) : (
        <div className="bg-surface-card rounded-3xl border border-gray-200 p-6 space-y-5">
          <div className="flex items-center justify-between gap-4">
            <div>
              <p className="text-xs text-ink-muted">Customer</p>
              <h2 className="text-base font-bold text-ink-primary">{order.customer_name}</h2>
            </div>
            {order.customer_phone && (
              <a href={`tel:${order.customer_phone}`} className="px-3.5 py-2 rounded-xl bg-teal-50 text-accent-teal text-xs font-semibold inline-flex items-center gap-1.5">
                <Phone className="w-3.5 h-3.5" />
                <span>Call Customer</span>
              </a>
            )}
          </div>

          <div className="p-3.5 rounded-2xl bg-gray-50 flex items-start gap-2.5 text-xs">
            <MapPin className="w-4 h-4 text-accent-teal shrink-0 mt-0.5" />
            <div>
              <p className="font-bold text-ink-primary">Drop-off Address</p>
              <p className="text-ink-secondary mt-0.5">{order.delivery_address || 'Not provided'}</p>
            </div>
          </div>

          <div className="divide-y divide-gray-100">
            {(order.items ?? []).map((item) => (
              <div key={item.name} className="py-2.5 flex justify-between text-sm">
                <span>{item.qty}× {item.name}</span>
                {item.price ? <span className="font-semibold">₹{item.price * item.qty}</span> : null}
              </div>
            ))}
          </div>

          <div className="pt-2 border-t border-gray-100 flex justify-between text-base font-bold">
            <span>Order Total</span>
            <span>₹{order.amount}</span>
          </div>

          <button type="button" onClick={() => void handleStartDelivery()} className="w-full py-3 rounded-xl bg-accent-teal hover:bg-teal-700 text-white font-semibold text-sm inline-flex items-center justify-center gap-2 cursor-pointer">
            <Navigation className="w-4 h-4" />
            <span>Start Live Navigation</span>
          </button>
        </div>
      )}
    </div>
  );
};
