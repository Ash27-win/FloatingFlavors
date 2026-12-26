# Backend Defect Register (Final Audit)
Generated: 2026-12-26T06:56:05.273187+00:00
## DEF-BE-001 (Critical): Unauthenticated access and missing RBAC on Admin/Staff/Cart PHP endpoints
- **Affected Files**: php-backend/add_menu_item.php, php-backend/delete_menu_item.php, php-backend/update_menu_item.php, php-backend/update_menu_availability.php, php-backend/delivery_accept_order.php, php-backend/update_booking_status.php, php-backend/mark_booking_paid.php, php-backend/update_admin_profile.php, php-backend/update_admin_prefs.php, php-backend/update_admin_settings.php, php-backend/change_admin_password.php, php-backend/add_to_cart.php, php-backend/get_cart.php, php-backend/update_cart_item.php, php-backend/remove_cart_item.php, php-backend/get_checkout_summary.php
- **Root Cause**: Endpoints included config.php directly instead of middleware.php and lacked requireRole() / user ownership checks, allowing unauthenticated mutations and cross-user IDOR.
- **Fix Applied**: Enforced JWT authentication via middleware.php, added requireRole() helper in middleware.php, restricted Admin/Delivery endpoints by role, and bound User cart/checkout queries to AUTH_USER_ID.
- **Regression Result**: PASSED (15 unauthenticated checks + cross-role RBAC + IDOR tests pass)

## DEF-BE-002 (Critical): HTTP 500 SQL crash on order cancellation/rejection in update_order_status.php
- **Affected Files**: php-backend/update_order_status.php
- **Root Cause**: Stock restoration queried SELECT name, menu_item_id, qty FROM order_items, but order_items table has no menu_item_id column (only id, order_id, name, qty).
- **Fix Applied**: Updated stock restoration query to select name, qty from order_items and restore menu_items.stock and is_available matched by name.
- **Regression Result**: PASSED (test_cart_checkout_place_order_and_cancellation_stock_restore restores stock and returns HTTP 200)

## DEF-BE-003 (High): PHP Warning HTML output corrupting JSON response in mark_booking_paid.php & config.php
- **Affected Files**: php-backend/mark_booking_paid.php, php-backend/config.php
- **Root Cause**: mark_booking_paid.php accessed $_POST['txn_id'] and $_POST['method'] without null coalescing, and PHP display_errors emitted HTML warnings before JSON.
- **Fix Applied**: Set ini_set('display_errors', '0') in config.php and added POST method check, null-safe input reading, and 400 validation in mark_booking_paid.php.
- **Regression Result**: PASSED (test_event_booking_and_payment_workflow verified clean JSON without HTML warnings)

## DEF-BE-004 (Medium): Internal JWT exception leakage in middleware.php
- **Affected Files**: php-backend/middleware.php
- **Root Cause**: 401 response included 'error' => $e->getMessage(), exposing internal JWT decode details.
- **Fix Applied**: Removed raw exception message from 401 JSON output.
- **Regression Result**: PASSED (test_jwt_validation_missing_tampered_expired)

## DEF-BE-005 (Medium): Undefined array key bug in update_menu_item.php when 'available' alias is used
- **Affected Files**: php-backend/update_menu_item.php
- **Root Cause**: Line 87 read $input['is_available'] instead of $rawAvailable when parsing boolean flag.
- **Fix Applied**: Passed $rawAvailable to menuParseBoolFlag($rawAvailable).
- **Regression Result**: PASSED (PHP lint + menu CRUD tests)

## DEF-BE-006 (High): Hardcoded DB credentials & JWT secret in config.php without env-var override
- **Affected Files**: php-backend/config.php
- **Root Cause**: DB_HOST, DB_NAME, DB_USER, DB_PASSWORD, JWT_SECRET, GRAPHHOPPER_API_KEY were hardcoded constants.
- **Fix Applied**: Added getenv() overrides with local development fallbacks.
- **Regression Result**: PASSED (Isolated test DB suite runs via env vars without touching production DB)

## DEF-BE-007 (High): AdvancedRAG fails to load FAQs/KB when launched outside ai-backend working directory
- **Affected Files**: ai-backend/app/core/advanced_rag.py
- **Root Cause**: Relative paths 'app/data/faqs.json' and 'app/data/knowledge_base.json' were only checked against CWD.
- **Fix Applied**: Added fallback resolution relative to Path(__file__).resolve().parents[2] (ai-backend root).
- **Regression Result**: PASSED (test_rag_pipeline_retrieval loads all documents from repo root)

## DEF-BE-008 (Medium): Hardcoded localhost:3000 booking links in ai-backend/app/api/chat.py
- **Affected Files**: ai-backend/app/api/chat.py
- **Root Cause**: Event and corporate booking confirmations returned hardcoded http://localhost:3000/menu URLs.
- **Fix Applied**: Replaced with configurable FRONTEND_BASE_URL environment variable (default http://localhost:5173).
- **Regression Result**: PASSED (Python AI tests pass)

## DEF-BE-009 (Critical): Duplicate order cancellation caused double stock restoration & lacked transaction lock
- **Affected Files**: php-backend/update_order_status.php
- **Root Cause**: update_order_status.php restored stock whenever status was CANCELLED/REJECTED without checking previous order status or wrapping updates in a DB transaction with FOR UPDATE.
- **Fix Applied**: Wrapped order update + stock restoration in beginTransaction()/commit()/rollBack() with SELECT ... FOR UPDATE and skipped stock restoration when order was already CANCELLED or REJECTED.
- **Regression Result**: PASSED (test_duplicate_order_cancellation_does_not_double_restore_stock & test_concurrent_order_cancellation_stock_consistency)

## DEF-BE-010 (High): get_live_location.php and get_order_location.php crashed on nonexistent 'restaurants' table & 'o.updated_at' column
- **Affected Files**: php-backend/get_live_location.php, php-backend/get_order_location.php
- **Root Cause**: Both endpoints joined nonexistent table `restaurants` and selected nonexistent column `o.updated_at`, causing SQLSTATE[42S02] errors on every call; get_order_location.php also lacked JWT auth.
- **Fix Applied**: Rewrote queries to join `order_live_location` (`COALESCE(oll.updated_at, o.created_at)`) and added JWT auth + user ownership check to get_order_location.php.
- **Regression Result**: PASSED (test_live_location_update_and_retrieval_no_sql_crash)

## DEF-BE-011 (Critical): Missing JWT/RBAC/IDOR protection on delivery location, user address, booking, membership & review endpoints
- **Affected Files**: php-backend/update_live_location.php, php-backend/update_order_location.php, php-backend/mark_arrived.php, php-backend/user_address_add.php, php-backend/user_address_update.php, php-backend/user_address_delete.php, php-backend/user_address_set_default.php, php-backend/api/add_food_review.php, php-backend/create_event_booking.php, php-backend/get_event_bookings.php, php-backend/get_user_active_booking.php, php-backend/subscribe_membership.php, php-backend/verify_payment.php
- **Root Cause**: Endpoints used config.php instead of middleware.php and trusted client-supplied user_id/address_id without verifying JWT role or ownership; update_order_location.php also enabled display_errors=1.
- **Fix Applied**: Enforced middleware.php + requireRole()/AUTH_USER_ID ownership checks across all 13 endpoints and set display_errors=0 in update_order_location.php.
- **Regression Result**: PASSED (49 protected endpoint JWT checks + cross-role & IDOR suites)

## DEF-BE-012 (Critical): Hardcoded Gmail SMTP app password & missing SMTP timeout in forgot_password.php
- **Affected Files**: php-backend/api/forgot_password.php
- **Root Cause**: Plaintext Gmail SMTP credentials were hardcoded in source code and PHPMailer had no Timeout set, causing request hangs when SMTP is unreachable.
- **Fix Applied**: Replaced hardcoded credentials with getenv('SMTP_HOST'/'SMTP_USER'/'SMTP_PASS'/'SMTP_PORT'/'SMTP_FROM') and set $mail->Timeout = 3.
- **Regression Result**: PASSED (test_password_reset_otp_flow_and_mysql_transaction_rollback)

## DEF-BE-013 (High): AI db_loader.insert_booking_menu referenced nonexistent columns and masked DB errors
- **Affected Files**: ai-backend/app/db/db_loader.py
- **Root Cause**: insert_booking_menu inserted (menu_item_name, added_at) into booking_menu_items instead of (menu_item_id, price_snapshot) and returned True on mysql.connector.Error.
- **Fix Applied**: Resolved menu_item_id and price from menu_items by name, inserted valid schema columns, and returned False on DB error.
- **Regression Result**: PASSED (test_db_loader_insert_booking_menu_real_schema)

## DEF-BE-014 (High): AI multi-step event booking aborted at step 2/4 due to intent override & domain keyword filter
- **Affected Files**: ai-backend/app/api/chat.py
- **Root Cause**: Entering numeric guest count ('40') at step 2 classified as TRACKING (a STRONG_INTENT), resetting active booking state; theme strings >2 words triggered the stateless domain filter.
- **Fix Applied**: Preserved active booking state for numeric step-2 guest counts and confirm/cancel at step 5, and bypassed stateless >2-word keyword filter while user_states[user_id] is active.
- **Regression Result**: PASSED (test_ai_event_booking_multistep_flow)

