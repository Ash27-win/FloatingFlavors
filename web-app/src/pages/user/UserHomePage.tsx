import React, { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { Bot, CalendarCheck, Crown, Plus, Sparkles, Star, UtensilsCrossed } from 'lucide-react';
import { FoodImage } from '../../components/common/FoodImage';
import { FoodDetailsModal } from '../../components/menu/FoodDetailsModal';
import { useCart } from '../../context/CartContext';
import { useSession } from '../../context/SessionContext';
import { userApi } from '../../services/userApi';
import type { MenuItem } from '../../types';

export const UserHomePage: React.FC = () => {
  const navigate = useNavigate();
  const { user } = useSession();
  const { addToCart, increaseQty, decreaseQty, getItemQuantity } = useCart();

  const [selectedItem, setSelectedItem] = useState<MenuItem | null>(null);
  const [featured, setFeatured] = useState<MenuItem[]>([]);
  const [totalOrders, setTotalOrders] = useState(0);
  const [loyaltyPoints, setLoyaltyPoints] = useState(user?.loyalty_points ?? 0);
  const [offerTitle, setOfferTitle] = useState('Welcome to Floating Flavors');
  const [offerSubtitle, setOfferSubtitle] = useState('Order fresh gourmet dishes or book catering for your next event.');
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (!user?.id) return;
    let active = true;
    setLoading(true);
    setError(null);

    userApi
      .getHome(user.id)
      .then((res) => {
        if (!active) return;
        if (res.status === 'success' && res.data) {
          setTotalOrders(res.data.userStats?.totalOrders ?? 0);
          setLoyaltyPoints(res.data.userStats?.loyaltyPoints ?? user.loyalty_points ?? 0);
          setFeatured(res.data.featured ?? []);
          if (res.data.offer?.title) setOfferTitle(res.data.offer.title);
          if (res.data.offer?.subtitle) setOfferSubtitle(res.data.offer.subtitle);
        }
      })
      .catch((err) => {
        if (active) setError(err instanceof Error ? err.message : 'Unable to load home data');
      })
      .finally(() => {
        if (active) setLoading(false);
      });

    return () => {
      active = false;
    };
  }, [user?.id, user?.loyalty_points]);

  return (
    <div className="space-y-6">
      {error && (
        <div className="p-3 rounded-2xl bg-red-50 border border-red-200 text-xs font-medium text-red-700">
          {error}
        </div>
      )}

      {/* Greeting + Stats */}
      <section className="bg-surface-card rounded-3xl border border-gray-200 p-5 md:p-6 flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <p className="text-xs font-semibold uppercase tracking-wider text-brand-orange">Welcome back</p>
          <h1 className="text-2xl font-bold text-ink-primary mt-0.5">{user?.name ?? 'Guest'}</h1>
          <p className="text-sm text-ink-secondary mt-1">Craving something fresh today?</p>
        </div>
        <div className="flex items-center gap-3">
          <div className="px-4 py-2.5 rounded-2xl bg-brand-orange-soft text-center">
            <p className="text-xs text-ink-secondary">Loyalty Points</p>
            <p className="text-lg font-bold text-brand-orange">{loyaltyPoints}</p>
          </div>
          <div className="px-4 py-2.5 rounded-2xl bg-gray-100 text-center">
            <p className="text-xs text-ink-secondary">Total Orders</p>
            <p className="text-lg font-bold text-ink-primary">{totalOrders}</p>
          </div>
        </div>
      </section>

      {/* Promo Banner */}
      <section className="rounded-3xl bg-linear-to-r from-brand-orange to-brand-orange-dark text-white p-6 flex flex-col sm:flex-row sm:items-center justify-between gap-4 shadow-sm">
        <div className="space-y-1">
          <span className="inline-flex items-center gap-1 text-xs font-semibold bg-white/20 px-2.5 py-1 rounded-full">
            <Sparkles className="w-3.5 h-3.5" />
            Chef&apos;s Special Offer
          </span>
          <h2 className="text-xl font-bold">{offerTitle}</h2>
          <p className="text-xs text-white/90">{offerSubtitle}</p>
        </div>
        <button
          type="button"
          onClick={() => navigate('/user/menu')}
          className="px-5 py-2.5 rounded-xl bg-white text-brand-orange font-semibold text-sm hover:bg-orange-50 transition-colors shrink-0 cursor-pointer"
        >
          Explore Menu
        </button>
      </section>

      {/* Quick Actions */}
      <section className="grid grid-cols-2 lg:grid-cols-4 gap-3">
        {[
          { label: 'Browse Menu', desc: 'Fresh daily dishes', icon: UtensilsCrossed, to: '/user/menu', color: 'text-brand-orange bg-brand-orange-soft' },
          { label: 'Catering Booking', desc: 'Events & Corporate', icon: CalendarCheck, to: '/user/booking', color: 'text-catering-purple bg-purple-50' },
          { label: 'Membership', desc: 'Gold & Elite perks', icon: Crown, to: '/user/membership', color: 'text-amber-600 bg-amber-50' },
          { label: 'AI Assistant', desc: 'Smart food helper', icon: Bot, to: '/user/chat', color: 'text-accent-teal bg-teal-50' },
        ].map((action) => {
          const Icon = action.icon;
          return (
            <button
              key={action.to}
              type="button"
              onClick={() => navigate(action.to)}
              className="p-4 rounded-2xl bg-surface-card border border-gray-200 hover:border-gray-300 text-left transition-all cursor-pointer"
            >
              <div className={`w-10 h-10 rounded-xl ${action.color} flex items-center justify-center mb-3`}>
                <Icon className="w-5 h-5" />
              </div>
              <p className="text-sm font-bold text-ink-primary">{action.label}</p>
              <p className="text-xs text-ink-muted mt-0.5">{action.desc}</p>
            </button>
          );
        })}
      </section>

      {/* Featured Dishes */}
      <section className="space-y-3">
        <div className="flex items-center justify-between">
          <h2 className="text-lg font-bold text-ink-primary">Featured Offerings</h2>
          <button type="button" onClick={() => navigate('/user/menu')} className="text-xs font-semibold text-brand-orange hover:underline cursor-pointer">
            View All
          </button>
        </div>

        {loading ? (
          <div className="p-8 text-center text-sm text-ink-muted">Loading featured dishes...</div>
        ) : featured.length === 0 ? (
          <div className="p-8 text-center text-sm text-ink-muted bg-surface-card rounded-2xl border border-gray-200">
            No featured dishes available right now.
          </div>
        ) : (
          <div className="grid sm:grid-cols-2 lg:grid-cols-3 gap-4">
            {featured.map((item) => {
              const isSoldOut = (Number(item.stock) || 0) <= 0 || item.is_available !== '1';
              return (
                <div
                  key={item.id}
                  onClick={() => setSelectedItem(item)}
                  className="bg-surface-card rounded-2xl border border-gray-200 overflow-hidden hover:shadow-sm transition-shadow cursor-pointer flex flex-col"
                >
                  <div className="h-36 bg-linear-to-br from-orange-50 to-amber-50 flex items-center justify-center relative">
                    <FoodImage src={item.image_full ?? item.image_url} alt={item.name} />
                    <span className="absolute top-2.5 left-2.5 px-2.5 py-0.5 rounded-full bg-white/95 text-[11px] font-semibold text-ink-primary">
                      {item.category}
                    </span>
                  </div>
                  <div className="p-4 flex-1 flex flex-col justify-between gap-3">
                    <div>
                      <div className="flex items-start justify-between gap-2">
                        <h3 className="text-sm font-bold text-ink-primary">{item.name}</h3>
                        <span className="inline-flex items-center gap-0.5 text-xs font-semibold text-amber-600 shrink-0">
                          <Star className="w-3.5 h-3.5 fill-amber-500 text-amber-500" />
                          {item.rating ?? '—'}
                        </span>
                      </div>
                      <p className="text-xs text-ink-secondary line-clamp-2 mt-1">{item.description}</p>
                    </div>
                    <div className="flex items-center justify-between pt-1">
                      <span className="text-base font-bold text-ink-primary">₹{item.price}</span>
                      <button
                        type="button"
                        disabled={isSoldOut}
                        onClick={(e) => {
                          e.stopPropagation();
                          void addToCart(item);
                        }}
                        className={`inline-flex items-center gap-1 px-3 py-1.5 rounded-xl text-xs font-semibold cursor-pointer ${
                          isSoldOut
                            ? 'bg-gray-100 text-gray-400 cursor-not-allowed'
                            : 'bg-brand-orange hover:bg-brand-orange-dark text-white'
                        }`}
                      >
                        <Plus className="w-3.5 h-3.5" />
                        <span>{isSoldOut ? 'Sold Out' : 'Add'}</span>
                      </button>
                    </div>
                  </div>
                </div>
              );
            })}
          </div>
        )}
      </section>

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
    </div>
  );
};
