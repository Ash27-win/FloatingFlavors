# Floating Flavors — Complete PHP & Python Endpoint Coverage Matrix

Generated: 2026-12-26T06:56:05.257090+00:00

- Total PHP files: 151 (105 endpoints, 8 helpers, 38 dev/debug/migration scripts)
- Total Python FastAPI endpoints: 3 (`GET /`, `GET /health`, `POST /chat`)

| Endpoint | Methods | Auth | Tables | Mapped Test Cases | Coverage |
|---|---|---|---|---|---|
| `add_menu_item.php` | GET/POST | False | menu_items | BE-037, BE-105, BE-151, BE-152... | Tested (Automated) |
| `add_menu_item_demo.php` | POST | False | menu_items | Syntax/Static | Inventoried / Syntax Checked |
| `add_to_cart.php` | GET/POST | False | cart,cart_items,menu_items | BE-048, BE-222 | Tested (Automated) |
| `admin_broadcast.php` | POST | True | users | BE-104 | Tested (Automated) |
| `admin_logout.php` | GET/POST | False |  | Syntax/Static | Inventoried / Syntax Checked |
| `api/add_food_review.php` | GET/POST | False | food_reviews,menu_items,users | BE-097, BE-159, BE-160, BE-229 | Tested (Automated) |
| `api/delivery/chat-send.php` | POST | True |  | Syntax/Static | Inventoried / Syntax Checked |
| `api/delivery/get_documents.php` | GET/POST | True | delivery_documents | BE-085, BE-150 | Tested (Automated) |
| `api/delivery/profile-update.php` | POST | True | Delivery,User,delivery_profiles | Syntax/Static | Inventoried / Syntax Checked |
| `api/delivery/profile.php` | GET/POST | True | delivery_profiles,users | BE-083, BE-148 | Tested (Automated) |
| `api/delivery/support-call.php` | POST | True | support_logs | Syntax/Static | Inventoried / Syntax Checked |
| `api/delivery/support-email.php` | POST | True | support_logs | Syntax/Static | Inventoried / Syntax Checked |
| `api/delivery/upload_document.php` | POST | True | delivery_documents,document_path | Syntax/Static | Inventoried / Syntax Checked |
| `api/delivery/vehicle-update.php` | POST | True | Logic,delivery_profiles,failed | Syntax/Static | Inventoried / Syntax Checked |
| `api/delivery/vehicle.php` | GET/POST | True | delivery_profiles | BE-084, BE-149 | Tested (Automated) |
| `api/forgot_password.php` | POST | False | password_reset_otp,users | BE-230 | Tested (Automated) |
| `api/get_food_reviews.php` | GET | False | food_reviews,menu_items,users | BE-126, BE-127 | Tested (Automated) |
| `api/reset_password.php` | POST | False | Password,users | BE-232 | Tested (Automated) |
| `api/verify_otp.php` | POST | False | password_reset_otp | BE-231 | Tested (Automated) |
| `booking_menu_items_by_booking.php` | GET | False | booking_menu_items | Syntax/Static | Inventoried / Syntax Checked |
| `change_admin_password.php` | POST | False | admins,failed,stored | BE-047, BE-113, BE-228, BE-297 | Tested (Automated) |
| `create_event_booking.php` | POST | False | event_bookings | BE-087 | Tested (Automated) |
| `delete_menu_item.php` | GET/POST | False | menu_items | BE-038, BE-108, BE-154, BE-220... | Tested (Automated) |
| `delete_notification.php` | POST | True | notifications | BE-100 | Tested (Automated) |
| `delivery_accept_order.php` | POST | False | orders | BE-042, BE-116, BE-166 | Tested (Automated) |
| `delivery_dashboard.php` | GET/POST | True | orders,user_profiles,users | BE-078 | Tested (Automated) |
| `delivery_logout.php` | POST | False | delivery_partners | Syntax/Static | Inventoried / Syntax Checked |
| `delivery_tracking.php` | GET | False | orders,user_addresses | Syntax/Static | Inventoried / Syntax Checked |
| `geocode_address.php` | GET/POST | False |  | Syntax/Static | Inventoried / Syntax Checked |
| `get_admin_analytics.php` | GET | True | menu_items,order_items,orders | BE-050, BE-064, BE-114, BE-133... | Tested (Automated) |
| `get_admin_prefs.php` | GET/POST | True | admin_notification_prefs | BE-066, BE-137 | Tested (Automated) |
| `get_admin_settings.php` | GET/POST | True | admin_notification_prefs,admins,users | BE-065, BE-136 | Tested (Automated) |
| `get_booking_menu_items.php` | GET | False | booking_menu_items | Syntax/Static | Inventoried / Syntax Checked |
| `get_booking_menu_summary.php` | GET | False | booking_menu_items,event_bookings,menu_items | Syntax/Static | Inventoried / Syntax Checked |
| `get_booking_Review.php` | GET | False | booking_menu_items,event_bookings,menu_items | Syntax/Static | Inventoried / Syntax Checked |
| `get_cart.php` | GET | False | cart,cart_items,menu_items | BE-049, BE-071 | Tested (Automated) |
| `get_checkout_summary.php` | GET | False | cart,cart_items,menu_items | BE-072, BE-144 | Tested (Automated) |
| `get_delivery_documents.php` | GET/POST | True | delivery_documents | BE-081, BE-146 | Tested (Automated) |
| `get_delivery_profile.php` | GET/POST | True | delivery_profiles,orders,users | BE-079 | Tested (Automated) |
| `get_driver_earnings.php` | GET | True | orders | BE-051, BE-082 | Tested (Automated) |
| `get_event_bookings.php` | GET/POST | False | event_bookings | BE-069, BE-115 | Tested (Automated) |
| `get_live_location.php` | GET | True | orders,restaurants | BE-062 | Tested (Automated) |
| `get_menu.php` | GET/POST | False | menu_items | BE-121, BE-122, BE-123, BE-124... | Tested (Automated) |
| `get_menu_demo.php` | GET/POST | False | get_menu,menu_items | BE-122 | Tested (Automated) |
| `get_menu_for_booking.php` | GET/POST | False | menu_items | BE-123 | Tested (Automated) |
| `get_menu_smart_filter.php` | POST | False | menu_filters,menu_items | BE-124, BE-125, BE-217 | Tested (Automated) |
| `get_notifications.php` | GET | True | notifications | BE-077 | Tested (Automated) |
| `get_order_detail.php` | POST | True | order_items,orders,user_addresses | BE-060 | Tested (Automated) |
| `get_order_location.php` | GET | False | orders,restaurants | BE-063 | Tested (Automated) |
| `get_orders.php` | GET | True | order_items,orders,user_addresses | BE-057, BE-058, BE-059, BE-129... | Tested (Automated) |
| `get_orders_counts.php` | GET/POST | True | orders | BE-059, BE-132 | Tested (Automated) |
| `get_orders_server.php` | GET | True | order_items,orders,user_addresses | BE-058, BE-131 | Tested (Automated) |
| `get_route.php` | GET | False |  | Syntax/Static | Inventoried / Syntax Checked |
| `get_user_active_booking.php` | GET | False | event_bookings | BE-070, BE-145 | Tested (Automated) |
| `get_user_details_admin.php` | GET | True | orders,request,user_addresses | BE-068, BE-139 | Tested (Automated) |
| `get_user_home.php` | GET/POST | True | INFORMATION_SCHEMA,menu_items,orders | BE-076, BE-140 | Tested (Automated) |
| `get_users_by_role.php` | GET | True | user_profiles,users,with | BE-067, BE-138 | Tested (Automated) |
| `get_vehicle_info.php` | GET/POST | True | delivery_profiles | BE-080, BE-147 | Tested (Automated) |
| `login.php` | POST | False | refresh_tokens,users | BE-034, BE-167, BE-213, BE-238... | Tested (Automated) |
| `logout.php` | POST | False | refresh_tokens | BE-029, BE-216 | Tested (Automated) |
| `mark_arrived.php` | POST | False | orders | BE-096, BE-119 | Tested (Automated) |
| `mark_booking_paid.php` | POST | False | payment_transactions | BE-044, BE-158, BE-298 | Tested (Automated) |
| `mark_notification_read.php` | POST | True | notifications | BE-099 | Tested (Automated) |
| `membership.php` | GET | False | membership_plans,user_memberships | BE-013, BE-024, BE-054, BE-088... | Tested (Automated) |
| `order_tracking_details.php` | GET | True | delivery_person,event_bookings,order_live_location | BE-061 | Tested (Automated) |
| `place_order.php` | POST | True | ORDERS,ORDER_ITEMS,cart | BE-086, BE-165 | Tested (Automated) |
| `refresh_token.php` | POST | False | refresh_tokens,users | BE-022, BE-029, BE-056, BE-215 | Tested (Automated) |
| `register.php` | POST | False | users | BE-214, BE-290 | Tested (Automated) |
| `remove_cart_item.php` | POST | False | cart_items | Syntax/Static | Inventoried / Syntax Checked |
| `save_booking_menu.php` | POST | False | booking_menu_items,quantity | Syntax/Static | Inventoried / Syntax Checked |
| `save_booking_menu_items.php` | POST | False | booking_menu_items | Syntax/Static | Inventoried / Syntax Checked |
| `send_delivery_notification.php` | POST | True | users | Syntax/Static | Inventoried / Syntax Checked |
| `settings_toggle_notification.php` | POST | True | users | BE-101 | Tested (Automated) |
| `settings_update_language.php` | POST | True | users | BE-102 | Tested (Automated) |
| `settings_update_profile.php` | POST | True | user_addresses,user_profiles,users | BE-103 | Tested (Automated) |
| `subscribe_membership.php` | POST | False | membership_plans,payment_transactions,user_memberships | BE-088 | Tested (Automated) |
| `test.php` | GET/POST | False |  | BE-001, BE-002, BE-003, BE-004... | Tested (Automated) |
| `update_admin_avatar.php` | POST | True | admins,users | Syntax/Static | Inventoried / Syntax Checked |
| `update_admin_prefs.php` | POST | False | admin_notification_prefs | BE-046, BE-111, BE-226 | Tested (Automated) |
| `update_admin_profile.php` | POST | False | Users,admins,blocked | BE-045, BE-110, BE-225, BE-295 | Tested (Automated) |
| `update_admin_settings.php` | POST | False | Users,admins,blocked | BE-112, BE-227, BE-296 | Tested (Automated) |
| `update_booking_status.php` | POST | False | event_bookings | BE-043, BE-109 | Tested (Automated) |
| `update_cart_item.php` | GET/POST | False | cart_items,menu_items | BE-223 | Tested (Automated) |
| `update_delivery_profile.php` | POST | True | Delivery,User,delivery_profiles | Syntax/Static | Inventoried / Syntax Checked |
| `update_fcm_token.php` | POST | True | fcm_tokens,timestamp | BE-098 | Tested (Automated) |
| `update_live_location.php` | POST | False | latitude,order_live_location,orders | BE-094, BE-117, BE-161 | Tested (Automated) |
| `update_menu_availability.php` | GET/POST | False | menu_items | BE-040, BE-107, BE-155, BE-221... | Tested (Automated) |
| `update_menu_item.php` | POST | False | menu_items,succeeds | BE-039, BE-106, BE-153, BE-219... | Tested (Automated) |
| `update_order_location.php` | POST | False | latitude,order_live_location,orders | BE-095, BE-118, BE-162 | Tested (Automated) |
| `update_order_status.php` | POST | True | fcm_tokens,menu_items,order | BE-041, BE-156, BE-157, BE-224 | Tested (Automated) |
| `update_vehicle_info.php` | POST | True | delivery_profiles,failed | Syntax/Static | Inventoried / Syntax Checked |
| `upload_delivery_document.php` | POST | True | delivery_documents | Syntax/Static | Inventoried / Syntax Checked |
| `upload_vehicle_image.php` | POST | True | Database,delivery_profiles | Syntax/Static | Inventoried / Syntax Checked |
| `user_address_add.php` | POST | False | user_addresses | BE-090 | Tested (Automated) |
| `user_address_delete.php` | POST | False | user_addresses | BE-092 | Tested (Automated) |
| `user_address_set_default.php` | POST | False | user_addresses | BE-093 | Tested (Automated) |
| `user_address_update.php` | POST | False | user_addresses | BE-091 | Tested (Automated) |
| `user_addresses_get.php` | GET | True | user_addresses | BE-075, BE-143 | Tested (Automated) |
| `user_delete_account.php` | POST | True | users | Syntax/Static | Inventoried / Syntax Checked |
| `user_logout.php` | GET/POST | False |  | Syntax/Static | Inventoried / Syntax Checked |
| `user_profile_get.php` | GET | True | user_addresses,user_profiles,users | BE-073, BE-141 | Tested (Automated) |
| `user_settings_get.php` | GET | True | user_profiles,users | BE-074, BE-142 | Tested (Automated) |
| `verify_delivery_api.php` | POST | False | delivery_profiles,test_api,users | Syntax/Static | Inventoried / Syntax Checked |
| `verify_delivery_api_v3.php` | GET/POST | False | Name,Vehicle,delivery_profiles | Syntax/Static | Inventoried / Syntax Checked |
| `verify_payment.php` | POST | False | membership_plans,payment_transactions,status | BE-054, BE-089 | Tested (Automated) |
