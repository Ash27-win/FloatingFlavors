import pytest
import requests


def _auth(tok):
    return {"Authorization": f"Bearer {tok['access_token']}"}


# 1. Auth enforcement on protected endpoints (missing JWT -> 401, tampered JWT -> 401)
PROTECTED_ENDPOINTS = [
    ("GET", "get_orders.php"),
    ("GET", "get_orders_server.php?limit=5&offset=0"),
    ("GET", "get_orders_counts.php"),
    ("GET", "get_order_detail.php?order_id=1"),
    ("GET", "order_tracking_details.php?order_id=1&type=INDIVIDUAL"),
    ("GET", "get_live_location.php?order_id=1"),
    ("GET", "get_order_location.php?order_id=1"),
    ("GET", "get_admin_analytics.php?period=week"),
    ("GET", "get_admin_settings.php"),
    ("GET", "get_admin_prefs.php"),
    ("GET", "get_users_by_role.php?role=User"),
    ("GET", "get_user_details_admin.php?user_id=2"),
    ("GET", "get_event_bookings.php"),
    ("GET", "get_user_active_booking.php?user_id=2"),
    ("GET", "get_cart.php?user_id=2"),
    ("GET", "get_checkout_summary.php?user_id=2"),
    ("GET", "user_profile_get.php?user_id=2"),
    ("GET", "user_settings_get.php?user_id=2"),
    ("GET", "user_addresses_get.php?user_id=2"),
    ("GET", "get_user_home.php?user_id=2"),
    ("GET", "get_notifications.php?user_id=2&role=User"),
    ("GET", "delivery_dashboard.php?delivery_partner_id=4"),
    ("GET", "get_delivery_profile.php"),
    ("GET", "get_vehicle_info.php"),
    ("GET", "get_delivery_documents.php"),
    ("GET", "get_driver_earnings.php?delivery_partner_id=4"),
    ("GET", "api/delivery/profile.php"),
    ("GET", "api/delivery/vehicle.php"),
    ("GET", "api/delivery/get_documents.php"),
    ("POST", "place_order.php"),
    ("POST", "create_event_booking.php"),
    ("POST", "subscribe_membership.php"),
    ("POST", "verify_payment.php"),
    ("POST", "user_address_add.php"),
    ("POST", "user_address_update.php"),
    ("POST", "user_address_delete.php"),
    ("POST", "user_address_set_default.php"),
    ("POST", "update_live_location.php"),
    ("POST", "update_order_location.php"),
    ("POST", "mark_arrived.php"),
    ("POST", "api/add_food_review.php"),
    ("POST", "update_fcm_token.php"),
    ("POST", "mark_notification_read.php"),
    ("POST", "delete_notification.php"),
    ("POST", "settings_toggle_notification.php"),
    ("POST", "settings_update_language.php"),
    ("POST", "settings_update_profile.php"),
    ("POST", "admin_broadcast.php"),
]


@pytest.mark.parametrize("method,endpoint", PROTECTED_ENDPOINTS)
def test_protected_endpoint_rejects_missing_and_invalid_jwt(php_server, method, endpoint):
    url = f"{php_server}/{endpoint}"
    r_missing = requests.request(method, url, timeout=5)
    assert r_missing.status_code == 401, f"{method} {endpoint} missing JWT returned {r_missing.status_code}"

    r_bad = requests.request(method, url, headers={"Authorization": "Bearer invalid.token.sig"}, timeout=5)
    assert r_bad.status_code in (401, 403), f"{method} {endpoint} invalid JWT returned {r_bad.status_code}"
    assert "error" not in r_bad.json()


# 2. Admin-only RBAC enforcement (User & Delivery tokens must be rejected with 403)
ADMIN_ONLY_ENDPOINTS = [
    ("POST", "add_menu_item.php", {"name": "X", "price": "10", "category": "C"}),
    ("POST", "update_menu_item.php", {"id": "1", "name": "X"}),
    ("POST", "update_menu_availability.php", {"id": "1", "is_available": "1"}),
    ("POST", "delete_menu_item.php", {"id": "999999"}),
    ("POST", "update_booking_status.php", {"booking_id": "1", "status": "CONFIRMED"}),
    ("POST", "update_admin_profile.php", {"admin_id": "1", "full_name": "X"}),
    ("POST", "update_admin_prefs.php", {"admin_id": "1", "new_order_alerts": "1"}),
    ("POST", "update_admin_settings.php", {"admin_id": "1", "full_name": "X"}),
    ("POST", "change_admin_password.php", {"admin_id": "1", "old_password": "a", "new_password": "b"}),
    ("GET", "get_admin_analytics.php?period=week", None),
]


@pytest.mark.parametrize("method,endpoint,payload", ADMIN_ONLY_ENDPOINTS)
def test_admin_endpoints_reject_user_and_delivery_roles(php_server, tokens, method, endpoint, payload):
    url = f"{php_server}/{endpoint}"
    for role_key in ("user", "delivery"):
        if method == "POST":
            r = requests.post(url, headers=_auth(tokens[role_key]), json=payload, timeout=5)
        else:
            r = requests.get(url, headers=_auth(tokens[role_key]), timeout=5)
        assert r.status_code == 403, f"{role_key} accessed {endpoint}: HTTP {r.status_code} {r.text[:150]}"


# 3. Delivery-only RBAC enforcement (Plain User token must be rejected with 403)
DELIVERY_ENDPOINTS = [
    ("POST", "delivery_accept_order.php", {"order_id": "9999", "delivery_partner_id": "4"}),
    ("POST", "update_live_location.php", {"order_id": "1", "lat": "12.97", "lng": "77.59"}),
    ("POST", "update_order_location.php", {"order_id": "1", "lat": "12.97", "lng": "77.59"}),
    ("POST", "mark_arrived.php", {"order_id": "9999"}),
]


@pytest.mark.parametrize("method,endpoint,payload", DELIVERY_ENDPOINTS)
def test_delivery_endpoints_reject_plain_user_role(php_server, tokens, method, endpoint, payload):
    r = requests.post(f"{php_server}/{endpoint}", headers=_auth(tokens["user"]), data=payload, timeout=5)
    assert r.status_code == 403, f"User accessed delivery endpoint {endpoint}: HTTP {r.status_code}"


# 4. Authenticated functional smoke & invalid-input checks across public & role endpoints
PUBLIC_AND_ROLE_FUNCTIONAL_CASES = [
    ("GET", "test.php", None, None, 200),
    ("GET", "get_menu.php", None, None, 200),
    ("GET", "get_menu_demo.php", None, None, 200),
    ("GET", "get_menu_for_booking.php", None, None, 200),
    ("POST", "get_menu_smart_filter.php", None, {"cuisines": ["South Indian"]}, 200),
    ("GET", "get_menu_smart_filter.php", None, None, 405),
    ("GET", "api/get_food_reviews.php?menu_item_id=1", None, None, 200),
    ("GET", "api/get_food_reviews.php", None, None, 400),
    ("GET", "membership.php?user_id=2", "user", None, 200),
    ("GET", "get_orders.php", "admin", None, 200),
    ("GET", "get_orders.php", "user", None, 200),
    ("GET", "get_orders_server.php?limit=5&offset=0", "admin", None, 200),
    ("GET", "get_orders_counts.php", "admin", None, 200),
    ("GET", "get_admin_analytics.php?period=today", "admin", None, 200),
    ("GET", "get_admin_analytics.php?period=month", "admin", None, 200),
    ("GET", "get_admin_analytics.php?period=year", "admin", None, 200),
    ("GET", "get_admin_settings.php", "admin", None, 200),
    ("GET", "get_admin_prefs.php?admin_id=1", "admin", None, 200),
    ("GET", "get_users_by_role.php?role=User", "admin", None, 200),
    ("GET", "get_user_details_admin.php?user_id=2", "admin", None, 200),
    ("GET", "get_user_home.php?user_id=2", "user", None, 200),
    ("GET", "user_profile_get.php?user_id=2", "user", None, 200),
    ("GET", "user_settings_get.php?user_id=2", "user", None, 200),
    ("GET", "user_addresses_get.php?user_id=2", "user", None, 200),
    ("GET", "get_checkout_summary.php?user_id=2", "user", None, 200),
    ("GET", "get_user_active_booking.php?user_id=2", "user", None, 200),
    ("GET", "get_delivery_documents.php", "delivery", None, 200),
    ("GET", "get_vehicle_info.php", "delivery", None, 200),
    ("GET", "api/delivery/profile.php", "delivery", None, 200),
    ("GET", "api/delivery/vehicle.php", "delivery", None, 200),
    ("GET", "api/delivery/get_documents.php", "delivery", None, 200),
]


@pytest.mark.parametrize("method,endpoint,role_key,json_body,expected_code", PUBLIC_AND_ROLE_FUNCTIONAL_CASES)
def test_endpoint_functional_status_and_clean_json(php_server, tokens, method, endpoint, role_key, json_body, expected_code):
    headers = _auth(tokens[role_key]) if role_key else {}
    r = requests.request(method, f"{php_server}/{endpoint}", headers=headers, json=json_body, timeout=5)
    assert r.status_code == expected_code, f"{method} {endpoint} returned {r.status_code}: {r.text[:200]}"
    assert "<br />" not in r.text and "Fatal error" not in r.text
    if endpoint != "test.php":
        r.json()


# 5. Input validation & boundary tests
INVALID_INPUT_CASES = [
    ("POST", "add_menu_item.php", "admin", {"name": "", "price": "-5"}, 400),
    ("POST", "add_menu_item.php", "admin", {"name": "BadStock", "price": "50", "stock": "-1"}, 400),
    ("POST", "update_menu_item.php", "admin", {"id": "abc", "name": "Bad"}, 400),
    ("POST", "delete_menu_item.php", "admin", {"id": "0"}, 400),
    ("POST", "update_menu_availability.php", "admin", {"id": "1", "is_available": "invalid"}, 400),
    ("POST", "update_order_status.php", "admin", {"order_id": "1", "status": "BOGUS_STATUS"}, 400),
    ("POST", "update_order_status.php", "admin", {"order_id": "999999", "status": "CONFIRMED"}, 404),
    ("POST", "mark_booking_paid.php", "admin", {"booking_id": "1"}, 400),
    ("POST", "api/add_food_review.php", "user", {"menu_item_id": "1", "user_id": "2", "rating": "9"}, 400),
    ("POST", "api/add_food_review.php", "user", {"menu_item_id": "999999", "user_id": "2", "rating": "5"}, 404),
    ("POST", "update_live_location.php", "delivery", {"order_id": "1"}, 400),
    ("POST", "update_order_location.php", "delivery", {"order_id": "1"}, 400),
]


@pytest.mark.parametrize("method,endpoint,role_key,payload,expected_code", INVALID_INPUT_CASES)
def test_endpoint_input_validation_boundaries(php_server, tokens, method, endpoint, role_key, payload, expected_code):
    r = requests.request(
        method,
        f"{php_server}/{endpoint}",
        headers=_auth(tokens[role_key]),
        data=payload,
        timeout=5,
    )
    assert r.status_code == expected_code, f"{endpoint} with {payload} returned {r.status_code}: {r.text[:200]}"
    assert "<br />" not in r.text
    body = r.json()
    assert body.get("success") is False
