import React, { useEffect, useState } from 'react';
import { useNavigate, useParams } from 'react-router-dom';
import { ArrowLeft, CheckCircle2, CreditCard, MapPin } from 'lucide-react';
import { useSession } from '../../context/SessionContext';
import { userFeaturesApi } from '../../services/userFeaturesApi';
import type { Booking, UserAddress } from '../../types';

interface BookingCheckoutPageProps {
  step: 'address' | 'summary' | 'payment';
}

export const BookingCheckoutPage: React.FC<BookingCheckoutPageProps> = ({ step }) => {
  const { bookingId = '0', addressId = '0' } = useParams();
  const navigate = useNavigate();
  const { user } = useSession();

  const [addresses, setAddresses] = useState<UserAddress[]>([]);
  const [selectedAddressId, setSelectedAddressId] = useState<number>(Number(addressId) || 0);
  const [paymentMethod, setPaymentMethod] = useState<'UPI' | 'CARD' | 'NETBANKING'>('UPI');
  const [estimatedTotal, setEstimatedTotal] = useState<number>(0);
  const [bookingItems, setBookingItems] = useState<{ name: string; quantity: number; price_snapshot: number; total: number }[]>([]);
  const [bookingEvent, setBookingEvent] = useState<Booking | null>(null);

  useEffect(() => {
    if (user?.id) {
      userFeaturesApi
        .getAddresses(user.id)
        .then((res) => {
          const list = res.data ?? [];
          setAddresses(list);
          if (!Number(addressId) && list.length > 0) {
            const def = list.find((a) => Number(a.is_default) === 1) ?? list[0];
            setSelectedAddressId(def.id);
          }
        })
        .catch(() => setAddresses([]));
    }
    userFeaturesApi
      .getBookingSummary(Number(bookingId))
      .then((res) => {
        if (res.total_amount !== undefined) setEstimatedTotal(Number(res.total_amount) || 0);
        else if (res.total !== undefined) setEstimatedTotal(Number(res.total) || 0);
        if (res.items) setBookingItems(res.items);
        if (res.event) setBookingEvent(res.event);
      })
      .catch(() => {});
  }, [user?.id, bookingId, addressId]);

  const selectedAddress = addresses.find((a) => a.id === selectedAddressId) ?? addresses[0];

  const stepsList = [
    { key: 'address', label: 'Address' },
    { key: 'summary', label: 'Summary' },
    { key: 'payment', label: 'Payment' },
  ] as const;

  const handlePay = async () => {
    const txn = `CAT-${Math.floor(100000 + Math.random() * 900000)}`;
    await userFeaturesApi.markBookingPaid(Number(bookingId), txn, paymentMethod);
    navigate(`/user/order-success/${txn}/${paymentMethod}`);
  };

  return (
    <div className="max-w-2xl mx-auto space-y-6">
      <div className="flex items-center gap-3">
        <button type="button" onClick={() => navigate(-1)} className="p-2 rounded-xl bg-white border border-gray-200 hover:bg-gray-50 cursor-pointer">
          <ArrowLeft className="w-4 h-4" />
        </button>
        <div>
          <h1 className="text-xl font-bold text-ink-primary">Booking Checkout #{bookingId}</h1>
          <p className="text-xs text-ink-secondary">Complete your catering reservation</p>
        </div>
      </div>

      <div className="grid grid-cols-3 gap-2">
        {stepsList.map((s, idx) => {
          const active = s.key === step;
          return (
            <div
              key={s.key}
              className={`p-3 rounded-2xl border text-center text-xs font-semibold ${
                active ? 'bg-purple-50 border-catering-purple text-catering-purple' : 'bg-white border-gray-200 text-ink-muted'
              }`}
            >
              {idx + 1}. {s.label}
            </div>
          );
        })}
      </div>

      {step === 'address' && (
        <div className="bg-surface-card rounded-3xl border border-gray-200 p-5 space-y-4">
          <h2 className="text-base font-bold text-ink-primary">Select Event Venue Address</h2>
          {addresses.length === 0 ? (
            <p className="text-xs text-red-600">No saved addresses found. Please add one in Settings.</p>
          ) : (
            <div className="space-y-2.5">
              {addresses.map((addr) => (
                <button
                  key={addr.id}
                  type="button"
                  onClick={() => setSelectedAddressId(addr.id)}
                  className={`w-full text-left p-4 rounded-2xl border flex items-start gap-3 cursor-pointer ${
                    selectedAddressId === addr.id ? 'border-catering-purple bg-purple-50/60' : 'border-gray-200 hover:bg-gray-50'
                  }`}
                >
                  <MapPin className="w-4 h-4 mt-0.5 text-catering-purple shrink-0" />
                  <div className="flex-1">
                    <p className="text-sm font-bold text-ink-primary">{addr.label}</p>
                    <p className="text-xs text-ink-secondary mt-0.5">
                      {addr.house}, {addr.area}, {addr.city} - {addr.pincode}
                    </p>
                  </div>
                  {selectedAddressId === addr.id && <CheckCircle2 className="w-4 h-4 text-catering-purple" />}
                </button>
              ))}
            </div>
          )}
          <button
            type="button"
            disabled={!selectedAddressId}
            onClick={() => navigate(`/user/booking/${bookingId}/checkout/summary/${selectedAddressId}`)}
            className="w-full py-3 rounded-xl bg-catering-purple hover:bg-purple-700 text-white font-semibold text-sm cursor-pointer disabled:opacity-50"
          >
            Continue to Summary
          </button>
        </div>
      )}

      {step === 'summary' && (
        <div className="bg-surface-card rounded-3xl border border-gray-200 p-5 space-y-4">
          <h2 className="text-base font-bold text-ink-primary">Booking Summary</h2>
          <div className="p-3.5 rounded-2xl bg-gray-50 text-xs space-y-1">
            <p className="font-bold text-ink-primary">{bookingEvent?.event_name ?? bookingEvent?.company_name ?? `Booking #${bookingId}`}</p>
            {selectedAddress && (
              <p className="text-ink-secondary">
                Venue: {selectedAddress.house}, {selectedAddress.area}, {selectedAddress.city}
              </p>
            )}
          </div>
          {bookingItems.length > 0 && (
            <div className="divide-y divide-gray-100">
              {bookingItems.map((it) => (
                <div key={it.name} className="py-2 flex justify-between text-xs">
                  <span>{it.quantity}× {it.name}</span>
                  <span className="font-semibold">₹{it.total}</span>
                </div>
              ))}
            </div>
          )}
          <div className="pt-2 border-t border-gray-100 flex justify-between text-base font-bold">
            <span>Estimated Total</span>
            <span className="text-catering-purple">₹{estimatedTotal.toLocaleString('en-IN')}</span>
          </div>
          <button
            type="button"
            onClick={() => navigate(`/user/booking/${bookingId}/checkout/payment/${selectedAddressId}`)}
            className="w-full py-3 rounded-xl bg-catering-purple hover:bg-purple-700 text-white font-semibold text-sm cursor-pointer"
          >
            Proceed to Payment
          </button>
        </div>
      )}

      {step === 'payment' && (
        <div className="bg-surface-card rounded-3xl border border-gray-200 p-5 space-y-4">
          <h2 className="text-base font-bold text-ink-primary">Payment</h2>
          <div className="grid grid-cols-3 gap-2">
            {(['UPI', 'CARD', 'NETBANKING'] as const).map((m) => (
              <button
                key={m}
                type="button"
                onClick={() => setPaymentMethod(m)}
                className={`py-3 rounded-xl text-xs font-semibold border cursor-pointer ${
                  paymentMethod === m ? 'bg-catering-purple text-white border-catering-purple' : 'bg-white text-ink-secondary border-gray-200'
                }`}
              >
                {m}
              </button>
            ))}
          </div>
          <button
            type="button"
            onClick={() => void handlePay()}
            className="w-full py-3 rounded-xl bg-admin-green-dark hover:bg-admin-green text-white font-semibold text-sm inline-flex items-center justify-center gap-2 cursor-pointer"
          >
            <CreditCard className="w-4 h-4" />
            <span>Pay ₹{estimatedTotal.toLocaleString('en-IN')}</span>
          </button>
        </div>
      )}
    </div>
  );
};
