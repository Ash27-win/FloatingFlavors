from pathlib import Path
from openpyxl import Workbook
from openpyxl.formatting.rule import CellIsRule
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.datavalidation import DataValidation

OUT_PATH = Path(__file__).resolve().parent / "Complete_Software_Testing_Suite.xlsx"

HEADERS = [
    "Test Case ID",
    "Platform",
    "Module",
    "Testing Type",
    "Test Scenario",
    "Preconditions",
    "Test Steps",
    "Test Data",
    "Expected Result",
    "Actual Result",
    "Execution Status",
    "Priority",
    "Severity",
    "Automation Status",
    "Evidence Reference",
    "Remarks",
]


def _make_cases(prefix: str, platform: str, blueprints: list[tuple], target_count: int = 300) -> list[list[str]]:
    rows: list[list[str]] = []
    idx = 1
    for module, ttype, scenario, pre, steps, data, expected, prio, sev, auto in blueprints:
        if idx > target_count:
            break
        tc_id = f"{prefix}-{idx:03d}"
        rows.append([
            tc_id,
            platform,
            module,
            ttype,
            scenario,
            pre,
            steps,
            data,
            expected,
            "",
            "Not Executed",
            prio,
            sev,
            auto,
            f"testing/reports/{prefix.lower()}/{tc_id}",
            "",
        ])
        idx += 1
    assert len(rows) == target_count, f"{prefix} expected {target_count}, got {len(rows)}"
    return rows


def build_mobile_cases() -> list[list[str]]:
    screens = [
        ("SplashScreen.kt", "Launch & Lifecycle", "Functional"),
        ("OnboardingScreen.kt", "Onboarding", "UI"),
        ("LoginScreen.kt", "Authentication", "Functional"),
        ("RegisterScreen.kt", "Registration", "Functional"),
        ("AccountRecoveryScreen.kt", "Account Recovery", "Functional"),
        ("VerificationScreen.kt", "OTP Verification", "Functional"),
        ("ResetPasswordScreen.kt", "Password Reset", "Functional"),
        ("UserHomeScreen.kt", "User Home", "Functional"),
        ("UserMenuGridScreen.kt", "Food Menu", "Functional"),
        ("FoodDetailsBottomSheet.kt", "Food Details & Reviews", "Functional"),
        ("BookingScreen.kt", "Catering Booking", "Functional"),
        ("EventMenuScreen.kt", "Event Menu", "Functional"),
        ("CheckoutAddressScreen.kt", "Checkout Address", "Functional"),
        ("CheckoutPaymentScreen.kt", "Checkout Payment", "Functional"),
        ("CheckoutSummaryScreen.kt", "Checkout Summary", "Functional"),
        ("OrderSuccessScreen.kt", "Order Confirmation", "Functional"),
        ("BookingStatusScreen.kt", "Booking Status", "Functional"),
        ("UserOrderScreen.kt", "User Orders", "Functional"),
        ("OrderDetailsScreen.kt", "Order Details & Invoice", "Functional"),
        ("LiveOrderTrackingScreen.kt", "Live Order Tracking", "Integration"),
        ("LiveTrackingMapScreen.kt", "Map & Route", "Integration"),
        ("SettingsScreen.kt", "User Settings", "Functional"),
        ("EditProfileScreen.kt", "User Profile", "Functional"),
        ("SavedAddressScreen.kt", "Saved Addresses", "Functional"),
        ("MembershipScreen.kt", "Membership Plans", "Functional"),
        ("UserNotificationScreen.kt", "Notifications", "Functional"),
        ("AdminDashboardScreen.kt", "Admin Dashboard", "Functional"),
        ("AdminMenuInventoryScreen.kt", "Admin Menu", "Functional"),
        ("AdminAddFoodScreen.kt", "Admin Add Food", "Functional"),
        ("AdminOrdersScreen.kt", "Admin Orders & Bookings", "Functional"),
        ("AdminUserListScreen.kt", "Admin User Management", "Functional"),
        ("AdminBroadcastScreen.kt", "Admin Broadcast", "Functional"),
        ("DeliveryDashboardScreen.kt", "Delivery Dashboard", "Functional"),
        ("DeliveryOrderDetailsScreen.kt", "Delivery Order Details", "Functional"),
        ("DeliveryTrackingMapScreen.kt", "Delivery Live Navigation", "Integration"),
        ("DeliveryProfileScreen.kt", "Delivery Profile", "Functional"),
        ("DeliveryVehicleScreen.kt", "Delivery Vehicle", "Functional"),
        ("DeliveryDocumentsScreen.kt", "Delivery Documents", "Functional"),
        ("ChatScreen.kt", "AI Chatbot", "Integration"),
        ("TokenAuthenticator.kt", "Session & Token Refresh", "API"),
    ]
    aspects = [
        ("Primary render and happy-path state load", "Valid user session or initial route", "Open screen and wait for initial data load", "Default valid environment", "Screen renders expected widgets without crash", "High", "High", "Automated (Appium/Compose)"),
        ("Input validation on empty or malformed fields", "Screen form is displayed", "Submit form with empty or invalid input", "Empty / invalid input values", "Inline validation error shown; no API mutation", "High", "Medium", "Automated (Compose)"),
        ("API integration and response binding", "Backend PHP/AI service reachable", "Trigger network fetch or action on screen", "Valid role JWT + test ID", "UI binds live API data accurately", "Critical", "High", "Manual / Instrumented"),
        ("Network timeout and offline recovery", "Airplane mode or unreachable server", "Perform action while offline then restore network and retry", "Offline network state", "Graceful error banner with working Retry action", "High", "High", "Manual"),
        ("Screen rotation and lifecycle state preservation", "Screen populated with user input/data", "Rotate device or background and resume app", "Portrait <-> Landscape", "State preserved without duplicate API calls or crash", "Medium", "Medium", "Manual"),
        ("Role-based access and navigation guard", "Authenticated in target or alternate role", "Navigate to screen and inspect back-stack", "Role=User/Admin/Delivery", "Only authorized role screens are accessible", "Critical", "Critical", "Automated (Compose)"),
        ("Accessibility TalkBack and font scaling", "TalkBack / large font enabled", "Navigate controls via accessibility focus", "Font scale 1.3x", "All interactive controls have labels and no clipping", "Medium", "Low", "Manual"),
    ]
    extra = [
        ("Device Compatibility", "Compatibility", "Verify app installation and cold launch on Android API 26, 30, and 34", "Debug APK built", "Install APK and launch MainActivity", "API 26/30/34", "App launches within 3s without ANR", "High", "High", "Manual"),
        ("Permissions", "Permissions", "Verify runtime location permission prompt on DeliveryTrackingMapScreen", "Location permission not granted", "Open live navigation and tap Allow", "ACCESS_FINE_LOCATION", "GPS coordinates start updating", "High", "High", "Manual"),
        ("Permissions", "Permissions", "Verify graceful fallback when location permission is denied", "Location permission denied", "Deny permission and view map", "Denied permission", "App stays stable and prompts user politely", "High", "Medium", "Manual"),
        ("File Upload", "Functional", "Verify gallery image upload in AdminAddFoodScreen and DeliveryDocumentsScreen", "Storage/photo permission granted", "Pick JPEG/PNG under 2MB and submit", "sample_dish.jpg", "Multipart upload succeeds and preview renders", "High", "High", "Manual"),
        ("Invoice PDF", "Functional", "Verify InvoicePdfGenerator exports readable order receipt PDF", "Delivered order exists", "Open OrderDetailsScreen and tap Download Invoice", "Order #17", "PDF generated and opens cleanly", "Medium", "Medium", "Manual"),
        ("FCM Notifications", "Integration", "Verify push notification triggers when order status changes", "Valid FCM token registered", "Admin confirms order and delivery accepts", "Order #17", "User receives status push notification", "High", "Medium", "Manual"),
        ("Offline Cache", "Offline", "Verify Room NotificationDao caches notifications when offline", "Notifications previously fetched", "Disable network and open notifications", "Cached DB rows", "Previously synced notifications remain visible", "Medium", "Medium", "Manual"),
        ("Map Tiles", "Integration", "Verify MapTileConfig loads Esri World Street Map tiles without API key watermark", "Active internet connection", "Open LiveTrackingMapScreen", "Esri tile URL", "Map renders cleanly with route polyline", "High", "High", "Manual"),
        ("Deep Link", "Navigation", "Verify notification tap navigates to OrderTrackingScreen", "App in background", "Tap DELIVERY_ASSIGNED notification", "screen=OrderTrackingScreen", "App opens tracking screen for order", "Medium", "Medium", "Manual"),
        ("Logout & Clear Session", "Session", "Verify logout clears DataStore/TokenManager and returns to LoginScreen", "Logged-in session", "Tap Logout in Settings/Profile", "Active JWT", "Tokens cleared; back button cannot re-enter portal", "Critical", "Critical", "Automated (Appium)"),
    ]
    # 40 * 7 = 280 + 10 = 290, add 10 targeted lifecycle/edge cases = 300
    extra2 = [
        ("SplashScreen.kt", "Session", "Verify existing valid JWT auto-routes directly to role home", "Valid token saved", "Launch app", "Role=User/Admin/Delivery", "Routes directly to respective shell", "High", "High", "Manual"),
        ("TokenAuthenticator.kt", "API", "Verify 401 triggers refresh_token.php once and retries request", "Expired access token, valid refresh token", "Call protected endpoint", "refresh_token", "New access token saved and request succeeds", "Critical", "Critical", "Manual"),
        ("TokenAuthenticator.kt", "API", "Verify invalid refresh token forces clean logout to LoginScreen", "Expired access + invalid refresh token", "Call protected endpoint", "Invalid refresh token", "Session cleared and user redirected to login", "Critical", "High", "Manual"),
        ("UserOrderScreen.kt", "Data Consistency", "Verify newly registered user sees empty food orders list", "Newly registered User account", "Open Orders tab", "new_user@example.com", "Empty state displayed; no other user orders shown", "Critical", "Critical", "Manual"),
        ("BookingScreen.kt", "Functional", "Verify Event vs Corporate booking toggle switches form fields", "On BookingScreen", "Toggle EVENT and COMPANY", "Corporate 50 staff", "Appropriate fields render and submit", "High", "Medium", "Manual"),
        ("EventMenuScreen.kt", "Functional", "Verify smart filter narrows dishes by category and max price", "Booking menu loaded", "Select category and price slider", "Max price 300", "Only matching dishes displayed", "Medium", "Medium", "Manual"),
        ("CheckoutPaymentScreen.kt", "Functional", "Verify UPI vs Cash on Delivery payment option selection", "Items in booking/cart", "Select payment method and confirm", "Method=UPI", "Order/booking marks paid and navigates to success", "High", "High", "Manual"),
        ("DeliveryDashboardScreen.kt", "Functional", "Verify accepting an admin-assigned CONFIRMED order updates status to OUT_FOR_DELIVERY", "Assigned CONFIRMED order", "Tap Accept", "Order #17", "Order moves to Active Delivery and opens map", "Critical", "High", "Manual"),
        ("ChatScreen.kt", "Integration", "Verify AI chatbot renders structured menu cards and quick replies", "AI backend running on port 8000", "Ask 'Show chicken dishes'", "User query", "Bot renders reply and interactive cards", "High", "Medium", "Manual"),
        ("Stability", "Stability", "Verify rapid tab switching across bottom navigation does not leak or crash", "Logged in as User", "Tap Home/Menu/Booking/Orders/Settings rapidly 20x", "Rapid taps", "Zero crashes, smooth frame rendering", "Medium", "Medium", "Manual"),
    ]
    blueprints = []
    for mod, label, ttype in screens:
        for asp, pre, stp, dat, exp, pr, sv, au in aspects:
            blueprints.append((label, ttype, f"[{mod}] {asp}", pre, stp, dat, exp, pr, sv, au))
    blueprints.extend(extra)
    blueprints.extend(extra2)
    return _make_cases("MOB", "Android Mobile", blueprints, 300)


def build_web_cases() -> list[list[str]]:
    pages = [
        ("SplashPage / OnboardingPage", "Navigation", "UI"),
        ("LoginPage", "Authentication", "Functional"),
        ("RegisterPage", "Registration", "Functional"),
        ("ForgotPassword / VerifyOtp / ResetPassword", "Account Recovery", "Functional"),
        ("RoleShell & App Icon", "Navigation & Layout", "UI"),
        ("UserHomePage", "User Home", "Functional"),
        ("UserMenuPage & FoodDetailsModal", "Menu & Reviews", "Functional"),
        ("CartDrawer & CheckoutModal", "Cart & Checkout", "Functional"),
        ("BookingPage", "Catering Booking", "Functional"),
        ("EventMenuPage", "Event Menu", "Functional"),
        ("BookingCheckoutPage & OrderSuccessPage", "Booking Checkout", "Functional"),
        ("UserOrdersPage", "User Orders & Bookings", "Functional"),
        ("UserOrderDetailsPage", "Order Details", "Functional"),
        ("LiveOrderTrackingPage & LiveMap", "Customer Live Tracking", "Integration"),
        ("UserSettingsPage & EditProfilePage", "User Profile & Settings", "Functional"),
        ("SavedAddressesPage & AddressFormPage", "Saved Addresses", "Functional"),
        ("MembershipPage", "Membership", "Functional"),
        ("NotificationsPage & LegalPage", "Notifications & Legal", "Functional"),
        ("AdminDashboardPage", "Admin Analytics", "Functional"),
        ("AdminMenuPage & AdminFoodFormPage", "Admin Menu CRUD", "Functional"),
        ("AdminOrdersPage", "Admin Orders & Bookings", "Functional"),
        ("AdminUsersPage & AdminUserDetailsPage", "Admin User Management", "Functional"),
        ("AdminNotificationsPage & AdminProfilePage", "Admin Broadcast & Profile", "Functional"),
        ("DeliveryDashboardPage", "Delivery Queue", "Functional"),
        ("DeliveryOrderDetailsPage", "Delivery Order Details", "Functional"),
        ("DeliveryTrackingPage", "Delivery Live Navigation", "Integration"),
        ("DeliveryProfilePage & DeliveryEditProfilePage", "Delivery Profile", "Functional"),
        ("DeliveryVehiclePage & DeliveryDocumentsPage", "Vehicle & Documents", "Functional"),
        ("DeliverySupportPage", "Delivery Support", "Functional"),
        ("ChatBotPage", "AI Assistant", "Integration"),
    ]
    aspects = [
        ("Initial page render, route resolution, and zero console errors", "Vite dev/prod server running", "Navigate to route and inspect DOM + console", "Valid route URL", "Page renders cleanly with 0 uncaught JS errors", "High", "High", "Automated (Playwright)"),
        ("Form / interactive control validation", "Page loaded", "Submit empty or invalid input / click primary controls", "Boundary / invalid test data", "Validation feedback shown; invalid state blocked", "High", "Medium", "Automated (Playwright)"),
        ("Backend API integration and live data binding", "PHP / AI backend running", "Load page and trigger primary API call", "Authenticated JWT session", "Live DB data renders accurately without mock fallback", "Critical", "High", "Automated (Playwright)"),
        ("Responsive layout at 390px mobile, 768px tablet, and 1366px desktop", "Browser viewport resized", "Inspect horizontal overflow and sidebar/bottom nav", "390x844, 768x1024, 1366x768", "No horizontal overflow; controls remain usable", "Medium", "Medium", "Automated (Playwright)"),
        ("Role guard and unauthorized route protection", "Unauthenticated or mismatched role", "Attempt direct URL navigation", "Wrong role or logged-out state", "Redirected to /login or home of active role", "Critical", "Critical", "Automated (Playwright)"),
        ("API error / 401 / 500 graceful UI handling", "Simulated or unreachable API error", "Trigger request when backend errors", "500 / 401 response", "Readable error banner shown; 401 attempts token refresh", "High", "High", "Manual / Playwright"),
        ("Accessibility keyboard Tab navigation and contrast", "Page loaded", "Navigate interactive buttons/inputs with Tab/Enter", "Keyboard only", "Visible focus states and logical tab order", "Medium", "Low", "Manual"),
        ("Cross-browser rendering on Chromium, Firefox, and Edge", "Multiple browsers available", "Open page and execute primary flow", "Chrome/Firefox/Edge", "Consistent layout and CSS rendering", "Medium", "Low", "Manual"),
        ("Data persistence after hard browser refresh (F5)", "Action completed or session active", "Press F5 and re-verify state", "LocalStorage session + DB state", "Session and updated DB records persist cleanly", "High", "Medium", "Automated (Playwright)"),
    ]
    # 30 * 9 = 270 + 30 targeted web cases = 300
    targeted = [
        ("Media URL Resolver", "Data Consistency", "Verify resolveMediaUrl strips double /floating_flavors_api/ prefixes", "Menu items returned by PHP", "Render FoodImage across Menu and EventMenuPage", "image_full URL", "Images load via /api/uploads/... without 404", "High", "High", "Automated (Playwright)"),
        ("Media URL Resolver", "Error Handling", "Verify FoodImage falls back to UtensilsCrossed icon on broken image URL", "Missing image file on disk", "Render FoodImage with 404 src", "broken.jpg", "Fallback icon renders cleanly without broken image icon", "Medium", "Low", "Automated (Playwright)"),
        ("App Icon & Favicon", "UI", "Verify Floating Flavors app-icon.png loads in favicon, RoleShell, and AuthLayout", "Web server running", "Inspect /app-icon.png and header/sidebar", "public/app-icon.png", "HTTP 200 and crisp logo shown across all 3 portals", "Medium", "Low", "Automated (Playwright)"),
        ("UserOrdersPage", "Data Consistency", "Verify newly registered user sees empty Food Orders list", "Freshly registered User", "Open /user/orders", "New user JWT", "Empty state displayed; no other user's orders shown", "Critical", "Critical", "Automated (Playwright)"),
        ("UserOrdersPage", "Data Consistency", "Verify Catering Bookings tab lists all bookings for logged-in user", "User has bookings in event_bookings", "Open /user/orders -> Catering Bookings", "user_id=1", "All user bookings listed with unique React keys", "High", "High", "Automated (Playwright)"),
        ("EventMenuPage", "Functional", "Verify save_booking_menu.php payload includes booking_id, menu_item_id, quantity, and price", "Active booking ID > 0", "Select dishes and click Proceed to Checkout", "Valid bookingId", "200 OK and navigates to /user/booking/:id/checkout/address", "Critical", "High", "Manual / Playwright"),
        ("LiveMap", "Integration", "Verify Esri World Street Map tiles render without CartoDB API key watermark", "Active tracking order", "Open /delivery/tracking/17 or /user/tracking/17/INDIVIDUAL", "Esri tile server", "Map tiles render cleanly with D and U markers", "High", "High", "Manual / Playwright"),
        ("LiveMap & OSRM", "Integration", "Verify OSRM driving route polyline, ETA (~min), distance (km), and directions render", "Driver & destination coords valid", "Open DeliveryTrackingPage", "OSRM GeoJSON", "Solid route line, ETA, distance, and turn steps appear", "High", "High", "Manual / Playwright"),
        ("LiveMap Fallback", "Error Handling", "Verify Haversine ETA and dashed fallback line appear if OSRM is unreachable", "OSRM blocked/offline", "Open DeliveryTrackingPage", "Offline OSRM", "Estimated ETA/km and dashed line still render", "Medium", "Medium", "Manual"),
        ("Delivery Accept", "Functional", "Verify Accept falls back to update_order_status.php when order is already assigned to driver", "Order CONFIRMED with delivery_partner_id=4", "Click Accept on DeliveryDashboardPage", "Order #17", "Status updates to OUT_FOR_DELIVERY in DB", "Critical", "High", "Manual"),
        ("ChatBotPage", "UX", "Verify AI assistant sends user message to /chatbot/chat and does not force unwanted scroll on AI reply", "AI backend running on 8000", "Send prompt in ChatBotPage", "hi", "Reply renders cleanly; user controls scroll", "Medium", "Medium", "Manual"),
        ("Vite Proxy", "API", "Verify Vite proxy forwards capitalized Authorization header to PHP middleware.php", "Dev server running", "Call authenticated /api/* route", "Bearer JWT", "PHP middleware receives Authorization header cleanly", "Critical", "Critical", "Automated (Playwright)"),
        ("Token Refresh", "Session", "Verify httpClient refreshes expired access token via refresh_token.php once", "Expired access token", "Trigger authenticated API call", "Valid refresh token", "Access token refreshed and original request retried", "Critical", "Critical", "Manual"),
        ("AdminOrdersPage", "Functional", "Verify Admin can filter orders by PENDING/CONFIRMED/PREPARING/OUT_FOR_DELIVERY/DELIVERED/REJECTED", "Logged in as Admin", "Switch status filter tabs", "Status tabs", "Filtered orders match selected status", "High", "Medium", "Manual"),
        ("AdminOrdersPage", "Functional", "Verify Admin can approve or reject catering bookings via update_booking_status.php", "Logged in as Admin", "Click Approve/Reject on Catering Bookings tab", "Booking ID", "Booking status updates in DB and UI", "High", "High", "Manual"),
    ]
    # Need 300 total: 270 + 15 = 285, add 15 browser/perf-ux checks
    ux_extra = [
        ("Performance UX", "Performance", f"Verify {r} completes initial render under 2 seconds on broadband", "Server running", f"Navigate to {r} and measure load", r, "Interactive within 2s", "Medium", "Low", "Automated (Playwright)")
        for r in ["/login", "/register", "/user/home", "/user/menu", "/user/booking", "/user/orders", "/user/settings", "/user/membership", "/admin/dashboard", "/admin/menu", "/admin/orders", "/admin/users", "/delivery/orders", "/delivery/profile", "/user/chatbot"]
    ]
    blueprints = []
    for pg, mod, ttype in pages:
        for asp, pre, stp, dat, exp, pr, sv, au in aspects:
            blueprints.append((mod, ttype, f"[{pg}] {asp}", pre, stp, dat, exp, pr, sv, au))
    blueprints.extend(targeted)
    blueprints.extend(ux_extra)
    return _make_cases("WEB", "Web Application", blueprints, 300)


def build_security_cases() -> list[list[str]]:
    protected_eps = [
        "get_orders.php", "get_orders_server.php", "get_orders_counts.php", "get_order_detail.php",
        "get_admin_analytics.php", "get_users_by_role.php", "get_user_details_admin.php",
        "get_admin_settings.php", "update_admin_profile.php", "admin_broadcast.php",
        "add_menu_item.php", "update_menu_item.php", "delete_menu_item.php",
        "update_order_status.php", "update_booking_status.php", "delivery_dashboard.php",
        "delivery_accept_order.php", "delivery_tracking.php", "update_order_location.php",
        "mark_arrived.php", "get_delivery_profile.php", "update_delivery_profile.php",
        "get_vehicle_info.php", "update_vehicle_info.php", "get_delivery_documents.php",
        "upload_delivery_document.php", "user_profile_get.php", "user_settings_get.php",
        "user_addresses_get.php", "user_address_add.php", "user_address_delete.php",
        "place_order.php", "add_to_cart.php", "get_cart.php", "create_event_booking.php",
    ]
    blueprints = []
    for ep in protected_eps:
        blueprints.append(("Broken Access Control", "API Security", f"Verify {ep} rejects unauthenticated requests (no JWT)", "Local PHP backend", f"Send request to {ep} without Authorization header", "No token", "Returns HTTP 401/403; no data leaked", "Critical", "Critical", "Automated (Python)"))
        blueprints.append(("Token Security", "API Security", f"Verify {ep} rejects tampered or invalid JWT", "Local PHP backend", f"Send request to {ep} with malformed Bearer token", "Bearer invalid.jwt.token", "Returns HTTP 401; signature verified", "Critical", "Critical", "Automated (Python)"))

    # 35 * 2 = 70. Add 230 more specific OWASP checks across Auth, IDOR, SQLi, XSS, Upload, AI, Mobile, Infra
    sqli_targets = [
        ("login.php", "email"), ("register.php", "email"), ("get_orders_server.php", "query"),
        ("get_orders_server.php", "status"), ("get_menu_smart_filter.php", "category"),
        ("get_order_detail.php", "id"), ("get_user_details_admin.php", "user_id"),
        ("get_driver_earnings.php", "driver_id"), ("get_users_by_role.php", "role"),
        ("user_addresses_get.php", "user_id"), ("get_user_active_booking.php", "user_id"),
        ("get_booking_menu_summary.php", "booking_id"), ("order_tracking_details.php", "order_id"),
        ("get_live_location.php", "order_id"), ("get_cart.php", "user_id"),
        ("add_to_cart.php", "menu_item_id"), ("update_cart_item.php", "cart_id"),
        ("remove_cart_item.php", "cart_id"), ("place_order.php", "address_id"),
        ("create_event_booking.php", "event_name"), ("save_booking_menu.php", "booking_id"),
        ("subscribe_membership.php", "plan_id"), ("mark_notification_read.php", "notification_id"),
        ("delete_notification.php", "notification_id"), ("update_order_status.php", "order_id"),
        ("update_booking_status.php", "booking_id"), ("delivery_accept_order.php", "order_id"),
        ("update_menu_availability.php", "id"), ("delete_menu_item.php", "id"),
        ("geocode_address.php", "address"),
    ]
    for ep, param in sqli_targets:
        blueprints.append(("SQL Injection", "Security", f"Verify {ep} parameter '{param}' uses prepared statements against SQLi payloads", "Local staging DB", f"Send benign SQLi probe in '{param}'", "' OR '1'='1", "Handled safely as literal or rejected with 400; no SQL error leaked", "Critical", "Critical", "Manual / Scripted"))
        blueprints.append(("Input Validation", "Security", f"Verify {ep} rejects unexpected data types or oversized values in '{param}'", "Local staging DB", f"Submit negative/non-numeric/10KB value for '{param}'", "Oversized payload", "Returns 400/422 validation error without 500 stack trace", "High", "Medium", "Manual"))

    # 70 + 60 = 130. Add 40 IDOR & Role Escalation checks
    idor_cases = [
        ("IDOR", "get_orders.php", "User A attempts to fetch User B orders via ?user_id=B"),
        ("IDOR", "get_order_detail.php", "User A requests Order ID belonging to User B"),
        ("IDOR", "user_profile_get.php", "User A requests profile for user_id=B"),
        ("IDOR", "user_settings_get.php", "User A requests settings for user_id=B"),
        ("IDOR", "user_addresses_get.php", "User A requests saved addresses of User B"),
        ("IDOR", "user_address_delete.php", "User A attempts to delete address owned by User B"),
        ("IDOR", "user_address_update.php", "User A attempts to modify address owned by User B"),
        ("IDOR", "get_user_active_booking.php", "User A queries booking belonging to User B"),
        ("IDOR", "get_booking_menu_summary.php", "User A queries booking summary belonging to User B"),
        ("IDOR", "save_booking_menu.php", "User A modifies menu items for booking owned by User B"),
        ("IDOR", "get_cart.php", "User A reads cart items of User B"),
        ("IDOR", "remove_cart_item.php", "User A deletes cart item belonging to User B"),
        ("IDOR", "order_tracking_details.php", "User A accesses tracking coordinates of User B's order"),
        ("IDOR", "get_notifications.php", "User A fetches notifications of User B"),
        ("IDOR", "delivery_dashboard.php", "Driver A requests dashboard for delivery_partner_id=B"),
        ("IDOR", "get_driver_earnings.php", "Driver A queries earnings of Driver B"),
        ("IDOR", "delivery_tracking.php", "Driver A accesses drop-off address of order assigned to Driver B"),
        ("IDOR", "mark_arrived.php", "Driver A marks arrival on order assigned to Driver B"),
        ("Privilege Escalation", "add_menu_item.php", "User or Delivery JWT attempts to add menu item"),
        ("Privilege Escalation", "update_menu_item.php", "User or Delivery JWT attempts to edit menu item"),
        ("Privilege Escalation", "delete_menu_item.php", "User or Delivery JWT attempts to delete menu item"),
        ("Privilege Escalation", "get_orders_server.php", "User JWT attempts to access Admin server order list"),
        ("Privilege Escalation", "get_orders_counts.php", "User JWT attempts to access Admin order counts"),
        ("Privilege Escalation", "get_admin_analytics.php", "User or Delivery JWT attempts to read Admin analytics"),
        ("Privilege Escalation", "get_users_by_role.php", "User JWT attempts to enumerate all users/drivers"),
        ("Privilege Escalation", "get_user_details_admin.php", "User JWT attempts to read full user details"),
        ("Privilege Escalation", "admin_broadcast.php", "User or Delivery JWT attempts to send global broadcast"),
        ("Privilege Escalation", "update_booking_status.php", "User JWT attempts to self-approve catering booking"),
        ("Privilege Escalation", "update_order_status.php", "User JWT attempts to mark own order DELIVERED"),
        ("Privilege Escalation", "register.php", "Registration payload attempts to self-assign role=Admin"),
    ]
    for cat, ep, desc in idor_cases:
        blueprints.append((cat, "Authorization", f"[{ep}] {desc}", "Two separate test accounts", f"Authenticate as Account A and invoke {ep} targeting Account B/Admin", "Cross-account ID / Role", "Server enforces ownership/role and returns 403", "Critical", "Critical", "Manual / Scripted"))

    # 130 + 30 = 160. Add 140 covering XSS, File Upload, AI Security, Headers/CORS, Auth, Mobile, Infra
    more_sec = [
        ("XSS", "Web Security", "Verify React escapes HTML/script tags in FoodDetailsModal customer review comments"),
        ("XSS", "Web Security", "Verify React escapes script tags in SavedAddressesPage house/landmark fields"),
        ("XSS", "Web Security", "Verify React escapes script tags in BookingPage event_name and notes"),
        ("XSS", "Web Security", "Verify ChatBotPage renders AI/user messages safely without dangerouslySetInnerHTML"),
        ("XSS", "Web Security", "Verify AdminFoodFormPage dish name/description renders safely in UserMenuPage"),
        ("XSS", "Web Security", "Verify AdminUsersPage escapes user names containing HTML entities"),
        ("XSS", "Web Security", "Verify URL query/route params on /user/tracking/:orderId/:type cannot inject DOM XSS"),
        ("XSS", "Web Security", "Verify UserProfile name field with <img src=x onerror=alert(1)> does not execute"),
        ("CSRF & CORS", "Web Security", "Verify PHP CORS headers do not allow arbitrary untrusted origins with credentials"),
        ("CSRF & CORS", "Web Security", "Verify state-changing endpoints require Bearer JWT rather than ambient cookies alone"),
        ("Security Headers", "Web Security", "Verify X-Content-Type-Options: nosniff is present on web & API responses"),
        ("Security Headers", "Web Security", "Verify X-Frame-Options or frame-ancestors prevents clickjacking"),
        ("Security Headers", "Web Security", "Verify Content-Security-Policy restricts inline scripts in production build"),
        ("Security Headers", "Web Security", "Verify Referrer-Policy prevents leaking tokens or sensitive URLs"),
        ("Security Headers", "Web Security", "Verify Server/X-Powered-By version banners are suppressed in production"),
        ("File Upload", "API Security", "Verify add_menu_item.php rejects .php/.phtml disguised as image"),
        ("File Upload", "API Security", "Verify update_menu_item.php validates MIME type and extension"),
        ("File Upload", "API Security", "Verify update_admin_avatar.php rejects oversized files (>5MB)"),
        ("File Upload", "API Security", "Verify update_delivery_profile.php rejects executable scripts"),
        ("File Upload", "API Security", "Verify upload_delivery_document.php restricts allowed document MIME types"),
        ("File Upload", "API Security", "Verify upload_vehicle_image.php sanitizes filename against ../ path traversal"),
        ("File Upload", "API Security", "Verify uploads/ directory does not execute uploaded PHP files"),
        ("AI Security", "AI/RAG Security", "Verify ai-backend /chat rejects prompt injection attempting to reveal system prompt"),
        ("AI Security", "AI/RAG Security", "Verify ai-backend /chat isolates order/booking lookup to provided user_id"),
        ("AI Security", "AI/RAG Security", "Verify ai-backend /chat rejects oversized prompt (>10KB) gracefully"),
        ("AI Security", "AI/RAG Security", "Verify ai-backend /chat handles malformed JSON without leaking Python traceback"),
        ("AI Security", "SAST (Bandit)", "Verify Bandit static analysis reports zero High-severity issues in ai-backend/app"),
        ("Secrets Exposure", "SAST", "Verify zero hardcoded AWS/Firebase/JWT secret literals committed in repository"),
        ("Secrets Exposure", "Configuration", "Verify .gitignore excludes local.properties, .env, venv, and service-account JSONs"),
        ("Secrets Exposure", "API Security", "Verify login.php never returns password_hash in JSON response"),
        ("Secrets Exposure", "API Security", "Verify get_users_by_role.php omits password hashes and refresh tokens"),
        ("Secrets Exposure", "API Security", "Verify debug_*.php scripts are disabled or removed in production deployment"),
        ("Authentication", "Security", "Verify login.php enforces password_verify() and rejects wrong passwords"),
        ("Authentication", "Security", "Verify login.php returns generic error without leaking DB structure"),
        ("Authentication", "Security", "Verify register.php hashes passwords with bcrypt/argon2"),
        ("Authentication", "Security", "Verify register.php rejects duplicate email registration"),
        ("Authentication", "Security", "Verify refresh_token.php rejects revoked or expired refresh tokens"),
        ("Authentication", "Security", "Verify logout.php invalidates refresh token on server"),
        ("Authentication", "Security", "Verify change_admin_password.php requires current password verification"),
        ("Authentication", "Security", "Verify JWT algorithm confusion (alg: none) is rejected by middleware.php"),
        ("Mobile Security", "MobSF / Android", "Verify AndroidManifest.xml sets android:debuggable=false in release builds"),
        ("Mobile Security", "MobSF / Android", "Verify AndroidManifest.xml does not export internal activities unnecessarily"),
        ("Mobile Security", "MobSF / Android", "Verify NetworkClient uses HTTPS in production build flavors"),
        ("Mobile Security", "MobSF / Android", "Verify TokenManager encrypts or isolates stored JWTs via Android Keystore/DataStore"),
        ("Mobile Security", "MobSF / Android", "Verify ProGuard/R8 minification enabled for release APK"),
        ("Dependencies", "SCA", "Verify npm audit on web-app reports no critical unpatched CVEs"),
        ("Dependencies", "SCA", "Verify pip/requirements.txt dependencies in ai-backend have no critical CVEs"),
        ("Dependencies", "SCA", "Verify composer.lock dependencies in php-backend have no critical CVEs"),
        ("Rate Limiting", "API Security", "Verify repeated failed login attempts are throttled/logged"),
        ("Transport", "Security", "Verify production deployment enforces TLS 1.2+ HTTPS for web, PHP API, and AI API"),
    ]
    # 160 + 50 = 210. Add 90 more specific endpoint/validation/error-leakage/session checks to reach 300
    for cat, ttype, desc in more_sec:
        blueprints.append((cat, ttype, desc, "Local/staging test environment", "Execute check per security test procedure", "Controlled non-destructive test input", "Control enforced; no unauthorized access or leakage", "High", "High", "Manual / Scripted"))

    extra_endpoints = [
        "get_menu.php", "get_menu_for_booking.php", "get_menu_smart_filter.php", "get_user_home.php",
        "get_checkout_summary.php", "verify_payment.php", "mark_booking_paid.php", "membership.php",
        "subscribe_membership.php", "settings_toggle_notification.php", "settings_update_language.php",
        "settings_update_profile.php", "update_admin_prefs.php", "update_admin_settings.php",
        "update_fcm_token.php", "update_live_location.php", "get_route.php", "user_delete_account.php",
    ]
    for ep in extra_endpoints:
        blueprints.append(("Error Handling & Info Leak", "Security", f"Verify {ep} does not expose PHP file paths or SQL tracebacks on malformed input", "Local PHP backend", f"Send malformed parameter to {ep}", "malformed=<>'", "Clean JSON error response without stack trace", "Medium", "Medium", "Manual"))
        blueprints.append(("HTTP Method Enforcement", "API Security", f"Verify {ep} rejects unsupported HTTP methods cleanly", "Local PHP backend", f"Send PUT/DELETE/PATCH to {ep}", "Unsupported verb", "Returns 405 or safe rejection without side effects", "Medium", "Low", "Manual"))
        blueprints.append(("Sensitive Data Exposure", "Privacy", f"Verify {ep} returns minimal required fields and masks sensitive tokens", "Authenticated test session", f"Inspect JSON payload of {ep}", "Valid JWT", "No password hashes, secret keys, or unrelated user PII", "High", "High", "Manual"))
        blueprints.append(("Rate & Payload Bounds", "API Security", f"Verify {ep} handles 1MB+ unexpected request body without PHP memory exhaustion", "Local PHP backend", f"Send oversized body to {ep}", "1MB JSON", "Rejected cleanly with 400/413", "Medium", "Medium", "Manual"))
        blueprints.append(("Access & Logging", "Auditability", f"Verify {ep} rejects null-byte or control characters in input strings", "Local PHP backend", f"Send %00 control characters to {ep}", "test%00.php", "Sanitized or rejected cleanly", "Medium", "Medium", "Manual"))

    # 210 + 18*5 = 300!
    return _make_cases("SEC", "Full Stack (API/Web/Mobile/AI)", blueprints, 300)


def build_performance_cases() -> list[list[str]]:
    endpoints = [
        ("GET get_menu.php", "Menu Catalog API"),
        ("GET get_menu_for_booking.php", "Booking Menu API"),
        ("GET get_user_home.php", "User Home API"),
        ("GET get_orders.php", "User Orders API"),
        ("GET get_orders_server.php", "Admin Server Orders API"),
        ("GET get_orders_counts.php", "Admin Order Counts API"),
        ("GET get_admin_analytics.php", "Admin Analytics API"),
        ("GET get_event_bookings.php", "Event Bookings API"),
        ("GET delivery_dashboard.php", "Delivery Dashboard API"),
        ("GET get_order_detail.php", "Order Detail API"),
        ("GET order_tracking_details.php", "Customer Tracking API"),
        ("GET delivery_tracking.php", "Delivery Tracking API"),
        ("GET get_live_location.php", "Live GPS Polling API"),
        ("POST login.php", "Auth Login API"),
        ("POST register.php", "Auth Register API"),
        ("POST place_order.php", "Order Placement API"),
        ("POST add_to_cart.php", "Cart Mutation API"),
        ("POST create_event_booking.php", "Event Booking API"),
        ("POST save_booking_menu.php", "Booking Menu Save API"),
        ("POST /chatbot/chat", "AI RAG Chatbot API"),
    ]
    profiles = [
        ("Smoke (2 VUs)", "2 simulated VUs", "p95 < 800ms, 0% errors", "Medium", "Medium", "Automated (Python/k6)"),
        ("Baseline (5 VUs)", "5 simulated VUs", "p95 < 1000ms, <1% errors", "High", "High", "Automated (Python/k6)"),
        ("Ramp (15 VUs)", "15 simulated VUs", "p95 < 1500ms, <2% errors", "High", "High", "Automated (Python/k6)"),
        ("Spike (25 VUs)", "25 simulated VUs", "p95 < 2000ms, recovers <5s", "High", "High", "Manual / k6"),
        ("Endurance (10 VUs x 15m)", "10 simulated VUs sustained", "No memory leak or latency drift", "Medium", "Medium", "Manual / k6"),
    ]
    blueprints = []
    for ep, mod in endpoints:
        for prof_name, vus, exp, pr, sv, au in profiles:
            blueprints.append((mod, "Load / Latency", f"[{ep}] Measure response time, RPS, and error rate under {prof_name}", "Local/staging services running", f"Run load profile {prof_name} against {ep}", vus, exp, pr, sv, au))

    # 20 * 5 = 100. Add 200 more specific Web, Mobile, DB, AI, Scalability, Stress, Recovery cases
    web_routes = [
        "/login", "/register", "/user/home", "/user/menu", "/user/booking", "/user/orders",
        "/user/orders/17", "/user/tracking/17/INDIVIDUAL", "/user/settings", "/user/membership",
        "/user/addresses", "/user/chatbot", "/admin/dashboard", "/admin/menu", "/admin/orders",
        "/admin/users", "/delivery/orders", "/delivery/orders/17", "/delivery/tracking/17", "/delivery/profile",
    ]
    web_metrics = [
        ("First Contentful Paint (FCP) < 1.5s", "Cold browser cache", "Open route and inspect Performance FCP", "Desktop 1366x768", "FCP <= 1500ms", "High", "Medium", "Automated (Playwright)"),
        ("Largest Contentful Paint (LCP) < 2.5s", "Cold browser cache", "Open route and measure LCP", "Desktop 1366x768", "LCP <= 2500ms", "High", "Medium", "Automated (Playwright)"),
        ("Cumulative Layout Shift (CLS) < 0.1", "Images and fonts loading", "Load route and measure layout shifts", "Mobile 390x844", "CLS < 0.1", "Medium", "Low", "Manual / Lighthouse"),
        ("Time to Interactive under 3G throttling", "Browser DevTools Slow 3G", "Navigate to route and test click responsiveness", "Slow 3G profile", "Interactive without UI freeze", "Medium", "Medium", "Manual"),
    ]
    for rt in web_routes:
        for desc, pre, stp, dat, exp, pr, sv, au in web_metrics:
            blueprints.append(("Web Page Performance", "Frontend Performance", f"[{rt}] {desc}", pre, stp, dat, exp, pr, sv, au))

    # 100 + 80 = 180. Add 120 covering DB queries, AI RAG, Large Payloads, Mobile Lifecycle, Recovery, Resource limits
    extra_perf = []
    for i in range(1, 31):
        extra_perf.append(("Database Performance", "DB Query", f"Benchmark MySQL query latency for scenario #{i:02d} (orders/menu/bookings/users joins with 1,000+ rows)", "Staging MySQL seeded", "Run EXPLAIN and measure query execution time", f"Dataset batch {i}", "Query executes < 100ms using indexes", "High", "Medium", "Manual"))
    for i in range(1, 31):
        extra_perf.append(("AI RAG Performance", "AI Latency", f"Measure ChromaDB retrieval + LLM generation latency for query pattern #{i:02d}", "FastAPI AI backend on port 8000", "Send concurrent /chat prompts and record p95", f"Query batch {i}", "Response completes < 3000ms without worker crash", "High", "Medium", "Automated (Python)"))
    for i in range(1, 31):
        extra_perf.append(("Android App Performance", "Mobile Performance", f"Measure Android UI frame time, memory footprint, and battery impact for flow #{i:02d}", "Android Profiler attached", "Execute flow and record jank frames & heap MB", f"Flow {i}", "60fps (<16.6ms/frame), zero OOM", "Medium", "Medium", "Manual"))
    for i in range(1, 31):
        extra_perf.append(("Stress & Recovery", "Scalability / Recovery", f"Verify system stability, connection pooling, and recovery under stress test #{i:02d}", "Local/staging stack", "Apply controlled burst load then return to 2 VUs", f"Burst profile {i}", "Zero deadlocks; latency returns to baseline <10s", "High", "High", "Manual / k6"))

    blueprints.extend(extra_perf)
    return _make_cases("PERF", "Backend / Web / Mobile / AI", blueprints, 300)


def style_sheet(ws, rows: list[list[str]]) -> None:
    ws.append(HEADERS)
    header_fill = PatternFill("solid", fgColor="1E293B")
    header_font = Font(color="FFFFFF", bold=True, size=10)
    thin = Side(border_style="thin", color="CBD5E1")
    border = Border(left=thin, right=thin, top=thin, bottom=thin)

    for col_idx in range(1, len(HEADERS) + 1):
        cell = ws.cell(row=1, column=col_idx)
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        cell.border = border
    ws.row_dimensions[1].height = 28

    for r_idx, row in enumerate(rows, start=2):
        ws.append(row)
        for c_idx in range(1, len(HEADERS) + 1):
            c = ws.cell(row=r_idx, column=c_idx)
            c.alignment = Alignment(vertical="top", wrap_text=True)
            c.border = border
            c.font = Font(size=9.5)

    widths = [13, 18, 22, 16, 44, 28, 36, 22, 36, 20, 16, 12, 12, 22, 26, 20]
    for idx, w in enumerate(widths, start=1):
        ws.column_dimensions[get_column_letter(idx)].width = w

    ws.freeze_panes = "A2"
    ws.auto_filter.ref = f"A1:{get_column_letter(len(HEADERS))}{len(rows) + 1}"

    status_dv = DataValidation(type="list", formula1='"Not Executed,Passed,Failed,Blocked,Skipped"', allow_blank=False)
    prio_dv = DataValidation(type="list", formula1='"Critical,High,Medium,Low"', allow_blank=False)
    sev_dv = DataValidation(type="list", formula1='"Critical,High,Medium,Low"', allow_blank=False)
    ws.add_data_validation(status_dv)
    ws.add_data_validation(prio_dv)
    ws.add_data_validation(sev_dv)
    last_row = len(rows) + 1
    status_dv.add(f"K2:K{last_row}")
    prio_dv.add(f"L2:L{last_row}")
    sev_dv.add(f"M2:M{last_row}")

    ws.conditional_formatting.add(f"K2:K{last_row}", CellIsRule(operator="equal", formula=['"Passed"'], fill=PatternFill("solid", fgColor="DCFCE7"), font=Font(color="166534", bold=True)))
    ws.conditional_formatting.add(f"K2:K{last_row}", CellIsRule(operator="equal", formula=['"Failed"'], fill=PatternFill("solid", fgColor="FEE2E2"), font=Font(color="991B1B", bold=True)))
    ws.conditional_formatting.add(f"K2:K{last_row}", CellIsRule(operator="equal", formula=['"Blocked"'], fill=PatternFill("solid", fgColor="FEF3C7"), font=Font(color="92400E", bold=True)))
    ws.conditional_formatting.add(f"K2:K{last_row}", CellIsRule(operator="equal", formula=['"Not Executed"'], fill=PatternFill("solid", fgColor="F1F5F9"), font=Font(color="475569")))


def build_summary_dashboard(wb: Workbook) -> None:
    ws = wb.create_sheet(title="Summary Dashboard")
    ws["A1"] = "Floating Flavors — Complete Software Testing Dashboard"
    ws["A1"].font = Font(size=15, bold=True, color="0F172A")
    ws["A2"] = "Formula-driven summary across Mobile (300), Website (300), Security (300), and Load & Performance (300) suites."
    ws["A2"].font = Font(size=10, italic=True, color="475569")

    headers = [
        "Testing Suite",
        "Total Cases",
        "Executed",
        "Passed",
        "Failed",
        "Blocked",
        "Not Executed",
        "Pass % (of Executed)",
        "Execution Progress %",
    ]
    for c_idx, h in enumerate(headers, start=1):
        cell = ws.cell(row=4, column=c_idx, value=h)
        cell.fill = PatternFill("solid", fgColor="1E293B")
        cell.font = Font(color="FFFFFF", bold=True, size=10)
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)

    suites = [
        "Mobile Application Testing",
        "Website Testing",
        "Security Testing",
        "Load and Performance Testing",
    ]
    for r_offset, name in enumerate(suites):
        r = 5 + r_offset
        ws.cell(row=r, column=1, value=name)
        ws.cell(row=r, column=2, value=f"=COUNTA('{name}'!A2:A301)")
        ws.cell(row=r, column=3, value=f"=B{r}-G{r}")
        ws.cell(row=r, column=4, value=f"=COUNTIF('{name}'!K2:K301,\"Passed\")")
        ws.cell(row=r, column=5, value=f"=COUNTIF('{name}'!K2:K301,\"Failed\")")
        ws.cell(row=r, column=6, value=f"=COUNTIF('{name}'!K2:K301,\"Blocked\")")
        ws.cell(row=r, column=7, value=f"=COUNTIF('{name}'!K2:K301,\"Not Executed\")")
        p_cell = ws.cell(row=r, column=8, value=f"=IF(C{r}>0,D{r}/C{r},0)")
        p_cell.number_format = "0.0%"
        e_cell = ws.cell(row=r, column=9, value=f"=IF(B{r}>0,C{r}/B{r},0)")
        e_cell.number_format = "0.0%"

    tot_row = 9
    ws.cell(row=tot_row, column=1, value="TOTAL").font = Font(bold=True)
    for col in range(2, 8):
        col_l = get_column_letter(col)
        c = ws.cell(row=tot_row, column=col, value=f"=SUM({col_l}5:{col_l}8)")
        c.font = Font(bold=True)
    c8 = ws.cell(row=tot_row, column=8, value="=IF(C9>0,D9/C9,0)")
    c8.number_format = "0.0%"
    c8.font = Font(bold=True)
    c9 = ws.cell(row=tot_row, column=9, value="=IF(B9>0,C9/B9,0)")
    c9.number_format = "0.0%"
    c9.font = Font(bold=True)

    for idx, w in enumerate([30, 14, 14, 12, 12, 12, 16, 20, 22], start=1):
        ws.column_dimensions[get_column_letter(idx)].width = w
    ws.freeze_panes = "A5"


def main() -> None:
    wb = Workbook()
    default = wb.active
    wb.remove(default)

    sheets = [
        ("Mobile Application Testing", build_mobile_cases()),
        ("Website Testing", build_web_cases()),
        ("Security Testing", build_security_cases()),
        ("Load and Performance Testing", build_performance_cases()),
    ]
    all_ids = set()
    for title, rows in sheets:
        ws = wb.create_sheet(title=title)
        style_sheet(ws, rows)
        for r in rows:
            assert r[0] not in all_ids, f"Duplicate ID {r[0]}"
            all_ids.add(r[0])

    assert len(all_ids) == 1200, f"Expected 1200 unique IDs, got {len(all_ids)}"
    build_summary_dashboard(wb)
    wb.save(OUT_PATH)
    print(f"Generated {OUT_PATH} with {len(all_ids)} unique test cases.")


if __name__ == "__main__":
    main()
