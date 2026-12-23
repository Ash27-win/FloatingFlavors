import React from 'react';
import { Minus, Plus, ShoppingBag, Trash2, X } from 'lucide-react';
import { useCart } from '../../context/CartContext';

interface CartDrawerProps {
  open: boolean;
  onClose: () => void;
  onProceedToCheckout: () => void;
}

export const CartDrawer: React.FC<CartDrawerProps> = ({
  open,
  onClose,
  onProceedToCheckout,
}) => {
  const { items, subtotal, increaseQty, decreaseQty, removeItem } = useCart();

  if (!open) return null;

  return (
    <div className="fixed inset-0 z-50 bg-black/50 backdrop-blur-xs flex justify-end">
      <div className="w-full max-w-md bg-surface-card h-full flex flex-col shadow-xl">
        <div className="p-5 border-b border-gray-100 flex items-center justify-between">
          <div className="flex items-center gap-2.5">
            <ShoppingBag className="w-5 h-5 text-brand-orange" />
            <h2 className="text-lg font-bold text-ink-primary">Your Cart</h2>
          </div>
          <button
            type="button"
            onClick={onClose}
            aria-label="Close cart"
            className="p-2 rounded-xl hover:bg-gray-100 text-ink-secondary cursor-pointer"
          >
            <X className="w-5 h-5" />
          </button>
        </div>

        <div className="flex-1 overflow-y-auto p-5 space-y-3">
          {items.length === 0 ? (
            <div className="h-full flex flex-col items-center justify-center text-center py-12">
              <ShoppingBag className="w-12 h-12 text-gray-300 mb-3" />
              <p className="font-semibold text-ink-primary">Your cart is empty</p>
              <p className="text-xs text-ink-muted mt-1">Add delicious dishes from the menu to get started.</p>
            </div>
          ) : (
            items.map((item) => (
              <div
                key={item.id}
                className="p-3.5 rounded-2xl border border-gray-200 bg-white flex items-center justify-between gap-3"
              >
                <div className="min-w-0 flex-1">
                  <p className="text-sm font-semibold text-ink-primary truncate">{item.name}</p>
                  <p className="text-xs text-ink-secondary mt-0.5">₹{item.price} each</p>
                </div>

                <div className="flex items-center gap-2">
                  <div className="inline-flex items-center gap-2 bg-gray-100 rounded-xl px-2 py-1">
                    <button
                      type="button"
                      onClick={() => decreaseQty(item.menu_item_id)}
                      className="p-1 hover:text-brand-orange cursor-pointer"
                    >
                      <Minus className="w-3.5 h-3.5" />
                    </button>
                    <span className="text-xs font-bold min-w-4 text-center">{item.quantity}</span>
                    <button
                      type="button"
                      onClick={() => increaseQty(item.menu_item_id)}
                      className="p-1 hover:text-brand-orange cursor-pointer"
                    >
                      <Plus className="w-3.5 h-3.5" />
                    </button>
                  </div>
                  <button
                    type="button"
                    onClick={() => removeItem(item.id)}
                    aria-label="Remove item"
                    className="p-1.5 text-ink-muted hover:text-red-600 cursor-pointer"
                  >
                    <Trash2 className="w-4 h-4" />
                  </button>
                </div>
              </div>
            ))
          )}
        </div>

        {items.length > 0 && (
          <div className="p-5 border-t border-gray-100 space-y-3 bg-gray-50">
            <div className="flex items-center justify-between text-sm">
              <span className="text-ink-secondary">Subtotal</span>
              <span className="text-lg font-bold text-ink-primary">₹{subtotal}</span>
            </div>
            <button
              type="button"
              onClick={onProceedToCheckout}
              className="w-full py-3 rounded-xl bg-brand-orange hover:bg-brand-orange-dark text-white font-semibold text-sm transition-colors cursor-pointer"
            >
              Proceed to Checkout
            </button>
          </div>
        )}
      </div>
    </div>
  );
};
