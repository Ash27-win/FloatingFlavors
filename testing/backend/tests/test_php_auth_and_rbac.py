import base64
import hashlib
import hmac
import json
import time
import requests
import pytest


def _encode_hs256(payload: dict, secret: str) -> str:
    def b64(data: bytes) -> str:
        return base64.urlsafe_b64encode(data).rstrip(b"=").decode("ascii")
    hdr = b64(json.dumps({"alg": "HS256", "typ": "JWT"}, separators=(",", ":")).encode())
    pld = b64(json.dumps(payload, separators=(",", ":")).encode())
    sig = b64(hmac.new(secret.encode(), f"{hdr}.{pld}".encode(), hashlib.sha256).digest())
    return f"{hdr}.{pld}.{sig}"


def _auth_header(token_info):
    return {"Authorization": f"Bearer {token_info['access_token']}"}


def test_login_all_roles_and_invalid_cases(php_server):
    # Valid logins
    for email, role in [
        ("qa_admin@floatingflavors.test", "Admin"),
        ("qa_user1@floatingflavors.test", "User"),
        ("qa_delivery1@floatingflavors.test", "Delivery"),
    ]:
        r = requests.post(
            f"{php_server}/login.php",
            json={"email": email, "password": "TestPass@123", "role": role},
            timeout=5,
        )
        assert r.status_code == 200
        body = r.json()
        assert body["success"] is True
        assert body["data"]["access_token"]
        assert body["data"]["refresh_token"]
        assert body["data"]["user"]["role"] == role

    # Wrong password
    r = requests.post(
        f"{php_server}/login.php",
        json={"email": "qa_user1@floatingflavors.test", "password": "WrongPassword", "role": "User"},
        timeout=5,
    )
    assert r.json()["success"] is False

    # Role mismatch
    r = requests.post(
        f"{php_server}/login.php",
        json={"email": "qa_user1@floatingflavors.test", "password": "TestPass@123", "role": "Admin"},
        timeout=5,
    )
    assert r.json()["success"] is False

    # Wrong HTTP method
    r = requests.get(f"{php_server}/login.php", timeout=5)
    assert r.status_code == 405


def test_registration_security_and_validation(php_server, db_conn):
    # Role escalation attempt (Admin/Delivery must be rejected)
    for forbidden_role in ("Admin", "Delivery"):
        r = requests.post(
            f"{php_server}/register.php",
            json={
                "name": "Hacker",
                "email": f"hacker_{forbidden_role.lower()}@test.com",
                "password": "Password123",
                "confirmPassword": "Password123",
                "role": forbidden_role,
            },
            timeout=5,
        )
        assert r.json()["success"] is False

    # Valid User registration
    unique_email = f"new_user_{int(time.time())}@floatingflavors.test"
    r = requests.post(
        f"{php_server}/register.php",
        json={
            "name": "New QA User",
            "email": unique_email,
            "password": "Password@123",
            "confirmPassword": "Password@123",
            "role": "User",
        },
        timeout=5,
    )
    assert r.status_code == 200
    assert r.json()["success"] is True

    # Duplicate email rejected
    r_dup = requests.post(
        f"{php_server}/register.php",
        json={
            "name": "New QA User",
            "email": unique_email,
            "password": "Password@123",
            "confirmPassword": "Password@123",
            "role": "User",
        },
        timeout=5,
    )
    assert r_dup.json()["success"] is False


def test_jwt_validation_missing_tampered_expired(php_server, tokens):
    # Missing token
    r = requests.get(f"{php_server}/get_orders.php", timeout=5)
    assert r.status_code == 401

    # Tampered token
    tampered = tokens["user"]["access_token"][:-4] + "XXXX"
    r = requests.get(
        f"{php_server}/get_orders.php",
        headers={"Authorization": f"Bearer {tampered}"},
        timeout=5,
    )
    assert r.status_code == 401
    # Should not leak internal exception details in production
    assert "error" not in r.json(), f"JWT error leaked: {r.json()}"

    # Expired token
    expired_tok = _encode_hs256(
        {
            "iss": "floating_flavors_api",
            "iat": int(time.time()) - 7200,
            "exp": int(time.time()) - 3600,
            "sub": 2,
            "role": "User",
        },
        "test_jwt_secret_for_qa_only_32_bytes_minimum_key_123456",
    )
    r = requests.get(
        f"{php_server}/get_orders.php",
        headers={"Authorization": f"Bearer {expired_tok}"},
        timeout=5,
    )
    assert r.status_code == 401


@pytest.mark.parametrize(
    "method,endpoint,payload",
    [
        ("POST", "add_menu_item.php", {"name": "Unauth Item", "price": "100", "category": "Test"}),
        ("POST", "delete_menu_item.php", {"id": "99999"}),
        ("POST", "update_menu_item.php", {"id": "1", "name": "Hacked", "price": "1"}),
        ("POST", "update_menu_availability.php", {"id": "1", "is_available": "0"}),
        ("POST", "update_order_status.php", {"order_id": "1", "status": "CANCELLED"}),
        ("POST", "delivery_accept_order.php", {"order_id": "1", "delivery_partner_id": "4"}),
        ("POST", "update_booking_status.php", {"booking_id": "1", "status": "CONFIRMED"}),
        ("POST", "mark_booking_paid.php", {"booking_id": "1"}),
        ("POST", "update_admin_profile.php", {"full_name": "Hacked"}),
        ("POST", "update_admin_prefs.php", {"new_order_alerts": "0"}),
        ("POST", "change_admin_password.php", {"current_password": "x", "new_password": "y"}),
        ("POST", "add_to_cart.php", {"user_id": "2", "menu_item_id": "1", "quantity": "1"}),
        ("GET", "get_cart.php?user_id=2", None),
        ("GET", "get_admin_analytics.php?period=week", None),
        ("GET", "get_driver_earnings.php?delivery_partner_id=4", None),
    ],
)
def test_sensitive_endpoints_require_auth(php_server, method, endpoint, payload):
    url = f"{php_server}/{endpoint}"
    if method == "POST":
        r = requests.post(url, data=payload, timeout=5)
    else:
        r = requests.get(url, timeout=5)
    assert r.status_code in (401, 403), f"{endpoint} allowed unauthenticated {method}: HTTP {r.status_code} {r.text[:200]}"


def test_cross_role_authorization(php_server, tokens):
    # User cannot add/delete menu items or update order status or access admin analytics
    r = requests.post(
        f"{php_server}/add_menu_item.php",
        headers=_auth_header(tokens["user"]),
        data={"name": "User Hacked Item", "price": "10", "category": "Test"},
        timeout=5,
    )
    assert r.status_code in (401, 403), f"User added menu item: {r.status_code} {r.text}"

    r = requests.post(
        f"{php_server}/update_order_status.php",
        headers=_auth_header(tokens["user"]),
        json={"order_id": 1, "status": "CONFIRMED"},
        timeout=5,
    )
    assert r.status_code == 403

    r = requests.get(
        f"{php_server}/get_admin_analytics.php?period=week",
        headers=_auth_header(tokens["user"]),
        timeout=5,
    )
    assert r.status_code in (401, 403), f"User accessed admin analytics: {r.status_code} {r.text}"

    # Delivery partner cannot access admin analytics or add menu items
    r = requests.get(
        f"{php_server}/get_admin_analytics.php?period=week",
        headers=_auth_header(tokens["delivery"]),
        timeout=5,
    )
    assert r.status_code in (401, 403), f"Delivery accessed admin analytics: {r.status_code} {r.text}"

    # User 1 cannot read User 2's cart or addresses (IDOR)
    r = requests.get(
        f"{php_server}/get_cart.php?user_id=3",
        headers=_auth_header(tokens["user"]),
        timeout=5,
    )
    assert r.status_code in (401, 403), f"IDOR on get_cart.php: {r.status_code} {r.text}"
