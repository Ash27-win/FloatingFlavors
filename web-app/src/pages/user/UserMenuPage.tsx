import React, { useEffect, useMemo, useState } from 'react';
import { Minus, Plus, Search, ShoppingCart, Star } from 'lucide-react';
import { FoodImage } from '../../components/common/FoodImage';
import { CartDrawer } from '../../components/menu/CartDrawer';
import { CheckoutModal } from '../../components/menu/CheckoutModal';
import { FoodDetailsModal } from '../../components/menu/FoodDetailsModal';
import { useCart } from '../../context/CartContext';
import { userApi } from '../../services/userApi';
import type { MenuItem } from '../../types';

export const UserMenuPage: React.FC = () => {
  const { totalCount, getItemQuantity, addToCart, increaseQty, decreaseQty } = useCart();

  const [menuItems, setMenuItems] = useState<MenuItem[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [query, setQuery] = useState('');
  const [selectedCategory, setSelectedCategory] = useState('All');
  const [selectedItem, setSelectedItem] = useState<MenuItem | null>(null);
  const [showCart, setShowCart] = useState(false);
  const [showCheckout, setShowCheckout] = useState(false);

  useEffect(() => {
    let active = true;
    setLoading(true);
    setError(null);
    userApi
      .getMenu()
      .then((res) => {
        if (!active) return;
        setMenuItems(res.data ?? []);
      })
      .catch((err) => {
        if (active) setError(err instanceof Error ? err.message : 'Unable to load menu');
      })
      .finally(() => {
        if (active) setLoading(false);
      });
    return () => {
      active = false;
    };
  }, []);

  const categories = useMemo(() => {
    const unique = Array.from(new Set(menuItems.map((m) => m.category).filter(Boolean)));
    return ['All', ...unique];
  }, [menuItems]);

  const filteredItems = useMemo(() => {
    return menuItems.filter((item) => {
      const matchesCat =
        selectedCategory === 'All' || item.category.toLowerCase() === selectedCategory.toLowerCase();
      const matchesQuery =
        !query.trim() ||
        item.name.toLowerCase().includes(query.toLowerCase()) ||
        (item.description ?? '').toLowerCase().includes(query.toLowerCase());
      return matchesCat && matchesQuery;
    });
  }, [menuItems, query, selectedCategory]);

  return (
    <div className="space-y-5">
      <div className="flex items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold text-ink-primary">Menu</h1>
          <p className="text-xs sm:text-sm text-ink-secondary">Browse our delicious offerings</p>
        </div>

        <button
          type="button"
          onClick={() => setShowCart(true)}
          className="relative inline-flex items-center gap-2 px-4 py-2.5 rounded-xl bg-surface-card border border-gray-200 hover:border-gray-300 text-sm font-semibold text-ink-primary shadow-xs cursor-pointer"
        >
          <ShoppingCart className="w-4 h-4 text-brand-orange" />
          <span>Cart</span>
          {totalCount > 0 && (
            <span className="px-2 py-0.5 rounded-full bg-admin-green text-white text-xs font-bold">
              {totalCount}
            </span>
          )}
        </button>
      </div>

      {error && (
        <div className="p-3 rounded-2xl bg-red-50 border border-red-200 text-xs font-medium text-red-700">
          {error}
        </div>
      )}

      <div className="space-y-3">
        <div className="relative">
          <Search className="w-4 h-4 text-ink-muted absolute left-3.5 top-1/2 -translate-y-1/2" />
          <input
            type="text"
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            placeholder="Search dishes, ingredients..."
            className="w-full pl-10 pr-4 py-2.5 rounded-2xl bg-surface-card border border-gray-200 text-sm focus:outline-none focus:ring-2 focus:ring-brand-orange/30 focus:border-brand-orange"
          />
        </div>

        <div className="flex gap-2 overflow-x-auto pb-1">
          {categories.map((cat) => (
            <button
              key={cat}
              type="button"
              onClick={() => setSelectedCategory(cat)}
              className={`px-4 py-1.5 rounded-full text-xs font-semibold whitespace-nowrap border transition-colors cursor-pointer ${
                selectedCategory === cat
                  ? 'bg-brand-orange text-white border-brand-orange'
                  : 'bg-surface-card text-ink-secondary border-gray-200 hover:bg-gray-50'
              }`}
            >
              {cat}
            </button>
          ))}
        </div>
      </div>

      {loading ? (
        <div className="p-10 text-center text-sm text-ink-muted">Loading menu...</div>
      ) : filteredItems.length === 0 ? (
        <div className="p-10 text-center text-sm text-ink-muted bg-surface-card rounded-2xl border border-gray-200">
          No menu items found.
        </div>
      ) : (
        <div className="grid sm:grid-cols-2 lg:grid-cols-3 gap-4">
          {filteredItems.map((item) => {
            const qty = getItemQuantity(item.id);
            const isSoldOut = (Number(item.stock) || 0) <= 0 || item.is_available !== '1';
            return (
              <div
                key={item.id}
                onClick={() => setSelectedItem(item)}
                className={`bg-surface-card rounded-2xl border border-gray-200 overflow-hidden flex flex-col cursor-pointer transition-shadow hover:shadow-sm ${
                  isSoldOut ? 'opacity-75' : ''
                }`}
              >
                <div className="h-40 bg-linear-to-br from-orange-50 to-amber-50 flex items-center justify-center relative">
                  <FoodImage src={item.image_full ?? item.image_url} alt={item.name} iconClassName="w-10 h-10 text-brand-orange/50" />
                  {isSoldOut && (
                    <span className="absolute top-3 right-3 px-2.5 py-1 rounded-full bg-red-600 text-white text-[11px] font-bold">
                      Sold Out
                    </span>
                  )}
                </div>

                <div className="p-4 flex-1 flex flex-col justify-between gap-3">
                  <div>
                    <div className="flex items-start justify-between gap-2">
                      <h2 className="text-base font-bold text-ink-primary">{item.name}</h2>
                      <span className="inline-flex items-center gap-0.5 text-xs font-semibold text-amber-600 shrink-0">
                        <Star className="w-3.5 h-3.5 fill-amber-500 text-amber-500" />
                        {item.rating ?? '—'}
                      </span>
                    </div>
                    <p className="text-xs text-ink-secondary mt-1 line-clamp-2">{item.description}</p>
                  </div>

                  <div className="flex items-center justify-between pt-2 border-t border-gray-100">
                    <span className="text-lg font-bold text-ink-primary">₹{item.price}</span>

                    {isSoldOut ? (
                      <span className="text-xs font-semibold text-red-600">Unavailable</span>
                    ) : qty > 0 ? (
                      <div
                        onClick={(e) => e.stopPropagation()}
                        className="inline-flex items-center gap-2.5 bg-admin-green-dark text-white rounded-xl px-2.5 py-1.5"
                      >
                        <button type="button" onClick={() => void decreaseQty(item.id)} className="cursor-pointer">
                          <Minus className="w-3.5 h-3.5" />
                        </button>
                        <span className="text-xs font-bold">{qty}</span>
                        <button type="button" onClick={() => void increaseQty(item.id)} className="cursor-pointer">
                          <Plus className="w-3.5 h-3.5" />
                        </button>
                      </div>
                    ) : (
                      <button
                        type="button"
                        onClick={(e) => {
                          e.stopPropagation();
                          void addToCart(item);
                        }}
                        className="px-4 py-1.5 rounded-xl bg-brand-orange hover:bg-brand-orange-dark text-white text-xs font-semibold transition-colors cursor-pointer"
                      >
                        ADD
                      </button>
                    )}
                  </div>
                </div>
              </div>
            );
          })}
        </div>
      )}

      {selectedItem && (
        <FoodDetailsModal
          item={selectedItem}
          cartQuantity={getItemQuantity(selectedItem.id)}
          onAddToCart={() => void addToCart(selectedItem)}
          onIncrease={() => void increaseQty(selectedItem.id)}
          onDecrease={() => void decreaseQty(selectedItem.id)}
          onClose={() => setSelectedItem(null)}
        />
      )}

      <CartDrawer
        open={showCart}
        onClose={() => setShowCart(false)}
        onProceedToCheckout={() => {
          setShowCart(false);
          setShowCheckout(true);
        }}
      />

      <CheckoutModal open={showCheckout} onClose={() => setShowCheckout(false)} />
    </div>
  );
};
