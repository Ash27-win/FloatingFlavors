export type UserRole = 'User' | 'Admin' | 'Delivery';

export interface AuthUser {
  id: number;
  name: string;
  email: string;
  role: UserRole;
  loyalty_points: number;
}

export interface MenuItem {
  id: string;
  name: string;
  description: string;
  price: string;
  category: string;
  stock: string;
  is_available: string;
  image_url?: string | null;
  image_full?: string | null;
  rating?: number | null;
  review_count?: number | null;
}

export interface FoodReview {
  id: number;
  user_name: string;
  rating: number;
  comment: string | null;
  created_at: string;
}

export interface CartItem {
  id: number;
  menu_item_id: number;
  name: string;
  price: number;
  quantity: number;
  image_url?: string | null;
  subtotal: number;
}

export interface UserAddress {
  id: number;
  label: string;
  house: string;
  area: string;
  city: string;
  pincode: string;
  landmark?: string | null;
  is_default: number;
  latitude: number;
  longitude: number;
}

export interface OrderItem {
  name: string;
  qty: number;
  price?: number;
}

export interface Order {
  id: string;
  customer_name: string;
  customer_phone?: string;
  status: string;
  amount: string;
  created_at?: string;
  time_ago?: string;
  distance?: string;
  delivery_address?: string;
  delivery_partner_id?: string | null;
  items?: OrderItem[];
  type?: 'INDIVIDUAL' | 'EVENT' | 'COMPANY';
}

export interface Booking {
  id: number;
  booking_type: 'EVENT' | 'COMPANY';
  event_type?: string | null;
  event_name?: string | null;
  people_count?: number | null;
  event_date?: string | null;
  event_time?: string | null;
  company_name?: string | null;
  contact_person?: string | null;
  employee_count?: number | null;
  contract_duration?: string | null;
  service_frequency?: string | null;
  notes?: string | null;
  status: string;
  total_amount?: number;
}

export interface MembershipPlan {
  id: number;
  name: string;
  price: number;
  duration_days: number;
  description: string;
  benefits: string[];
  is_corporate?: boolean;
}

export interface UserMembership {
  plan_name: string;
  status: string;
  expires_at: string;
}

export interface NotificationItem {
  id: number;
  title: string;
  body: string;
  type?: string | null;
  reference_id?: string | null;
  is_read: number;
  created_at: string;
  time_ago?: string;
}

export interface RevenueGraphPoint {
  label: string;
  value: number;
}

export interface AdminAnalytics {
  revenue: number;
  orders: number;
  active_orders: number;
  users: number;
  low_stock: number;
  revenue_graph: RevenueGraphPoint[];
}

export interface AdminUserSummary {
  id: string;
  name: string;
  email: string;
  role: UserRole;
  phone?: string | null;
  created_at?: string | null;
  profile_image_full?: string | null;
}

export interface DeliveryVehicle {
  type: string;
  model: string;
  number: string;
  year: string;
  insurance_expiry: string;
  vehicle_image?: string | null;
}

export interface DeliveryDocument {
  type: string;
  document_url: string;
  status: string;
}

export interface ChatBotResponse {
  reply?: string | null;
  type?: string | null;
  menu_items?: MenuItem[] | null;
  orders?: Order[] | null;
  events?: Booking[] | null;
  corporate_bookings?: Booking[] | null;
  cta?: string | null;
  title?: string | null;
  message?: string | null;
  quick_replies?: string[] | null;
  confidence?: number | null;
  cart_item?: {
    id?: number | null;
    name?: string | null;
    price?: number | null;
    quantity?: number | null;
    image_url?: string | null;
  } | null;
}
