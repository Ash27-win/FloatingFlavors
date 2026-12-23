import { httpClient } from './httpClient';
import type { AdminAnalytics, AdminUserSummary, Booking, MenuItem, Order, UserAddress } from '../types';

export const adminApi = {
  getAnalytics(period: 'today' | 'week' | 'month' | 'year' = 'week') {
    return httpClient.get<{
      success: boolean;
      period?: string;
      totals?: Omit<AdminAnalytics, 'revenue_graph'>;
      revenue_graph?: AdminAnalytics['revenue_graph'];
    }>(`get_admin_analytics.php?period=${period}`);
  },

  getOrdersCounts() {
    return httpClient.get<{
      success: boolean;
      data?: { total: number; pending: number; active: number; completed: number };
    }>('get_orders_counts.php');
  },

  getOrderDetail(id: string | number) {
    return httpClient.get<{ success: boolean; data?: Order & { reject_reason?: string; payment_method?: string; txn_id?: string } }>(
      `get_order_detail.php?id=${id}`
    );
  },

  getOrdersServer(query = '', status = '', limit = 20, offset = 0) {
    const params = new URLSearchParams({
      limit: String(limit),
      offset: String(offset),
    });
    if (query) params.set('query', query);
    if (status && status !== 'ALL') params.set('status', status);
    return httpClient.get<{ success: boolean; data?: Order[]; orders?: Order[] }>(
      `get_orders_server.php?${params.toString()}`
    );
  },

  updateOrderStatus(orderId: string | number, status: string, rejectReason?: string) {
    return httpClient.postForm<{ status?: boolean; success?: boolean; message?: string }>(
      'update_order_status.php',
      {
        order_id: orderId,
        status,
        reject_reason: rejectReason ?? null,
      }
    );
  },

  getEventBookings() {
    return httpClient.get<{ success: boolean; data?: Booking[]; bookings?: Booking[] }>(
      'get_event_bookings.php'
    );
  },

  updateBookingStatus(bookingId: string | number, status: string) {
    return httpClient.postForm<{ success: boolean; message?: string }>('update_booking_status.php', {
      booking_id: bookingId,
      status,
    });
  },

  getMenu() {
    return httpClient.get<{ success: boolean; data?: MenuItem[] }>('get_menu.php');
  },

  addMenuItem(formData: FormData) {
    return httpClient.postMultipart<{ success: boolean; message?: string }>('add_menu_item.php', formData);
  },

  updateMenuItem(formData: FormData) {
    return httpClient.postMultipart<{ success: boolean; message?: string }>('update_menu_item.php', formData);
  },

  deleteMenuItem(id: string | number) {
    return httpClient.postForm<{ success: boolean; message?: string }>('delete_menu_item.php', { id });
  },

  updateMenuAvailability(id: string | number, isAvailable: number) {
    return httpClient.postForm<{ success: boolean; message?: string }>('update_menu_availability.php', {
      id,
      is_available: isAvailable,
    });
  },

  getUsersByRole(role: 'User' | 'Delivery') {
    return httpClient.get<{ success: boolean; count?: number; data: AdminUserSummary[] }>(
      `get_users_by_role.php?role=${encodeURIComponent(role)}`
    );
  },

  getUserDetails(userId: string) {
    return httpClient.get<{
      success: boolean;
      user?: AdminUserSummary;
      addresses?: UserAddress[];
      stats?: { total_orders: number; total_spent: number; last_order_date?: string | null };
    }>(`get_user_details_admin.php?user_id=${encodeURIComponent(userId)}`);
  },

  sendBroadcast(title: string, body: string, targetRole: string) {
    return httpClient.postJson<{ success: boolean; message?: string }>('admin_broadcast.php', {
      title,
      body,
      target_role: targetRole,
    });
  },

  getSettings(adminId: number) {
    return httpClient.get<{ status?: boolean; success?: boolean; data?: Record<string, unknown> }>(
      `get_admin_settings.php?admin_id=${adminId}`
    );
  },

  updateProfile(payload: {
    admin_id: number;
    full_name: string;
    email: string;
    phone: string;
    business_name: string;
    address: string;
  }) {
    return httpClient.postJson<{ status?: boolean; message?: string }>('update_admin_profile.php', payload);
  },

  updatePreferences(payload: Record<string, unknown>) {
    return httpClient.postJson<{ status?: boolean; message?: string }>('update_admin_prefs.php', payload);
  },

  uploadAvatar(formData: FormData) {
    return httpClient.postMultipart<{ status?: boolean; message?: string }>('update_admin_avatar.php', formData);
  },
};
