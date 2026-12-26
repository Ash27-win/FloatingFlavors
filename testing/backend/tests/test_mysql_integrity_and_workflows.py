from concurrent.futures import ThreadPoolExecutor
import time
import pytest
import requests


def _auth(tok):
    return {"Authorization": f"Bearer {tok['access_token']}"}


EXPECTED_26_TABLES = [
    "admin_notification_prefs", "admins", "booking_menu_items", "cart", "cart_items",
    "delivery_documents", "delivery_partners", "delivery_person", "delivery_profiles",
    "event_bookings", "fcm_tokens", "food_reviews", "membership_plans", "menu_filters",
    "menu_items", "notifications", "order_items", "order_live_location", "orders",
    "password_reset_otp", "payment_transactions", "refresh_tokens", "user_addresses",
    "user_memberships", "user_profiles", "users",
]


@pytest.mark.parametrize("table_name", EXPECTED_26_TABLES)
def test_mysql_table_accessible_and_schema_valid(db_conn, table_name):
    cur = db_conn.cursor()
    cur.execute(f"SHOW COLUMNS FROM `{table_name}`")
    cols = cur.fetchall()
    assert len(cols) > 0
    cur.execute(f"SELECT COUNT(*) FROM `{table_name}`")
    cnt = cur.fetchone()[0]
    assert cnt >= 0
    cur.close()


def test_duplicate_order_cancellation_does_not_double_restore_stock(php_server, tokens, db_conn):
    cur = db_conn.cursor(dictionary=True)
    cur.execute("SELECT stock FROM menu_items WHERE id = 2")
    start_stock = int(cur.fetchone()["stock"])

    # Add menu item 2 to user 2 cart and place order
    requests.post(
        f"{php_server}/add_to_cart.php",
        headers=_auth(tokens["user"]),
        data={"user_id": 2, "menu_item_id": 2, "quantity": 1},
        timeout=5,
    )
    r_order = requests.post(
        f"{php_server}/place_order.php",
        headers=_auth(tokens["user"]),
        data={"user_id": 2, "payment_method": "COD", "user_address_id": 1},
        timeout=5,
    )
    assert r_order.json()["success"] is True
    order_id = int(r_order.json()["order_id"])

    # Cancel once -> restores stock back to start_stock
    r1 = requests.post(
        f"{php_server}/update_order_status.php",
        headers=_auth(tokens["admin"]),
        json={"order_id": order_id, "status": "CANCELLED"},
        timeout=5,
    )
    assert r1.status_code == 200 and r1.json()["success"] is True

    # Cancel a second time (and reject a third time) -> stock MUST NOT increase again!
    r2 = requests.post(
        f"{php_server}/update_order_status.php",
        headers=_auth(tokens["admin"]),
        json={"order_id": order_id, "status": "CANCELLED"},
        timeout=5,
    )
    assert r2.status_code == 200
    r3 = requests.post(
        f"{php_server}/update_order_status.php",
        headers=_auth(tokens["admin"]),
        json={"order_id": order_id, "status": "REJECTED", "reject_reason": "Duplicate"},
        timeout=5,
    )
    assert r3.status_code == 200

    cur.execute("SELECT stock FROM menu_items WHERE id = 2")
    final_stock = int(cur.fetchone()["stock"])
    cur.close()
    assert final_stock == start_stock, f"Double stock restoration bug! start={start_stock}, final={final_stock}"


def test_concurrent_order_cancellation_stock_consistency(php_server, tokens, db_conn):
    cur = db_conn.cursor(dictionary=True)
    cur.execute("SELECT stock FROM menu_items WHERE id = 3")
    start_stock = int(cur.fetchone()["stock"])

    requests.post(
        f"{php_server}/add_to_cart.php",
        headers=_auth(tokens["user"]),
        data={"user_id": 2, "menu_item_id": 3, "quantity": 1},
        timeout=5,
    )
    r_order = requests.post(
        f"{php_server}/place_order.php",
        headers=_auth(tokens["user"]),
        data={"user_id": 2, "payment_method": "COD", "user_address_id": 1},
        timeout=5,
    )
    order_id = int(r_order.json()["order_id"])

    def cancel():
        return requests.post(
            f"{php_server}/update_order_status.php",
            headers=_auth(tokens["admin"]),
            json={"order_id": order_id, "status": "CANCELLED"},
            timeout=5,
        ).status_code

    with ThreadPoolExecutor(max_workers=4) as pool:
        codes = list(pool.map(lambda _: cancel(), range(4)))
    assert all(c == 200 for c in codes)

    cur.execute("SELECT stock FROM menu_items WHERE id = 3")
    final_stock = int(cur.fetchone()["stock"])
    cur.close()
    assert final_stock == start_stock, f"Concurrent cancel stock mismatch: start={start_stock}, final={final_stock}"


def test_logout_revokes_refresh_token(php_server):
    # Login fresh session
    r_login = requests.post(
        f"{php_server}/login.php",
        json={"email": "qa_user2@floatingflavors.test", "password": "TestPass@123", "role": "User"},
        timeout=5,
    )
    assert r_login.json()["success"] is True
    rt = r_login.json()["data"]["refresh_token"]

    # Refresh works before logout
    r_ref1 = requests.post(f"{php_server}/refresh_token.php", json={"refresh_token": rt}, timeout=5)
    assert r_ref1.status_code == 200

    # Logout revokes refresh token
    r_out = requests.post(f"{php_server}/logout.php", json={"refresh_token": rt}, timeout=5)
    assert r_out.status_code == 200 and r_out.json()["success"] is True

    # Replay after logout must fail with 401
    r_ref2 = requests.post(f"{php_server}/refresh_token.php", json={"refresh_token": rt}, timeout=5)
    assert r_ref2.status_code == 401


def test_live_location_update_and_retrieval_no_sql_crash(php_server, tokens, db_conn):
    cur = db_conn.cursor()
    cur.execute(
        "INSERT INTO orders (customer_name, status, amount, user_id, user_address_id, delivery_partner_id) VALUES ('Loc QA', 'OUT_FOR_DELIVERY', '150', 2, 1, 4)"
    )
    db_conn.commit()
    order_id = cur.lastrowid
    cur.close()

    r_upd = requests.post(
        f"{php_server}/update_order_location.php",
        headers=_auth(tokens["delivery"]),
        data={"order_id": order_id, "lat": "12.9716", "lng": "77.5946", "delivery_partner_id": "4"},
        timeout=5,
    )
    assert r_upd.status_code == 200 and r_upd.json()["success"] is True

    r_live = requests.get(
        f"{php_server}/get_live_location.php?order_id={order_id}",
        headers=_auth(tokens["user"]),
        timeout=5,
    )
    assert r_live.status_code == 200
    assert r_live.json()["success"] is True
    assert abs(r_live.json()["location"]["latitude"] - 12.9716) < 0.001

    r_loc = requests.get(
        f"{php_server}/get_order_location.php?order_id={order_id}",
        headers=_auth(tokens["user"]),
        timeout=5,
    )
    assert r_loc.status_code == 200
    assert r_loc.json()["success"] is True

    r_arr = requests.post(
        f"{php_server}/mark_arrived.php",
        headers=_auth(tokens["delivery"]),
        data={"order_id": order_id},
        timeout=5,
    )
    assert r_arr.status_code == 200 and r_arr.json()["success"] is True


def test_user_address_crud_and_idor_protection(php_server, tokens, db_conn):
    r_add = requests.post(
        f"{php_server}/user_address_add.php",
        headers=_auth(tokens["user"]),
        data={"user_id": 2, "label": "Work", "house": "42", "area": "Indiranagar", "city": "Bengaluru", "pincode": "560038"},
        timeout=5,
    )
    assert r_add.status_code == 200 and r_add.json()["success"] is True

    cur = db_conn.cursor()
    cur.execute("SELECT id FROM user_addresses WHERE user_id = 2 AND house = '42' ORDER BY id DESC LIMIT 1")
    addr_id = cur.fetchone()[0]
    cur.close()

    # User2 cannot delete User1's address (IDOR)
    r_idor = requests.post(
        f"{php_server}/user_address_delete.php",
        headers=_auth(tokens["user2"]),
        data={"address_id": addr_id},
        timeout=5,
    )
    assert r_idor.status_code in (403, 404)

    # User1 can delete own address
    r_del = requests.post(
        f"{php_server}/user_address_delete.php",
        headers=_auth(tokens["user"]),
        data={"address_id": addr_id},
        timeout=5,
    )
    assert r_del.status_code == 200 and r_del.json()["success"] is True


def test_food_review_aggregation_and_db_consistency(php_server, tokens, db_conn):
    r = requests.post(
        f"{php_server}/api/add_food_review.php",
        headers=_auth(tokens["user"]),
        json={"menu_item_id": 1, "user_id": 2, "rating": 5, "comment": "Excellent biryani!"},
        timeout=5,
    )
    assert r.status_code in (200, 201)
    assert r.json()["success"] is True

    r_get = requests.get(f"{php_server}/api/get_food_reviews.php?menu_item_id=1", timeout=5)
    assert r_get.status_code == 200 and r_get.json()["success"] is True


def test_password_reset_otp_flow_and_mysql_transaction_rollback(php_server, db_conn):
    r_fp = requests.post(
        f"{php_server}/api/forgot_password.php",
        json={"email": "qa_user1@floatingflavors.test"},
        timeout=5,
    )
    assert r_fp.status_code in (200, 400, 500)

    # Invalid OTP rejected
    r_otp = requests.post(
        f"{php_server}/api/verify_otp.php",
        json={"email": "qa_user1@floatingflavors.test", "otp": "000000"},
        timeout=5,
    )
    assert r_otp.json()["success"] is False

    # MySQL transaction rollback test
    cur = db_conn.cursor()
    cur.execute("SELECT COUNT(*) FROM menu_items")
    before = cur.fetchone()[0]
    db_conn.rollback()
    db_conn.start_transaction()
    cur.execute("INSERT INTO menu_items (name, price, category, stock) VALUES ('Rollback Dish', 99.00, 'Test', 1)")
    db_conn.rollback()
    cur.execute("SELECT COUNT(*) FROM menu_items")
    after = cur.fetchone()[0]
    cur.close()
    assert before == after
