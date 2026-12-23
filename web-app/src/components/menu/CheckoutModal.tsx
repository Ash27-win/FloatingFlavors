import React, { useEffect, useState } from 'react';
import { CheckCircle2, Crown, MapPin, X } from 'lucide-react';
import { useNavigate } from 'react-router-dom';
import { useCart } from '../../context/CartContext';
import { useSession } from '../../context/SessionContext';
import { userApi } from '../../services/userApi';
import { userFeaturesApi } from '../../services/userFeaturesApi';
import type { MembershipPlan, UserAddress } from '../../types';

interface CheckoutModalProps {
  open: boolean;
  onClose: () => void;
}

export const CheckoutModal: React.FC<CheckoutModalProps> = ({ open, onClose }) => {
  const navigate = useNavigate();
  const { user } = useSession();
  const { subtotal, clearCart } = useCart();

  const [addresses, setAddresses] = useState<UserAddress[]>([]);
  const [selectedAddressId, setSelectedAddressId] = useState<number>(0);
  const [suggestedPlan, setSuggestedPlan] = useState<MembershipPlan | null>(null);
  const [includeMembership, setIncludeMembership] = useState(false);
  const [paymentMethod, setPaymentMethod] = useState<'UPI' | 'CARD' | 'COD'>('UPI');
  const [placing, setPlacing] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (!open || !user?.id) return;
    setError(null);

    userFeaturesApi
      .getAddresses(user.id)
      .then((res) => {
        const list = res.data ?? [];
        setAddresses(list);
        if (list.length > 0) {
          const def = list.find((a) => Number(a.is_default) === 1) ?? list[0];
          setSelectedAddressId(def.id);
        }
      })
      .catch(() => setAddresses([]));

    userFeaturesApi
      .getMembership(user.id)
      .then((res) => {
        const active = res.currentPlan ?? res.active_membership;
        const list = res.availablePlans ?? res.plans ?? [];
        if (!active && list.length > 0) {
          setSuggestedPlan(list[0]);
        } else {
          setSuggestedPlan(null);
        }
      })
      .catch(() => setSuggestedPlan(null));
  }, [open, user?.id]);

  if (!open) return null;

  const membershipFee = includeMembership && suggestedPlan ? Number(suggestedPlan.price) || 0 : 0;
  const finalTotal = subtotal + membershipFee;

  const handlePlaceOrder = async () => {
    if (!user?.id || !selectedAddressId) return;
    setPlacing(true);
    setError(null);
    try {
      const res = await userApi.placeOrder({
        user_id: user.id,
        payment_method: paymentMethod,
        user_address_id: selectedAddressId,
        include_membership: includeMembership,
        membership_plan_id: suggestedPlan?.id ?? 0,
      });
      if (!res.success) {
        throw new Error(res.message || 'Failed to place order');
      }
      const txnId = res.order_id ? `ORD-${res.order_id}` : `FF-${Date.now()}`;
      clearCart();
      onClose();
      navigate(`/user/order-success/${txnId}/${paymentMethod}`);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Unable to place order');
    } finally {
      setPlacing(false);
    }
  };

  return (
    <div className="fixed inset-0 z-50 bg-black/50 backdrop-blur-xs flex items-end sm:items-center justify-center p-0 sm:p-4">
      <div className="bg-surface-bg w-full sm:max-w-lg max-h-[90vh] rounded-t-3xl sm:rounded-3xl overflow-hidden flex flex-col shadow-xl">
        <div className="p-5 bg-white border-b border-gray-100 flex items-center justify-between">
          <h2 className="text-lg font-bold text-ink-primary">Checkout</h2>
          <button type="button" onClick={onClose} aria-label="Close checkout" className="p-1.5 rounded-xl hover:bg-gray-100 text-ink-secondary cursor-pointer">
            <X className="w-5 h-5" />
          </button>
        </div>

        <div className="p-5 overflow-y-auto space-y-5 flex-1">
          {error && (
            <div className="p-3 rounded-xl bg-red-50 border border-red-200 text-xs font-medium text-red-700">
              {error}
            </div>
          )}

          <div className="space-y-2.5">
            <div className="flex items-center justify-between">
              <h3 className="text-sm font-bold text-ink-primary">Delivery Address</h3>
              <button type="button" onClick={() => { onClose(); navigate('/user/settings/addresses/add'); }} className="text-xs font-semibold text-brand-orange hover:underline cursor-pointer">
                + Add Address
              </button>
            </div>
            {addresses.length === 0 ? (
              <p className="text-xs text-red-600">No saved addresses found. Please add a delivery address first.</p>
            ) : (
              addresses.map((addr) => {
                const selected = addr.id === selectedAddressId;
                return (
                  <button
                    key={addr.id}
                    type="button"
                    onClick={() => setSelectedAddressId(addr.id)}
                    className={`w-full text-left p-3.5 rounded-2xl border transition-colors flex items-start gap-3 cursor-pointer ${
                      selected ? 'bg-brand-orange-soft/50 border-brand-orange' : 'bg-white border-gray-200 hover:bg-gray-50'
                    }`}
                  >
                    <MapPin className={`w-4 h-4 mt-0.5 shrink-0 ${selected ? 'text-brand-orange' : 'text-ink-muted'}`} />
                    <div className="flex-1 min-w-0">
                      <div className="flex items-center gap-2">
                        <span className="text-sm font-semibold text-ink-primary">{addr.label}</span>
                        {Number(addr.is_default) === 1 && (
                          <span className="text-[10px] font-semibold px-2 py-0.5 rounded-full bg-gray-100 text-ink-secondary">
                            Default
                          </span>
                        )}
                      </div>
                      <p className="text-xs text-ink-secondary mt-0.5">
                        {addr.house}, {addr.area}, {addr.city} - {addr.pincode}
                      </p>
                    </div>
                    {selected && <CheckCircle2 className="w-4 h-4 text-brand-orange shrink-0" />}
                  </button>
                );
              })
            )}
          </div>

          {suggestedPlan && (
            <div className="p-4 rounded-2xl bg-linear-to-r from-amber-50 to-orange-50 border border-amber-200 flex items-center justify-between gap-3">
              <div className="flex items-start gap-3">
                <div className="w-9 h-9 rounded-xl bg-amber-500 text-white flex items-center justify-center shrink-0">
                  <Crown className="w-4 h-4" />
                </div>
                <div>
                  <p className="text-sm font-bold text-ink-primary">Add {suggestedPlan.name}</p>
                  <p className="text-xs text-ink-secondary">
                    ₹{suggestedPlan.price} / {suggestedPlan.duration_days} days
                  </p>
                </div>
              </div>
              <input
                type="checkbox"
                checked={includeMembership}
                onChange={(e) => setIncludeMembership(e.target.checked)}
                className="w-5 h-5 rounded text-brand-orange focus:ring-brand-orange cursor-pointer"
              />
            </div>
          )}

          <div className="space-y-2.5">
            <h3 className="text-sm font-bold text-ink-primary">Payment Method</h3>
            <div className="grid grid-cols-3 gap-2">
              {(['UPI', 'CARD', 'COD'] as const).map((method) => (
                <button
                  key={method}
                  type="button"
                  onClick={() => setPaymentMethod(method)}
                  className={`py-2.5 rounded-xl text-xs font-semibold border cursor-pointer ${
                    paymentMethod === method ? 'bg-ink-primary text-white border-ink-primary' : 'bg-white text-ink-secondary border-gray-200'
                  }`}
                >
                  {method === 'COD' ? 'Cash on Delivery' : method}
                </button>
              ))}
            </div>
          </div>
        </div>

        <div className="p-5 bg-white border-t border-gray-100 space-y-3">
          <div className="flex items-center justify-between text-sm">
            <span className="text-ink-secondary">Total Payable</span>
            <span className="text-xl font-bold text-ink-primary">₹{finalTotal}</span>
          </div>
          <button
            type="button"
            disabled={!selectedAddressId || placing}
            onClick={() => void handlePlaceOrder()}
            className="w-full py-3 rounded-xl bg-admin-green-dark hover:bg-admin-green text-white font-semibold text-sm transition-colors cursor-pointer disabled:opacity-50"
          >
            {placing ? 'Placing Order...' : `Place Order • ₹${finalTotal}`}
          </button>
        </div>
      </div>
    </div>
  );
};
