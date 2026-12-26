# Floating Flavors — Final Staging Release Gate Audit Report

## 1. 29 Unexercised PHP Endpoints Classification
- **Required (Active Frontend Consumers — 12 endpoints)**:
  - `admin_logout.php`, `user_logout.php`
  - `delivery_tracking.php`, `get_route.php` (secured with JWT `middleware.php` + 5s GraphHopper timeout)
  - `get_booking_menu_items.php`, `get_booking_menu_summary.php`, `save_booking_menu.php` (secured with JWT + User ownership verification)
  - `remove_cart_item.php` (already secured with JWT + User ownership verification)
  - `update_admin_avatar.php`, `update_delivery_profile.php`, `update_vehicle_info.php`, `upload_delivery_document.php`, `user_delete_account.php` (13 total with `remove_cart_item.php`)
- **Legacy / Unused (0 Frontend Consumers — 13 endpoints)**:
  - `api/delivery/chat-send.php`, `api/delivery/profile-update.php`, `api/delivery/support-call.php`, `api/delivery/support-email.php`, `api/delivery/upload_document.php`, `api/delivery/vehicle-update.php`, `booking_menu_items_by_booking.php`, `delivery_logout.php` (fixed `$conn` -> `$pdo` + JWT), `get_booking_Review.php`, `save_booking_menu_items.php`, `send_delivery_notification.php`, `upload_vehicle_image.php`
  - `geocode_address.php` (helper library `smartGeocode()`, included by `user_address_add.php` & `user_address_update.php`)
- **Demo / Dev-only (0 Frontend Consumers — 3 endpoints)**:
  - `add_menu_item_demo.php`, `verify_delivery_api.php`, `verify_delivery_api_v3.php`
- **Legacy AI Prototype**: `ai-backend/rag_backend.php` (unused ChromaDB CLI prototype; not exposed by FastAPI).

## 2. Targeted Release Gate Findings & Fixes
1. **Debug Script HTTP Exposure**: Local XAMPP Apache `http://127.0.0.1/floating_flavors_api/` serves a separate un-synced directory copy outside the workspace (confirmed via `get_order_location.php` returning `200` on Apache vs `401` in workspace `php-backend/`). Workspace `php-backend/.htaccess` matches all 38 debug/test/migration scripts; staging/prod web server must deploy from workspace and enforce `AllowOverride All` or Nginx deny blocks.
2. **Upload Security Hardened**: `upload_delivery_document.php`, `api/delivery/upload_document.php`, `upload_vehicle_image.php`, and `update_delivery_profile.php` now validate MIME via `finfo`, enforce size caps (5MB image / 10MB PDF), and derive file extensions strictly from the validated MIME map (preventing `.php` polyglot uploads).
3. **Payment Consistency**: Added booking ownership (`403`) and duplicate `PAID` / `transaction_id` (`409`) prevention with `FOR UPDATE` locking in `mark_booking_paid.php`. No third-party payment gateway webhook (Razorpay/Stripe) is implemented in PHP (`NOT APPLICABLE`); UPI reference verification (`subscribe_membership.php` + `verify_payment.php`) enforces server-side state transitions and rejects duplicate processing.
4. **Refresh Token & OTP**: `refresh_token.php` intentionally preserves the opaque refresh token (because `web-app/src/services/httpClient.ts` only persists `access_token` on refresh); `logout.php` and fixed `delivery_logout.php` revoke refresh tokens. `api/verify_otp.php` enforces `expires_at >= NOW()` and `is_used = 0` with immediate replay invalidation (`is_used = 1`).
5. **FCM TLS Verification**: Enabled `CURLOPT_SSL_VERIFYPEER = true` and 3s/5s cURL timeouts in `send_notification_helper.php`.
6. **Production Env Safety**: `php-backend/config.php` now fails safely with HTTP `500 {"success":false,"message":"Server configuration error"}` (without exposing secrets or dev fallbacks) when `APP_ENV=production` and `DB_HOST`/`DB_NAME`/`DB_USER`/`DB_PASSWORD`/`JWT_SECRET` are missing.
7. **Server & DB Runtime Metrics**: MySQL `Threads_connected=1`, `Max_used_connections=8`, `max_connections=151`, `Slow_queries=0`, `Uptime=16052s`.
