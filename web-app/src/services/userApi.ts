import { httpClient } from './httpClient';
import type { CartItem, FoodReview, MenuItem } from '../types';

export interface HomeResponseDto {
  status?: string;
  data?: {
    userStats?: {
      userId: number;
      userName?: string;
      role: string;
      totalOrders?: number;
      loyaltyPoints?: number;
    };
    featured?: MenuItem[];
    offer?: { title?: string; subtitle?: string };
  };
}

export interface MenuResponseDto {
  success?: boolean;
  data?: MenuItem[];
}

export interface FoodReviewsResponseDto {
  success?: boolean;
  average_rating?: number;
  total_reviews?: number;
  reviews?: FoodReview[];
}

export interface CartResponseDto {
  success?: boolean;
  data?: CartItem[];
  items?: CartItem[];
}

export const userApi = {
  getHome(userId: number) {
    return httpClient.get<HomeResponseDto>(`get_user_home.php?user_id=${userId}`);
  },

  getMenu() {
    return httpClient.get<MenuResponseDto>('get_menu.php');
  },

  getFoodReviews(menuItemId: number, filter = 'all', limit = 10, offset = 0) {
    return httpClient.get<FoodReviewsResponseDto>(
      `api/get_food_reviews.php?menu_item_id=${menuItemId}&filter=${encodeURIComponent(filter)}&limit=${limit}&offset=${offset}`
    );
  },

  addFoodReview(payload: { menu_item_id: number; user_id: number; rating: number; comment?: string | null }) {
    return httpClient.postJson<{ success: boolean; message?: string }>('api/add_food_review.php', payload);
  },

  getCart(userId: number) {
    return httpClient.get<CartResponseDto>(`get_cart.php?user_id=${userId}`);
  },

  addToCart(userId: number, menuItemId: number, price: number) {
    return httpClient.postForm<Record<string, unknown>>('add_to_cart.php', {
      user_id: userId,
      menu_item_id: menuItemId,
      price,
    });
  },

  updateCartItem(cartItemId: number, action: 'increase' | 'decrease') {
    return httpClient.postForm<Record<string, unknown>>('update_cart_item.php', {
      cart_item_id: cartItemId,
      action,
    });
  },

  removeCartItem(cartItemId: number) {
    return httpClient.postForm<Record<string, unknown>>('remove_cart_item.php', {
      cart_item_id: cartItemId,
    });
  },

  getCheckoutSummary(userId: number) {
    return httpClient.get<{ success: boolean; data?: { items: CartItem[]; total: number } }>(
      `get_checkout_summary.php?user_id=${userId}`
    );
  },

  placeOrder(params: {
    user_id: number;
    payment_method: string;
    user_address_id: number;
    include_membership: boolean;
    membership_plan_id: number;
  }) {
    return httpClient.postForm<{ success: boolean; message?: string; order_id?: number }>(
      'place_order.php',
      params
    );
  },
};
