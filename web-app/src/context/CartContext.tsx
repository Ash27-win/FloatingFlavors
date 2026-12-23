import React, { createContext, useCallback, useContext, useEffect, useState } from 'react';
import { userApi } from '../services/userApi';
import { useSession } from './SessionContext';
import type { CartItem, MenuItem } from '../types';

interface RawCartItem {
  id?: number | string;
  cart_item_id?: number | string;
  menu_item_id?: number | string;
  name?: string;
  price?: number | string;
  quantity?: number | string;
  image_url?: string | null;
  image_full?: string | null;
  subtotal?: number | string;
}

interface CartContextValue {
  items: CartItem[];
  totalCount: number;
  subtotal: number;
  refreshCart: () => Promise<void>;
  getItemQuantity: (menuItemId: string | number) => number;
  addToCart: (item: MenuItem) => Promise<void>;
  increaseQty: (menuItemId: string | number) => Promise<void>;
  decreaseQty: (menuItemId: string | number) => Promise<void>;
  removeItem: (cartItemId: number) => Promise<void>;
  clearCart: () => void;
}

const CartContext = createContext<CartContextValue | undefined>(undefined);

function normalizeCartItem(raw: RawCartItem): CartItem {
  const price = Number(raw.price) || 0;
  const quantity = Number(raw.quantity) || 0;
  return {
    id: Number(raw.cart_item_id ?? raw.id) || 0,
    menu_item_id: Number(raw.menu_item_id) || 0,
    name: raw.name ?? '',
    price,
    quantity,
    image_url: raw.image_full ?? raw.image_url ?? null,
    subtotal: Number(raw.subtotal) || price * quantity,
  };
}

export const CartProvider: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const { user } = useSession();
  const [items, setItems] = useState<CartItem[]>([]);

  const refreshCart = useCallback(async () => {
    if (!user?.id) {
      setItems([]);
      return;
    }
    try {
      const res = await userApi.getCart(user.id);
      const rawList = (res.data ?? res.items ?? []) as RawCartItem[];
      if (Array.isArray(rawList)) {
        setItems(rawList.map(normalizeCartItem));
      }
    } catch {
      // keep current state on transient error
    }
  }, [user?.id]);

  useEffect(() => {
    void refreshCart();
  }, [refreshCart]);

  const totalCount = items.reduce((sum, item) => sum + item.quantity, 0);
  const subtotal = items.reduce((sum, item) => sum + item.price * item.quantity, 0);

  const getItemQuantity = (menuItemId: string | number) => {
    const idNum = Number(menuItemId);
    return items.find((i) => i.menu_item_id === idNum)?.quantity ?? 0;
  };

  const addToCart = async (item: MenuItem) => {
    if (!user?.id) return;
    const idNum = Number(item.id);
    const price = Number(item.price) || 0;
    if (!idNum) return;
    await userApi.addToCart(user.id, idNum, price);
    await refreshCart();
  };

  const increaseQty = async (menuItemId: string | number) => {
    const idNum = Number(menuItemId);
    const target = items.find((i) => i.menu_item_id === idNum);
    if (!target) return;
    await userApi.updateCartItem(target.id, 'increase');
    await refreshCart();
  };

  const decreaseQty = async (menuItemId: string | number) => {
    const idNum = Number(menuItemId);
    const target = items.find((i) => i.menu_item_id === idNum);
    if (!target) return;
    await userApi.updateCartItem(target.id, 'decrease');
    await refreshCart();
  };

  const removeItem = async (cartItemId: number) => {
    await userApi.removeCartItem(cartItemId);
    await refreshCart();
  };

  const clearCart = () => setItems([]);

  return (
    <CartContext.Provider
      value={{
        items,
        totalCount,
        subtotal,
        refreshCart,
        getItemQuantity,
        addToCart,
        increaseQty,
        decreaseQty,
        removeItem,
        clearCart,
      }}
    >
      {children}
    </CartContext.Provider>
  );
};

export function useCart(): CartContextValue {
  const ctx = useContext(CartContext);
  if (!ctx) throw new Error('useCart must be used within CartProvider');
  return ctx;
}
