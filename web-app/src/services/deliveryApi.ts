import { httpClient } from './httpClient';
import type { DeliveryDocument, DeliveryVehicle, Order } from '../types';

export interface DeliveryProfileData {
  name: string;
  email: string;
  phone: string;
  emergency_contact: string;
  profile_image: string;
  rating: number;
  tier: string;
  vehicle?: { type?: string; number?: string };
  stats?: { total_deliveries?: number; joined_at?: string };
  is_verified?: boolean;
  is_pro?: boolean;
}

export const deliveryApi = {
  getDashboard(deliveryPartnerId: number) {
    return httpClient.get<{
      success: boolean;
      message?: string;
      delivery_partner_name?: string;
      active_order?: Order | null;
      upcoming_orders?: Order[];
    }>(`delivery_dashboard.php?delivery_partner_id=${deliveryPartnerId}`);
  },

  getDriverEarnings(driverId: number, period = 'all') {
    return httpClient.get<{
      success: boolean;
      driver_id: number;
      total_deliveries: number;
      total_earnings: number;
    }>(`get_driver_earnings.php?driver_id=${driverId}&period=${encodeURIComponent(period)}`);
  },

  acceptOrder(orderId: number, deliveryPartnerId: number) {
    return httpClient.postForm<{ success: boolean; message?: string }>('delivery_accept_order.php', {
      order_id: orderId,
      delivery_partner_id: deliveryPartnerId,
    });
  },

  getOrderDetails(orderId: number) {
    return httpClient.get<{ success: boolean; message?: string; data?: Order }>(`get_order_detail.php?id=${orderId}`);
  },

  updateOrderStatus(orderId: number, status: string, deliveryPartnerId: number, rejectReason?: string) {
    return httpClient.postForm<{ success: boolean; message?: string }>('update_order_status.php', {
      order_id: orderId,
      status,
      delivery_partner_id: deliveryPartnerId,
      reject_reason: rejectReason ?? null,
    });
  },

  getTrackingDetails(orderId: number, type = 'INDIVIDUAL') {
    return httpClient.get<{
      success: boolean;
      deliveryAddress?: {
        line1?: string;
        city?: string;
        pincode?: string;
        note?: string;
        latitude?: number;
        longitude?: number;
      };
      data?: Record<string, unknown>;
    }>(`delivery_tracking.php?order_id=${orderId}&type=${encodeURIComponent(type)}`);
  },

  updateLiveLocation(orderId: number, lat: number, lng: number, deliveryPartnerId: number) {
    return httpClient.postForm<{ success: boolean; message?: string }>('update_order_location.php', {
      order_id: orderId,
      lat,
      lng,
      delivery_partner_id: deliveryPartnerId,
    });
  },

  markArrived(orderId: number) {
    return httpClient.postForm<{ success: boolean; message?: string }>('mark_arrived.php', {
      order_id: orderId,
    });
  },

  getProfile() {
    return httpClient.get<{ success: boolean; profile?: DeliveryProfileData }>('get_delivery_profile.php');
  },

  updateProfile(formData: FormData) {
    return httpClient.postMultipart<{ success: boolean; message?: string }>(
      'update_delivery_profile.php',
      formData
    );
  },

  getVehicleInfo() {
    return httpClient.get<{ success: boolean; data?: DeliveryVehicle }>('get_vehicle_info.php');
  },

  updateVehicleInfo(payload: {
    vehicle_type?: string;
    model_name?: string;
    vehicle_number?: string;
    registration_year?: string;
    insurance_expiry_date?: string;
  }) {
    return httpClient.postJson<{ success: boolean; message?: string }>('update_vehicle_info.php', payload);
  },

  updateVehicleImage(formData: FormData) {
    return httpClient.postMultipart<{ success: boolean; message?: string }>('update_vehicle_info.php', formData);
  },

  getDocuments() {
    return httpClient.get<{ success: boolean; documents?: DeliveryDocument[] }>('get_delivery_documents.php');
  },

  uploadDocument(formData: FormData) {
    return httpClient.postMultipart<{ success: boolean; message?: string }>('upload_delivery_document.php', formData);
  },
};
