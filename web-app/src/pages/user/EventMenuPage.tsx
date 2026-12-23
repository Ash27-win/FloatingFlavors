import React, { useEffect, useMemo, useState } from 'react';
import { useNavigate, useParams } from 'react-router-dom';
import { ArrowLeft, Minus, Plus, SlidersHorizontal } from 'lucide-react';
import { FoodImage } from '../../components/common/FoodImage';
import { userFeaturesApi } from '../../services/userFeaturesApi';
import type { MenuItem } from '../../types';

export const EventMenuPage: React.FC = () => {
  const { bookingId = '0' } = useParams();
  const navigate = useNavigate();

  const [menu, setMenu] = useState<MenuItem[]>([]);
  const [loading, setLoading] = useState(true);
  const [selectedCategory, setSelectedCategory] = useState('All');
  const [maxPrice, setMaxPrice] = useState(1000);
  const [showFilter, setShowFilter] = useState(false);
  const [quantities, setQuantities] = useState<Record<string, number>>({});
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    setLoading(true);
    userFeaturesApi
      .getMenuForBooking()
      .then((res) => setMenu(res.data ?? []))
      .catch(() => setMenu([]))
      .finally(() => setLoading(false));
  }, []);

  const categories = useMemo(() => {
    const unique = Array.from(new Set(menu.map((m) => m.category).filter(Boolean)));
    return ['All', ...unique];
  }, [menu]);

  const filteredMenu = useMemo(() => {
    return menu.filter((item) => {
      const catOk = selectedCategory === 'All' || item.category === selectedCategory;
      const priceOk = (Number(item.price) || 0) <= maxPrice;
      return catOk && priceOk;
    });
  }, [menu, selectedCategory, maxPrice]);

  const totalSelectedCount = Object.values(quantities).reduce((a, b) => a + b, 0);
  const totalAmount = menu.reduce(
    (sum, item) => sum + (quantities[item.id] ?? 0) * (Number(item.price) || 0),
    0
  );

  const updateQty = (id: string, delta: number) => {
    setQuantities((prev) => ({
      ...prev,
      [id]: Math.max(0, (prev[id] ?? 0) + delta),
    }));
  };

  const handleCheckout = async () => {
    const numericBookingId = Number(bookingId);
    if (!numericBookingId) {
      setError('Invalid booking ID. Please open this menu from your active catering booking.');
      return;
    }

    setSaving(true);
    setError(null);
    const itemsPayload = Object.entries(quantities)
      .filter(([, qty]) => qty > 0)
      .map(([id, qty]) => {
        const matched = menu.find((m) => String(m.id) === String(id));
        return {
          menu_item_id: Number(id),
          quantity: qty,
          price: Number(matched?.price) || 0,
        };
      });

    try {
      const res = await userFeaturesApi.saveBookingMenu({
        booking_id: numericBookingId,
        items: itemsPayload,
      });
      if (res.status === false || res.success === false) {
        setError(res.message || 'Failed to save booking menu.');
        return;
      }
      navigate(`/user/booking/${numericBookingId}/checkout/address`);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to save booking menu.');
    } finally {
      setSaving(false);
    }
  };

  return (
    <div className="space-y-5 pb-24">
      <div className="flex items-center justify-between gap-3">
        <div className="flex items-center gap-3">
          <button type="button" onClick={() => navigate('/user/booking')} className="p-2 rounded-xl bg-white border border-gray-200 hover:bg-gray-50 cursor-pointer">
            <ArrowLeft className="w-4 h-4" />
          </button>
          <div>
            <h1 className="text-xl font-bold text-ink-primary">Event Menu #{bookingId}</h1>
            <p className="text-xs text-ink-secondary">Select dishes for your catering package</p>
          </div>
        </div>

        <button type="button" onClick={() => setShowFilter((v) => !v)} className="inline-flex items-center gap-1.5 px-3.5 py-2 rounded-xl bg-white border border-gray-200 text-xs font-semibold cursor-pointer">
          <SlidersHorizontal className="w-4 h-4 text-catering-purple" />
          <span>Smart Filter</span>
        </button>
      </div>

      {error && (
        <div className="p-3 rounded-xl bg-red-50 border border-red-200 text-xs font-medium text-red-700">
          {error}
        </div>
      )}

      {showFilter && (
        <div className="bg-surface-card rounded-2xl border border-purple-200 p-4 space-y-2">
          <div className="flex justify-between text-xs font-semibold">
            <span>Max Price per Plate</span>
            <span className="text-catering-purple">₹{maxPrice}</span>
          </div>
          <input type="range" min={100} max={1000} step={50} value={maxPrice} onChange={(e) => setMaxPrice(Number(e.target.value))} className="w-full accent-catering-purple" />
        </div>
      )}

      <div className="flex gap-2 overflow-x-auto pb-1">
        {categories.map((cat) => (
          <button
            key={cat}
            type="button"
            onClick={() => setSelectedCategory(cat)}
            className={`px-4 py-1.5 rounded-full text-xs font-semibold border whitespace-nowrap cursor-pointer ${
              selectedCategory === cat ? 'bg-catering-purple text-white border-catering-purple' : 'bg-white text-ink-secondary border-gray-200'
            }`}
          >
            {cat}
          </button>
        ))}
      </div>

      {loading ? (
        <div className="p-8 text-center text-sm text-ink-muted">Loading event menu...</div>
      ) : (
        <div className="grid sm:grid-cols-2 gap-4">
          {filteredMenu.map((item) => {
            const qty = quantities[item.id] ?? 0;
            return (
              <div key={item.id} className="bg-surface-card rounded-2xl border border-gray-200 p-4 flex items-center justify-between gap-4">
                <div className="flex items-center gap-3 min-w-0">
                  <div className="w-14 h-14 rounded-2xl bg-purple-50 text-catering-purple flex items-center justify-center shrink-0 overflow-hidden">
                    <FoodImage src={item.image_full ?? item.image_url} alt={item.name} iconClassName="w-6 h-6" />
                  </div>
                  <div className="min-w-0">
                    <p className="text-sm font-bold text-ink-primary truncate">{item.name}</p>
                    <p className="text-xs text-ink-muted">{item.category}</p>
                    <p className="text-sm font-bold text-catering-purple mt-0.5">₹{item.price}</p>
                  </div>
                </div>

                <div className="inline-flex items-center gap-2 bg-gray-100 rounded-xl px-2 py-1.5 shrink-0">
                  <button type="button" onClick={() => updateQty(item.id, -1)} className="p-1 cursor-pointer">
                    <Minus className="w-3.5 h-3.5" />
                  </button>
                  <span className="text-xs font-bold min-w-4 text-center">{qty}</span>
                  <button type="button" onClick={() => updateQty(item.id, 1)} className="p-1 cursor-pointer">
                    <Plus className="w-3.5 h-3.5" />
                  </button>
                </div>
              </div>
            );
          })}
        </div>
      )}

      <div className="fixed bottom-16 md:bottom-4 inset-x-4 md:left-72 md:right-8 bg-ink-primary text-white rounded-2xl p-4 shadow-lg flex items-center justify-between gap-4 z-20">
        <div>
          <p className="text-xs text-gray-300">{totalSelectedCount} dishes selected</p>
          <p className="text-lg font-bold">₹{totalAmount}</p>
        </div>
        <button
          type="button"
          disabled={totalSelectedCount === 0 || saving}
          onClick={() => void handleCheckout()}
          className="px-5 py-2.5 rounded-xl bg-catering-purple hover:bg-purple-700 text-white text-sm font-semibold transition-colors cursor-pointer disabled:opacity-50"
        >
          {saving ? 'Saving...' : 'Proceed to Checkout'}
        </button>
      </div>
    </div>
  );
};
