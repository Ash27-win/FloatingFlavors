import { BrowserRouter, Navigate, Route, Routes } from 'react-router-dom';
import { CartProvider } from './context/CartContext';
import { SessionProvider } from './context/SessionContext';
import { RoleShell } from './layouts/RoleShell';
import { AdminDashboardPage } from './pages/admin/AdminDashboardPage';
import { AdminOrdersPage } from './pages/admin/AdminOrdersPage';
import { AdminMenuPage } from './pages/admin/AdminMenuPage';
import { AdminFoodFormPage } from './pages/admin/AdminFoodFormPage';
import { AdminUsersPage } from './pages/admin/AdminUsersPage';
import { AdminUserDetailsPage } from './pages/admin/AdminUserDetailsPage';
import { AdminNotificationsPage } from './pages/admin/AdminNotificationsPage';
import { AdminProfilePage } from './pages/admin/AdminProfilePage';
import { DeliveryDashboardPage } from './pages/delivery/DeliveryDashboardPage';
import { DeliveryOrderDetailsPage } from './pages/delivery/DeliveryOrderDetailsPage';
import { DeliveryTrackingPage } from './pages/delivery/DeliveryTrackingPage';
import { DeliveryProfilePage } from './pages/delivery/DeliveryProfilePage';
import { DeliveryEditProfilePage } from './pages/delivery/DeliveryEditProfilePage';
import { DeliveryDocumentsPage } from './pages/delivery/DeliveryDocumentsPage';
import { DeliveryVehiclePage } from './pages/delivery/DeliveryVehiclePage';
import { DeliverySupportPage } from './pages/delivery/DeliverySupportPage';
import { UserHomePage } from './pages/user/UserHomePage';
import { UserMenuPage } from './pages/user/UserMenuPage';
import { BookingPage } from './pages/user/BookingPage';
import { EventMenuPage } from './pages/user/EventMenuPage';
import { BookingCheckoutPage } from './pages/user/BookingCheckoutPage';
import { OrderSuccessPage } from './pages/user/OrderSuccessPage';
import { UserOrdersPage } from './pages/user/UserOrdersPage';
import { UserOrderDetailsPage } from './pages/user/UserOrderDetailsPage';
import { LiveOrderTrackingPage } from './pages/user/LiveOrderTrackingPage';
import { MembershipPage } from './pages/user/MembershipPage';
import { UserSettingsPage } from './pages/user/UserSettingsPage';
import { EditProfilePage } from './pages/user/EditProfilePage';
import { SavedAddressesPage } from './pages/user/SavedAddressesPage';
import { AddressFormPage } from './pages/user/AddressFormPage';
import { LegalPage } from './pages/user/LegalPage';
import { NotificationsPage } from './pages/shared/NotificationsPage';
import { ChatBotPage } from './pages/shared/ChatBotPage';
import { SplashPage } from './pages/auth/SplashPage';
import { OnboardingPage } from './pages/auth/OnboardingPage';
import { LoginPage } from './pages/auth/LoginPage';
import { RegisterPage } from './pages/auth/RegisterPage';
import { ForgotPasswordPage } from './pages/auth/ForgotPasswordPage';
import { VerifyOtpPage } from './pages/auth/VerifyOtpPage';
import { ResetPasswordPage } from './pages/auth/ResetPasswordPage';

export function App() {
  return (
    <SessionProvider>
      <CartProvider>
        <BrowserRouter>
        <Routes>
          {/* Public & Auth Routes */}
          <Route path="/" element={<SplashPage />} />
          <Route path="/onboarding" element={<OnboardingPage />} />
          <Route path="/login" element={<LoginPage />} />
          <Route path="/register" element={<RegisterPage />} />
          <Route path="/forgot-password" element={<ForgotPasswordPage />} />
          <Route path="/verify-otp/:email" element={<VerifyOtpPage />} />
          <Route path="/reset-password/:email" element={<ResetPasswordPage />} />

          {/* User Shell */}
          <Route path="/user" element={<RoleShell role="User" />}>
            <Route index element={<Navigate to="home" replace />} />
            <Route path="home" element={<UserHomePage />} />
            <Route path="menu" element={<UserMenuPage />} />
            <Route path="booking" element={<BookingPage />} />
            <Route path="booking/:bookingId/menu" element={<EventMenuPage />} />
            <Route path="booking/:bookingId/checkout/address" element={<BookingCheckoutPage step="address" />} />
            <Route path="booking/:bookingId/checkout/summary/:addressId" element={<BookingCheckoutPage step="summary" />} />
            <Route path="booking/:bookingId/checkout/payment/:addressId" element={<BookingCheckoutPage step="payment" />} />
            <Route path="order-success/:txnId/:method" element={<OrderSuccessPage />} />
            <Route path="orders" element={<UserOrdersPage />} />
            <Route path="orders/:orderId" element={<UserOrderDetailsPage />} />
            <Route path="tracking/:orderId/:type" element={<LiveOrderTrackingPage />} />
            <Route path="membership" element={<MembershipPage />} />
            <Route path="notifications" element={<NotificationsPage roleLabel="User" />} />
            <Route path="chat" element={<ChatBotPage />} />
            <Route path="settings" element={<UserSettingsPage />} />
            <Route path="settings/edit-profile" element={<EditProfilePage />} />
            <Route path="settings/addresses" element={<SavedAddressesPage />} />
            <Route path="settings/addresses/add" element={<AddressFormPage mode="add" />} />
            <Route path="settings/addresses/edit/:addressId" element={<AddressFormPage mode="edit" />} />
            <Route path="legal/terms" element={<LegalPage type="terms" />} />
            <Route path="legal/privacy" element={<LegalPage type="privacy" />} />
          </Route>

          {/* Admin Shell */}
          <Route path="/admin" element={<RoleShell role="Admin" />}>
            <Route index element={<Navigate to="dashboard" replace />} />
            <Route path="dashboard" element={<AdminDashboardPage />} />
            <Route path="orders" element={<AdminOrdersPage />} />
            <Route path="menu" element={<AdminMenuPage />} />
            <Route path="menu/add" element={<AdminFoodFormPage mode="add" />} />
            <Route path="menu/edit/:id" element={<AdminFoodFormPage mode="edit" />} />
            <Route path="users" element={<AdminUsersPage />} />
            <Route path="users/:userId" element={<AdminUserDetailsPage />} />
            <Route path="notifications" element={<AdminNotificationsPage />} />
            <Route path="profile" element={<AdminProfilePage />} />
          </Route>

          {/* Delivery Shell */}
          <Route path="/delivery" element={<RoleShell role="Delivery" />}>
            <Route index element={<Navigate to="dashboard" replace />} />
            <Route path="dashboard" element={<DeliveryDashboardPage />} />
            <Route path="orders/:orderId" element={<DeliveryOrderDetailsPage />} />
            <Route path="tracking/:orderId" element={<DeliveryTrackingPage />} />
            <Route path="notifications" element={<NotificationsPage roleLabel="Delivery" />} />
            <Route path="profile" element={<DeliveryProfilePage />} />
            <Route path="profile/edit" element={<DeliveryEditProfilePage />} />
            <Route path="documents" element={<DeliveryDocumentsPage />} />
            <Route path="vehicle" element={<DeliveryVehiclePage />} />
            <Route path="support" element={<DeliverySupportPage />} />
            <Route path="chat" element={<ChatBotPage />} />
          </Route>

          <Route path="*" element={<Navigate to="/user/home" replace />} />
        </Routes>
      </BrowserRouter>
      </CartProvider>
    </SessionProvider>
  );
}

export default App;
