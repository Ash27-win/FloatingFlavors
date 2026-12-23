import React, { useEffect, useMemo, useState } from 'react';
import { Minus, Plus, Star, X } from 'lucide-react';
import { useSession } from '../../context/SessionContext';
import { FoodImage } from '../common/FoodImage';
import { userApi } from '../../services/userApi';
import type { FoodReview, MenuItem } from '../../types';

interface FoodDetailsModalProps {
  item: MenuItem;
  cartQuantity: number;
  onAddToCart: () => void;
  onIncrease: () => void;
  onDecrease: () => void;
  onClose: () => void;
}

export const FoodDetailsModal: React.FC<FoodDetailsModalProps> = ({
  item,
  cartQuantity,
  onAddToCart,
  onIncrease,
  onDecrease,
  onClose,
}) => {
  const { user } = useSession();
  const [reviews, setReviews] = useState<FoodReview[]>([]);
  const [loadingReviews, setLoadingReviews] = useState(true);
  const [filter, setFilter] = useState<'all' | '5' | '4' | '3'>('all');
  const [ratingInput, setRatingInput] = useState(5);
  const [commentInput, setCommentInput] = useState('');
  const [showReviewForm, setShowReviewForm] = useState(false);

  const menuId = Number(item.id);
  const stockCount = Number(item.stock) || 0;
  const isAvailable = item.is_available === '1';
  const isSoldOut = stockCount <= 0 || !isAvailable;
  const priceDisplay = `₹${Number(item.price) || 0}`;

  useEffect(() => {
    if (!menuId) return;
    let active = true;
    setLoadingReviews(true);
    userApi
      .getFoodReviews(menuId, filter)
      .then((res) => {
        if (active && Array.isArray(res.reviews)) {
          setReviews(res.reviews);
        }
      })
      .catch(() => {
        if (active) setReviews([]);
      })
      .finally(() => {
        if (active) setLoadingReviews(false);
      });
    return () => {
      active = false;
    };
  }, [menuId, filter]);

  const avgRating = useMemo(() => {
    if (reviews.length === 0) return item.rating ?? '—';
    const sum = reviews.reduce((acc, r) => acc + Number(r.rating), 0);
    return Number((sum / reviews.length).toFixed(1));
  }, [reviews, item.rating]);

  const handleReviewSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!user?.id || !menuId) return;
    const comment = commentInput.trim() || null;
    await userApi.addFoodReview({
      menu_item_id: menuId,
      user_id: user.id,
      rating: ratingInput,
      comment,
    });
    const refreshed = await userApi.getFoodReviews(menuId, filter);
    setReviews(refreshed.reviews ?? []);
    setCommentInput('');
    setRatingInput(5);
    setShowReviewForm(false);
  };

  return (
    <div className="fixed inset-0 z-50 bg-black/50 backdrop-blur-xs flex items-end sm:items-center justify-center p-0 sm:p-4">
      <div className="bg-surface-card w-full sm:max-w-xl max-h-[90vh] rounded-t-3xl sm:rounded-3xl overflow-hidden flex flex-col shadow-xl">
        <div className="relative h-48 bg-linear-to-br from-orange-100 to-amber-50 flex items-center justify-center shrink-0">
          <FoodImage src={item.image_full ?? item.image_url} alt={item.name} iconClassName="w-12 h-12 text-brand-orange/60" />
          <button type="button" onClick={onClose} aria-label="Close details" className="absolute top-3 right-3 w-9 h-9 rounded-full bg-white/90 hover:bg-white text-ink-primary flex items-center justify-center shadow-sm cursor-pointer">
            <X className="w-5 h-5" />
          </button>
          <span className="absolute bottom-3 left-3 px-3 py-1 rounded-full bg-white/95 text-xs font-semibold text-ink-primary shadow-xs">
            {item.category}
          </span>
        </div>

        <div className="p-5 overflow-y-auto space-y-5 flex-1">
          <div className="flex items-start justify-between gap-4">
            <div>
              <h2 className="text-xl font-bold text-ink-primary">{item.name}</h2>
              <div className="mt-1 flex items-center gap-2 text-xs text-ink-secondary">
                <span className="inline-flex items-center gap-1 font-semibold text-amber-600">
                  <Star className="w-3.5 h-3.5 fill-amber-500 text-amber-500" />
                  {avgRating}
                </span>
                <span>({reviews.length} reviews)</span>
                <span>•</span>
                <span className={isSoldOut ? 'text-red-600 font-semibold' : 'text-admin-green-dark font-semibold'}>
                  {isSoldOut ? 'Sold Out' : `${stockCount} in stock`}
                </span>
              </div>
            </div>
            <p className="text-xl font-bold text-brand-orange shrink-0">{priceDisplay}</p>
          </div>

          <p className="text-sm text-ink-secondary leading-relaxed">{item.description}</p>

          <div className="border-t border-gray-100 pt-4 space-y-3">
            <div className="flex items-center justify-between">
              <h3 className="text-sm font-bold text-ink-primary">Customer Reviews</h3>
              <button type="button" onClick={() => setShowReviewForm((v) => !v)} className="text-xs font-semibold text-accent-teal hover:underline cursor-pointer">
                {showReviewForm ? 'Cancel' : '+ Write a Review'}
              </button>
            </div>

            {showReviewForm && (
              <form onSubmit={(e) => void handleReviewSubmit(e)} className="bg-gray-50 rounded-2xl p-3.5 space-y-3 border border-gray-200">
                <div className="flex items-center gap-1.5">
                  {[1, 2, 3, 4, 5].map((star) => (
                    <button key={star} type="button" onClick={() => setRatingInput(star)} className="p-0.5 cursor-pointer">
                      <Star className={`w-5 h-5 ${star <= ratingInput ? 'fill-amber-400 text-amber-400' : 'text-gray-300'}`} />
                    </button>
                  ))}
                </div>
                <textarea rows={2} value={commentInput} onChange={(e) => setCommentInput(e.target.value)} placeholder="Share your taste experience (optional)..." className="w-full rounded-xl border border-gray-200 bg-white p-2.5 text-xs" />
                <button type="submit" className="px-4 py-2 rounded-xl bg-accent-teal text-white text-xs font-semibold cursor-pointer">
                  Submit Review
                </button>
              </form>
            )}

            <div className="flex gap-2 overflow-x-auto pb-1">
              {(['all', '5', '4', '3'] as const).map((key) => (
                <button
                  key={key}
                  type="button"
                  onClick={() => setFilter(key)}
                  className={`px-3 py-1 rounded-full text-xs font-medium border cursor-pointer ${
                    filter === key ? 'bg-ink-primary text-white border-ink-primary' : 'bg-white text-ink-secondary border-gray-200'
                  }`}
                >
                  {key === 'all' ? 'All' : `${key} ★`}
                </button>
              ))}
            </div>

            <div className="space-y-2.5">
              {loadingReviews ? (
                <p className="text-xs text-ink-muted py-2">Loading reviews...</p>
              ) : reviews.length === 0 ? (
                <p className="text-xs text-ink-muted py-2">No reviews yet.</p>
              ) : (
                reviews.map((rev) => (
                  <div key={rev.id} className="p-3 rounded-2xl bg-gray-50 border border-gray-100 space-y-1">
                    <div className="flex items-center justify-between text-xs">
                      <span className="font-semibold text-ink-primary">{rev.user_name}</span>
                      <span className="inline-flex items-center gap-0.5 text-amber-600 font-semibold">
                        <Star className="w-3 h-3 fill-amber-500 text-amber-500" />
                        {rev.rating}
                      </span>
                    </div>
                    {rev.comment && <p className="text-xs text-ink-secondary">{rev.comment}</p>}
                  </div>
                ))
              )}
            </div>
          </div>
        </div>

        <div className="p-4 border-t border-gray-100 bg-white flex items-center justify-between gap-4">
          <div>
            <p className="text-[11px] text-ink-muted">Item Price</p>
            <p className="text-lg font-bold text-ink-primary">{priceDisplay}</p>
          </div>
          {isSoldOut ? (
            <button type="button" disabled className="px-6 py-2.5 rounded-xl bg-gray-200 text-gray-500 text-sm font-semibold cursor-not-allowed">
              Sold Out
            </button>
          ) : cartQuantity > 0 ? (
            <div className="inline-flex items-center gap-3 bg-admin-green-dark text-white rounded-xl px-3 py-2">
              <button type="button" onClick={onDecrease} className="p-0.5 cursor-pointer">
                <Minus className="w-4 h-4" />
              </button>
              <span className="text-sm font-bold min-w-5 text-center">{cartQuantity}</span>
              <button type="button" onClick={onIncrease} className="p-0.5 cursor-pointer">
                <Plus className="w-4 h-4" />
              </button>
            </div>
          ) : (
            <button type="button" onClick={onAddToCart} className="px-6 py-2.5 rounded-xl bg-brand-orange hover:bg-brand-orange-dark text-white text-sm font-semibold transition-colors cursor-pointer">
              Add to Cart
            </button>
          )}
        </div>
      </div>
    </div>
  );
};
