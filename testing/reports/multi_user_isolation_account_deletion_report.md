# Floating Flavors — Multi-User Data Isolation, Account Deletion & Security Regression Report

## 1. Scope & Summary
- **Isolated Test Accounts**: `Ashwin QA` (User A), `Karthik QA` (User B), and `UserC QA` (User C) on isolated `floating_flavors_test` MySQL DB.
- **User-Specific Endpoints Audited**: 22+ user-scoped endpoints including `get_orders.php`, `get_order_detail.php`, `order_tracking_details.php`, `get_live_location.php`, `get_order_location.php`, `get_cart.php`, `get_checkout_summary.php`, `get_event_bookings.php`, `get_user_active_booking.php`, `get_booking_menu_items.php`, `get_booking_menu_summary.php`, `get_booking_Review.php`, `booking_menu_items_by_booking.php`, `save_booking_menu.php`, `save_booking_menu_items.php`, `membership.php`, `verify_payment.php`, `user_addresses_get.php`, `user_profile_get.php`, `user_settings_get.php`, `get_user_home.php`, `get_notifications.php`, `mark_notification_read.php`, `delete_notification.php`, `user_logout.php`, `admin_logout.php`, `user_delete_account.php`.
- **Automated Isolation Proof**: [test_multi_user_isolation_and_deletion.py](file:///E:/Android%20Project/FloatingFlavors/testing/backend/tests_isolation/test_multi_user_isolation_and_deletion.py) -> **3 / 3 PASSED** (13.79s).

## 2. Defects Discovered & Fixed (8 Defects)
| ID | Severity | Affected File(s) | Root Cause | Fix Applied | Verification |
|---|---|---|---|---|---|
| **ISO-001** | **Critical** | `php-backend/membership.php` | No JWT auth; trusted `$_GET['user_id']`, allowing any user/anonymous caller to read another user's active membership. | Enforced `middleware.php`, blocked cross-user `user_id` (`403`), scoped `User` to `AUTH_USER_ID`. | PASSED |
| **ISO-002** | **Critical** | `php-backend/booking_menu_items_by_booking.php`, `php-backend/get_booking_Review.php` | No JWT auth or booking ownership check; exposed `event_bookings` and menu selections by `booking_id`. | Enforced `middleware.php` and `event_bookings.user_id === AUTH_USER_ID` check for `User` (`403` otherwise). | PASSED |
| **ISO-003** | **Critical** | `php-backend/middleware.php` | Validated JWT signature/exp only; did not verify user still exists in `users`, allowing deleted users to reuse 30-day access tokens. | Added `SELECT id, role FROM users WHERE id = ? LIMIT 1` check in `middleware.php` (`401 Account no longer active` if deleted) and set authoritative DB role. | PASSED |
| **ISO-004** | **Critical** | `php-backend/user_delete_account.php` | Executed bare `DELETE FROM users WHERE id = ?` without transaction, file cleanup, or cleanup of tables lacking FKs (`refresh_tokens`, `fcm_tokens`, `cart`, `notifications`, `user_memberships`, `event_bookings`). | Wrapped in transaction with `SELECT ... FOR UPDATE`, safely unlinked physical uploaded files inside `uploads/`, deleted personal/non-financial records, anonymized `orders` PII (`'Deleted User'`, `''`), preserved financial records (`orders`, `order_items`, `payment_transactions`), and returned `404` if missing. | PASSED |
| **ISO-005** | **High** | `php-backend/user_logout.php`, `php-backend/admin_logout.php` | Returned static JSON success without revoking refresh tokens in `refresh_tokens`. | Added revocation of supplied `refresh_token` or all refresh tokens for authenticated Bearer JWT subject. | PASSED |
| **ISO-006** | **High** | `php-backend/save_booking_menu_items.php` | Lacked JWT auth and booking ownership verification. | Enforced `middleware.php` and `event_bookings.user_id === AUTH_USER_ID` check for `User`. | PASSED |
| **ISO-007** | **Low** | `php-backend/get_user_home.php` | Returned raw JWT exception detail on 401. | Replaced with generic `'Invalid or expired token.'`. | PASSED |
| **ISO-008** | **Medium** | `php-backend/geocode_address.php` | Sequential Nominatim HTTP calls had no timeout, causing `user_address_add.php` timeouts offline. | Added 2-second HTTP stream context timeout. | PASSED |

## 3. MySQL Foreign Keys & Account Deletion Behavior
- **Account Deletion Type**: **Hybrid Physical Deletion + Financial Anonymization**.
  - Physically deleted: `users`, `refresh_tokens`, `fcm_tokens`, `cart` (+ `cart_items`), `notifications`, `user_memberships`, `event_bookings` (+ `booking_menu_items`), `user_addresses`, `user_profiles`, `delivery_documents`, `delivery_profiles`, `food_reviews`, and personal uploaded files within `uploads/`.
  - Retained & Anonymized (financial/operational recordkeeping): `orders` (`customer_name = 'Deleted User'`, `delivery_address = ''`), `order_items`, `payment_transactions`.
- **13 Existing FKs Verified** (only 5 cascade from `users.id`: `delivery_documents`, `delivery_profiles`, `food_reviews`, `user_addresses`, `user_profiles`; the remaining user-owned tables lacked FKs and are now explicitly cleaned/anonymized inside the deletion transaction).

## 4. Cross-Account Isolation Verification Results (`Ashwin`, `Karthik`, `User C`)
- **Orders & Tracking**: Karthik cannot list Ashwin's orders (`get_orders.php?user_id=A`), read Ashwin's order detail (`get_order_detail.php?id=A`), or track Ashwin's order (`order_tracking_details.php?order_id=A`) -> **PASS**.
- **Cart & Checkout**: Karthik blocked with `403` on `get_cart.php?user_id=A` and `get_checkout_summary.php?user_id=A` -> **PASS**.
- **Bookings & Menus**: `get_event_bookings.php` returns only Karthik's rows; `get_booking_menu_summary.php`, `get_booking_menu_items.php`, `get_booking_Review.php`, and `booking_menu_items_by_booking.php` block cross-user access with `403` -> **PASS**.
- **Membership & Payments**: Karthik blocked with `403` on `membership.php?user_id=A`; User C blocked with `403` on `verify_payment.php` for Ashwin's reference ID -> **PASS**.
- **Addresses, Profile, Settings & Notifications**: All return strictly the authenticated user's own data; deleting another user's notification returns `403`/`404` -> **PASS**.
- **Logout & Deletion**: Refresh token revoked on `user_logout.php`; after Ashwin deletes his account, login fails, old refresh token returns `401`, old 30-day JWT returns `401`, duplicate deletion returns `401`, zero orphan PII rows remain, Ashwin's order PII is anonymized, and Karthik's account/addresses/cart remain 100% untouched -> **PASS**.

## 5. Frontend Session Status & Remaining Notes
- **React (`web-app/`)**: `SessionContext.tsx` clears `localStorage` tokens/user info cleanly via `tokenStorage.clearAll()` on logout. *Note*: `SessionContext.logout()` does not currently send `refresh_token` in the request body, so our backend revokes all tokens matching the Bearer JWT `sub`.
- **Android (`android-frontend/`)**: `TokenManager.clearTokens()` clears `floating_flavors_tokens` SharedPreferences cleanly. *Note*: Verify Room `NotificationDao` local cache clearing on account switch during manual/Appium UI testing (left unmodified per frontend protection rules).
- **Remaining Risks**: Local XAMPP `htdocs` copy must be synced with workspace `php-backend/` and `.htaccess`/Nginx deny rules enforced on staging/production; Android/React pre-existing compatibility items (`COMPAT-002`, `COMPAT-003`, `COMPAT-004`) remain documented for approval.
