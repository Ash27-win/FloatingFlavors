from concurrent.futures import ThreadPoolExecutor
import requests


def _auth(tok):
    return {"Authorization": f"Bearer {tok['access_token']}"}


def test_menu_read_and_smart_filter(php_server):
    r = requests.get(f"{php_server}/get_menu.php", timeout=5)
    assert r.status_code == 200
    body = r.json()
    assert body["success"] is True
    assert len(body["data"]) >= 3

    r2 = requests.post(f"{php_server}/get_menu_smart_filter.php", json={"dietary": ["Veg"]}, timeout=5)
    assert r2.status_code == 200
    assert r2.json()["success"] is True


def test_admin_menu_crud_and_db_consistency(php_server, tokens, db_conn):
    # Admin adds item
    r = requests.post(
        f"{php_server}/add_menu_item.php",
        headers=_auth(tokens["admin"]),
        data={"name": "QA Paneer Tikka", "description": "Grilled", "price": "180", "category": "Starters", "stock": "10"},
        timeout=5,
    )
    assert r.status_code == 200
    body = r.json()
    assert body["success"] is True
    item_id = body["id"]

    # Verify in DB
    cur = db_conn.cursor(dictionary=True)
    cur.execute("SELECT name, price, stock FROM menu_items WHERE id = %s", (item_id,))
    row = cur.fetchone()
    assert row is not None and row["name"] == "QA Paneer Tikka" and int(row["stock"]) == 10

    # Admin updates availability
    r_avail = requests.post(
        f"{php_server}/update_menu_availability.php",
        headers=_auth(tokens["admin"]),
        json={"id": item_id, "is_available": 0},
        timeout=5,
    )
    assert r_avail.status_code == 200
    assert r_avail.json()["success"] is True

    # Admin deletes item
    r_del = requests.post(
        f"{php_server}/delete_menu_item.php",
        headers=_auth(tokens["admin"]),
        data={"id": item_id},
        timeout=5,
    )
    assert r_del.status_code == 200
    assert r_del.json()["success"] is True
    cur.close()


def test_cart_checkout_place_order_and_cancellation_stock_restore(php_server, tokens, db_conn):
    # Clear any existing cart for user 2
    cur = db_conn.cursor(dictionary=True)
    cur.execute("SELECT stock FROM menu_items WHERE id = 1")
    initial_stock = int(cur.fetchone()["stock"])

    # Add to cart
    r_add = requests.post(
        f"{php_server}/add_to_cart.php",
        headers=_auth(tokens["user"]),
        data={"user_id": 2, "menu_item_id": 1, "quantity": 2},
        timeout=5,
    )
    assert r_add.status_code == 200
    assert r_add.json()["success"] is True

    # Get cart
    r_cart = requests.get(
        f"{php_server}/get_cart.php?user_id=2",
        headers=_auth(tokens["user"]),
        timeout=5,
    )
    assert r_cart.status_code == 200
    assert r_cart.json()["success"] is True

    # Place order
    r_order = requests.post(
        f"{php_server}/place_order.php",
        headers=_auth(tokens["user"]),
        data={"user_id": 2, "payment_method": "COD", "user_address_id": 1},
        timeout=5,
    )
    assert r_order.status_code == 200
    order_body = r_order.json()
    assert order_body["success"] is True, f"place_order failed: {order_body}"
    order_id = int(order_body["order_id"])

    # Confirm order as Admin
    r_conf = requests.post(
        f"{php_server}/update_order_status.php",
        headers=_auth(tokens["admin"]),
        json={"order_id": order_id, "status": "CONFIRMED"},
        timeout=5,
    )
    assert r_conf.status_code == 200
    assert r_conf.json()["success"] is True

    # Cancel order as Admin -> must restore stock without PDOException!
    r_cancel = requests.post(
        f"{php_server}/update_order_status.php",
        headers=_auth(tokens["admin"]),
        json={"order_id": order_id, "status": "CANCELLED"},
        timeout=5,
    )
    assert r_cancel.status_code == 200, f"Cancel failed: {r_cancel.status_code} {r_cancel.text}"
    assert r_cancel.json()["success"] is True, f"Cancel body: {r_cancel.text}"

    cur.execute("SELECT stock FROM menu_items WHERE id = 1")
    after_stock = int(cur.fetchone()["stock"])
    assert after_stock == initial_stock, f"Stock not restored: before={initial_stock}, after={after_stock}"
    cur.close()


def test_concurrent_delivery_accept_order_race_condition(php_server, tokens, db_conn):
    # Create a CONFIRMED order directly in test DB
    cur = db_conn.cursor()
    cur.execute(
        "INSERT INTO orders (customer_name, status, amount, user_id, user_address_id) VALUES (%s, 'CONFIRMED', '240', 2, 1)",
        ("QA User One",),
    )
    db_conn.commit()
    order_id = cur.lastrowid
    cur.close()

    def accept(partner_id, tok):
        r = requests.post(
            f"{php_server}/delivery_accept_order.php",
            headers=_auth(tok),
            data={"order_id": order_id, "delivery_partner_id": partner_id},
            timeout=5,
        )
        return r.json().get("success", False)

    with ThreadPoolExecutor(max_workers=2) as pool:
        f1 = pool.submit(accept, 4, tokens["delivery"])
        f2 = pool.submit(accept, 5, tokens["delivery2"])
        res = [f1.result(), f2.result()]

    assert res.count(True) == 1, f"Expected exactly 1 delivery partner to win race, got {res}"


def test_sql_injection_protection_on_search_and_login(php_server):
    r = requests.post(
        f"{php_server}/get_menu_smart_filter.php",
        json={"dietary": ["' OR '1'='1"]},
        timeout=5,
    )
    assert r.status_code == 200
    assert "SQL syntax" not in r.text

    r2 = requests.post(
        f"{php_server}/login.php",
        json={"email": "' OR '1'='1", "password": "' OR '1'='1", "role": "Admin"},
        timeout=5,
    )
    assert r2.json()["success"] is False
    assert "SQL syntax" not in r2.text
