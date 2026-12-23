import type {
  AdminAnalytics,
  AdminUserSummary,
  Booking,
  CartItem,
  DeliveryDocument,
  DeliveryVehicle,
  FoodReview,
  MembershipPlan,
  MenuItem,
  NotificationItem,
  Order,
  UserAddress,
} from '../types';

export const mockMenuItems: MenuItem[] = [
  {
    id: '1',
    name: 'Truffle Butter Paneer Bowl',
    description: 'Slow-simmered paneer cubes in aromatic truffle makhani gravy served with jeera basmati rice.',
    price: '299',
    category: 'Main Course',
    stock: '18',
    is_available: '1',
    rating: 4.8,
    review_count: 42,
  },
  {
    id: '2',
    name: 'Smoked Tandoori Platter',
    description: 'Charcoal-grilled assorted kebabs, mint chutney, pickled onions, and warm butter naan.',
    price: '449',
    category: 'Starters',
    stock: '9',
    is_available: '1',
    rating: 4.7,
    review_count: 31,
  },
  {
    id: '3',
    name: 'Saffron Pistachio Rasmalai',
    description: 'Delicate cottage cheese dumplings soaked in chilled saffron-cardamom milk.',
    price: '169',
    category: 'Desserts',
    stock: '0',
    is_available: '0',
    rating: 4.9,
    review_count: 58,
  },
  {
    id: '4',
    name: 'Mango Mint Cooler',
    description: 'Fresh Alphonso mango puree muddled with garden mint and sparkling citrus.',
    price: '129',
    category: 'Beverages',
    stock: '24',
    is_available: '1',
    rating: 4.6,
    review_count: 19,
  },
];

export const mockReviews: FoodReview[] = [
  {
    id: 1,
    user_name: 'Aarav Sharma',
    rating: 5,
    comment: 'Rich gravy and arrived piping hot. Definitely ordering again!',
    created_at: '2026-12-20 19:30:00',
  },
  {
    id: 2,
    user_name: 'Priya Nair',
    rating: 4,
    comment: 'Great portion size and balanced spices.',
    created_at: '2026-12-19 13:15:00',
  },
];

export const mockCartItems: CartItem[] = [
  {
    id: 101,
    menu_item_id: 1,
    name: 'Truffle Butter Paneer Bowl',
    price: 299,
    quantity: 2,
    subtotal: 598,
  },
];

export const mockAddresses: UserAddress[] = [
  {
    id: 1,
    label: 'Home',
    house: 'Flat 402, Skyview Residency',
    area: 'Indiranagar 100ft Road',
    city: 'Bengaluru',
    pincode: '560038',
    landmark: 'Near Metro Station',
    is_default: 1,
    latitude: 12.9784,
    longitude: 77.6408,
  },
  {
    id: 2,
    label: 'Office',
    house: 'Tower B, 6th Floor',
    area: 'Koramangala 4th Block',
    city: 'Bengaluru',
    pincode: '560034',
    landmark: 'Opposite Sony World',
    is_default: 0,
    latitude: 12.9352,
    longitude: 77.6245,
  },
];

export const mockOrders: Order[] = [
  {
    id: '1042',
    customer_name: 'Rohan Verma',
    customer_phone: '+91 98765 43210',
    status: 'OUT_FOR_DELIVERY',
    amount: '748',
    time_ago: '12 mins ago',
    distance: '2.4 km',
    delivery_address: 'Flat 402, Skyview Residency, Indiranagar',
    items: [
      { name: 'Truffle Butter Paneer Bowl', qty: 2, price: 299 },
      { name: 'Mango Mint Cooler', qty: 1, price: 129 },
    ],
    type: 'INDIVIDUAL',
  },
  {
    id: '1041',
    customer_name: 'Meera Iyer',
    status: 'PREPARING',
    amount: '449',
    time_ago: '25 mins ago',
    distance: '3.1 km',
    delivery_address: '14, Residency Road, Bengaluru',
    items: [{ name: 'Smoked Tandoori Platter', qty: 1, price: 449 }],
    type: 'INDIVIDUAL',
  },
];

export const mockBookings: Booking[] = [
  {
    id: 12,
    booking_type: 'EVENT',
    event_type: 'Wedding Reception',
    event_name: 'Verma Family Reception',
    people_count: 150,
    event_date: '2026-12-28',
    event_time: '19:30',
    status: 'APPROVED',
    total_amount: 67500,
  },
];

export const mockMembershipPlans: MembershipPlan[] = [
  {
    id: 1,
    name: 'Flavor Gold',
    price: 299,
    duration_days: 30,
    description: 'Free delivery & priority kitchen prep on every order.',
    benefits: ['Free delivery above ₹199', '10% off catering bookings', 'Priority live support'],
  },
  {
    id: 2,
    name: 'Corporate Elite',
    price: 1999,
    duration_days: 90,
    description: 'Designed for teams and recurring office lunches.',
    benefits: ['Dedicated account manager', 'Consolidated GST invoicing', '15% off bulk orders'],
    is_corporate: true,
  },
];

export const mockNotifications: NotificationItem[] = [
  {
    id: 1,
    title: 'Order #1042 is Out for Delivery',
    body: 'Your delivery partner is on the way with your order.',
    type: 'ORDER_TRACKING',
    reference_id: '1042',
    is_read: 0,
    created_at: '2026-12-23 10:30:00',
    time_ago: '5m ago',
  },
  {
    id: 2,
    title: 'Weekend Catering Offer',
    body: 'Get 15% off on corporate & event bookings this week.',
    type: 'PROMO',
    reference_id: null,
    is_read: 1,
    created_at: '2026-12-22 18:00:00',
    time_ago: '1d ago',
  },
];

export const mockAdminAnalytics: AdminAnalytics = {
  revenue: 128450,
  orders: 342,
  active_orders: 14,
  users: 1280,
  low_stock: 3,
  revenue_graph: [
    { label: 'Mon', value: 14200 },
    { label: 'Tue', value: 18500 },
    { label: 'Wed', value: 16900 },
    { label: 'Thu', value: 21400 },
    { label: 'Fri', value: 24800 },
    { label: 'Sat', value: 19650 },
    { label: 'Sun', value: 13000 },
  ],
};

export const mockUsersList: AdminUserSummary[] = [
  { id: '1', name: 'Rohan Verma', email: 'rohan@example.com', role: 'User', phone: '+91 98765 43210' },
  { id: '2', name: 'Meera Iyer', email: 'meera@example.com', role: 'User', phone: '+91 98111 22334' },
  { id: '4', name: 'Vikram Singh', email: 'vikram.delivery@example.com', role: 'Delivery', phone: '+91 99001 11223' },
];

export const mockDeliveryVehicle: DeliveryVehicle = {
  type: 'Two-Wheeler',
  model: 'Honda Activa 6G',
  number: 'KA-03-JF-4821',
  year: '2024',
  insurance_expiry: '2027-06-30',
};

export const mockDeliveryDocuments: DeliveryDocument[] = [
  { type: 'Driving License', document_url: '', status: 'VERIFIED' },
  { type: 'Vehicle RC', document_url: '', status: 'VERIFIED' },
  { type: 'Insurance', document_url: '', status: 'PENDING' },
];
