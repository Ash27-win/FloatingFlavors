import { httpClient } from './httpClient';
import type { Booking, MembershipPlan, MenuItem, NotificationItem, Order, UserAddress, UserMembership } from '../types';

export const userFeaturesApi = {
  // Catering & Event Bookings
  createBooking(params: Record<string, string | number | null | undefined>) {
    return httpClient.postForm<{ success: boolean; booking_id?: number; message?: string }>(
      'create_event_booking.php',
      params
    );
  },

  getUserActiveBooking(userId: number) {
    return httpClient.get<{ success: boolean; data?: (Booking & { booking_id?: number }) | null }>(
      `get_user_active_booking.php?user_id=${userId}`
    );
  },

  getAllBookings() {
    return httpClient.get<{ success: boolean; data?: (Booking & { booking_id?: number; user_id?: number })[] }>(
      'get_event_bookings.php'
    );
  },

  getMenuForBooking() {
    return httpClient.get<{ success: boolean; data?: MenuItem[] }>('get_menu_for_booking.php');
  },

  getMenuSmartFilter(payload: Record<string, unknown>) {
    return httpClient.postJson<{ success: boolean; data?: MenuItem[] }>('get_menu_smart_filter.php', payload);
  },

  saveBookingMenu(payload: { booking_id: number; items: { menu_item_id: number; quantity: number; price: number }[] }) {
    return httpClient.postJson<{ status?: boolean; success?: boolean; message?: string }>('save_booking_menu.php', payload);
  },

  getBookingSummary(bookingId: number) {
    return httpClient.get<{
      success: boolean;
      total_amount?: number;
      total?: number;
      items?: { name: string; quantity: number; price_snapshot: number; total: number }[];
      event?: Booking & { booking_id?: number };
    }>(`get_booking_menu_summary.php?booking_id=${bookingId}`);
  },

  markBookingPaid(bookingId: number, txnId: string, method: string) {
    return httpClient.postForm<Record<string, unknown>>('mark_booking_paid.php', {
      booking_id: bookingId,
      txn_id: txnId,
      method,
    });
  },

  // Orders & Tracking
  getOrders(userId?: number) {
    const qs = userId ? `?user_id=${userId}` : '';
    return httpClient.get<{ success?: boolean; data?: Order[]; orders?: Order[] }>(`get_orders.php${qs}`);
  },

  getOrderDetail(orderId: string | number) {
    return httpClient.get<{ success: boolean; data?: Order }>(`get_order_detail.php?id=${orderId}`);
  },

  getOrderTracking(orderId: number, type: string) {
    return httpClient.get<{
      success: boolean;
      currentStatus?: string;
      deliveryLocation?: { latitude?: number; longitude?: number };
      deliveryPerson?: { name?: string; vehicle?: string };
      deliveryAddress?: { line1?: string; city?: string; pincode?: string };
    }>(`order_tracking_details.php?order_id=${orderId}&type=${encodeURIComponent(type)}`);
  },

  getLiveLocation(orderId: number) {
    return httpClient.get<{ success: boolean; location?: { latitude: number; longitude: number; updated_at?: string } }>(
      `get_live_location.php?order_id=${orderId}`
    );
  },

  // Membership
  getMembership(userId: number) {
    return httpClient.get<{
      currentPlan?: (MembershipPlan & { plan_name?: string; name?: string }) | null;
      availablePlans?: MembershipPlan[];
      plans?: MembershipPlan[];
      active_membership?: UserMembership | null;
    }>(`membership.php?user_id=${userId}`);
  },

  subscribeMembership(userId: number, planId: number) {
    return httpClient.postForm<{ success: boolean; reference_id?: string; amount?: number; message?: string }>(
      'subscribe_membership.php',
      { user_id: userId, plan_id: planId }
    );
  },

  verifyMembershipPayment(referenceId: string, paymentStatus: string) {
    return httpClient.postForm<{ success: boolean; status?: string; message?: string }>('verify_payment.php', {
      reference_id: referenceId,
      payment_status: paymentStatus,
    });
  },

  // Settings, Profile & Addresses
  getUserSettings(userId: number) {
    return httpClient.get<{ success: boolean; data?: { notifications_enabled?: boolean; language?: string } }>(
      `user_settings_get.php?user_id=${userId}`
    );
  },

  toggleNotification(userId: number, enabled: boolean) {
    return httpClient.postJson<Record<string, unknown>>('settings_toggle_notification.php', {
      user_id: userId,
      enabled,
    });
  },

  updateLanguage(userId: number, language: string) {
    return httpClient.postJson<Record<string, unknown>>('settings_update_language.php', {
      user_id: userId,
      language,
    });
  },

  deleteAccount(userId: number) {
    return httpClient.postJson<Record<string, unknown>>('user_delete_account.php', { user_id: userId });
  },

  getProfile(userId: number) {
    return httpClient.get<{ success?: boolean; data?: Record<string, string> }>(`user_profile_get.php?user_id=${userId}`);
  },

  updateProfileMultipart(formData: FormData) {
    return httpClient.postMultipart<{ success?: boolean; message?: string }>('settings_update_profile.php', formData);
  },

  getAddresses(userId: number) {
    return httpClient.get<{ status?: boolean; success?: boolean; data?: UserAddress[] }>(
      `user_addresses_get.php?user_id=${userId}`
    );
  },

  addAddress(params: Record<string, string | number | null | undefined>) {
    return httpClient.postForm<{ status?: boolean; success?: boolean; message?: string }>('user_address_add.php', params);
  },

  updateAddress(params: Record<string, string | number | null | undefined>) {
    return httpClient.postForm<{ status?: boolean; success?: boolean; message?: string }>('user_address_update.php', params);
  },

  deleteAddress(addressId: number) {
    return httpClient.postForm<{ status?: boolean; success?: boolean }>('user_address_delete.php', {
      address_id: addressId,
    });
  },

  setDefaultAddress(addressId: number, userId: number) {
    return httpClient.postForm<{ status?: boolean; success?: boolean }>('user_address_set_default.php', {
      address_id: addressId,
      user_id: userId,
    });
  },

  // Notifications
  getNotifications(limit = 20, offset = 0) {
    return httpClient.get<{ success: boolean; data: NotificationItem[]; unread_count: number }>(
      `get_notifications.php?limit=${limit}&offset=${offset}`
    );
  },

  markNotificationRead(notificationId: number | null) {
    return httpClient.postJson<{ success: boolean; message?: string }>('mark_notification_read.php', {
      notification_id: notificationId,
    });
  },

  deleteNotification(notificationId: number) {
    return httpClient.postJson<{ success: boolean; message?: string }>('delete_notification.php', {
      notification_id: notificationId,
    });
  },
};
