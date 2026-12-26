from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import sys
import time
import bcrypt
import pytest
import requests

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from backend.conftest import php_server, db_conn  # noqa: F401


def _auth(access_token: str):
    return {"Authorization": f"Bearer {access_token}"}


def _register_and_login(php_server, db_conn, name: str, email: str, password: str = "SafePass@123"):
    r_reg = requests.post(
        f"{php_server}/register.php",
        json={
            "name": name,
            "email": email,
            "password": password,
            "confirmPassword": password,
            "role": "User",
        },
        timeout=5,
    )
    assert r_reg.status_code == 200 and r_reg.json()["success"] is True, r_reg.text

    r_login = requests.post(
        f"{php_server}/login.php",
        json={"email": email, "password": password, "role": "User"},
        timeout=5,
    )
    data = r_login.json()
    assert data["success"] is True, data
    return data["data"]


@pytest.fixture()
def three_users(php_server, db_conn):
    ts = int(time.time() * 1000)
    ashwin = _register_and_login(php_server, db_conn, "Ashwin QA", f"ashwin_{ts}@isolation.test")
    karthik = _register_and_login(php_server, db_conn, "Karthik QA", f"karthik_{ts}@isolation.test")
    user_c = _register_and_login(php_server, db_conn, "UserC QA", f"userc_{ts}@isolation.test")

    # Ensure user_profiles row exists for Ashwin & Karthik
    cur = db_conn.cursor()
    for u, phone in [(ashwin, "9000000001"), (karthik, "9000000002"), (user_c, "9000000003")]:
        cur.execute(
            "INSERT INTO user_profiles (user_id, phone, alt_phone) VALUES (%s, %s, %s)",
            (u["user"]["id"], phone, ""),
        )
    db_conn.commit()
    cur.close()
    return {"ashwin": ashwin, "karthik": karthik, "user_c": user_c}


def test_multi_user_full_data_isolation(php_server, db_conn, three_users):
    A = three_users["ashwin"]
    B = three_users["karthik"]
    C = three_users["user_c"]
    aid, bid, cid = A["user"]["id"], B["user"]["id"], C["user"]["id"]
    tokA, tokB, tokC = A["access_token"], B["access_token"], C["access_token"]

    # --- Seed Ashwin's isolated data across all modules ---
    requests.post(f"{php_server}/user_address_add.php", headers=_auth(tokA),
                  data={"user_id": aid, "label": "Home", "house": "A-101", "area": "AshwinArea", "city": "Chennai", "pincode": "600001"}, timeout=15)
    requests.post(f"{php_server}/user_address_add.php", headers=_auth(tokB),
                  data={"user_id": bid, "label": "Home", "house": "B-202", "area": "KarthikArea", "city": "Bengaluru", "pincode": "560001"}, timeout=15)

    cur = db_conn.cursor(dictionary=True)
    cur.execute("SELECT id FROM user_addresses WHERE user_id = %s LIMIT 1", (aid,))
    addrA = cur.fetchone()["id"]
    cur.execute("SELECT id FROM user_addresses WHERE user_id = %s LIMIT 1", (bid,))
    addrB = cur.fetchone()["id"]

    # Cart + Orders for Ashwin and Karthik
    requests.post(f"{php_server}/add_to_cart.php", headers=_auth(tokA), data={"user_id": aid, "menu_item_id": 1}, timeout=5)
    r_ordA = requests.post(f"{php_server}/place_order.php", headers=_auth(tokA), data={"user_id": aid, "payment_method": "COD", "user_address_id": addrA}, timeout=5)
    orderA = int(r_ordA.json()["order_id"])

    requests.post(f"{php_server}/add_to_cart.php", headers=_auth(tokB), data={"user_id": bid, "menu_item_id": 2}, timeout=5)
    r_ordB = requests.post(f"{php_server}/place_order.php", headers=_auth(tokB), data={"user_id": bid, "payment_method": "COD", "user_address_id": addrB}, timeout=5)
    orderB = int(r_ordB.json()["order_id"])

    # Leave an active item in Ashwin's cart too
    requests.post(f"{php_server}/add_to_cart.php", headers=_auth(tokA), data={"user_id": aid, "menu_item_id": 3}, timeout=5)

    # Booking + booking menu for Ashwin
    r_bkA = requests.post(f"{php_server}/create_event_booking.php", headers=_auth(tokA), data={
        "user_id": aid, "booking_type": "EVENT", "event_type": "Birthday", "event_name": "Ashwin Secret Gala",
        "people_count": 30, "event_date": "2026-12-30", "event_time": "19:00",
    }, timeout=5)
    bkA = int(r_bkA.json()["booking_id"])
    requests.post(f"{php_server}/save_booking_menu.php", headers=_auth(tokA), json={
        "booking_id": bkA, "items": [{"menu_item_id": 1, "quantity": 5, "price": 240}],
    }, timeout=5)

    # Membership for Ashwin
    r_subA = requests.post(f"{php_server}/subscribe_membership.php", headers=_auth(tokA), data={"user_id": aid, "plan_id": 1}, timeout=5)
    refA = r_subA.json()["reference_id"]
    requests.post(f"{php_server}/verify_payment.php", headers=_auth(tokA), data={"reference_id": refA, "payment_status": "SUCCESS"}, timeout=5)

    # Notification for Ashwin
    cur.execute("INSERT INTO notifications (recipient_id, recipient_role, title, body, type, reference_id) VALUES (%s, 'User', 'Ashwin Private', 'Only Ashwin', 'ORDER_PLACED', %s)", (aid, orderA))
    db_conn.commit()
    notifA = cur.lastrowid

    # --- 1. Orders isolation ---
    r_ordsB = requests.get(f"{php_server}/get_orders.php?user_id={aid}", headers=_auth(tokB), timeout=5)
    order_ids_B = [int(o["id"]) for o in r_ordsB.json()["data"]]
    assert orderA not in order_ids_B and orderB in order_ids_B

    r_ord_detail_idor = requests.get(f"{php_server}/get_order_detail.php?id={orderA}", headers=_auth(tokB), timeout=5)
    assert r_ord_detail_idor.status_code in (403, 404)

    r_track_idor = requests.get(f"{php_server}/order_tracking_details.php?order_id={orderA}&type=INDIVIDUAL", headers=_auth(tokB), timeout=5)
    assert r_track_idor.status_code in (403, 404)

    # --- 2. Cart isolation ---
    r_cart_idor = requests.get(f"{php_server}/get_cart.php?user_id={aid}", headers=_auth(tokB), timeout=5)
    assert r_cart_idor.status_code == 403

    r_chk_idor = requests.get(f"{php_server}/get_checkout_summary.php?user_id={aid}", headers=_auth(tokB), timeout=5)
    assert r_chk_idor.status_code == 403

    # --- 3. Bookings isolation ---
    r_bksB = requests.get(f"{php_server}/get_event_bookings.php", headers=_auth(tokB), timeout=5)
    assert r_bksB.status_code == 200
    assert all(int(b["user_id"]) == bid for b in r_bksB.json()["data"])

    r_bk_sum_idor = requests.get(f"{php_server}/get_booking_menu_summary.php?booking_id={bkA}", headers=_auth(tokB), timeout=5)
    assert r_bk_sum_idor.status_code == 403

    r_bk_items_idor = requests.get(f"{php_server}/get_booking_menu_items.php?booking_id={bkA}", headers=_auth(tokB), timeout=5)
    assert r_bk_items_idor.status_code == 403

    r_bk_rev_idor = requests.get(f"{php_server}/get_booking_Review.php?booking_id={bkA}", headers=_auth(tokC), timeout=5)
    assert r_bk_rev_idor.status_code in (401, 403, 404), f"IDOR get_booking_Review.php: {r_bk_rev_idor.status_code} {r_bk_rev_idor.text}"

    r_bk_by_idor = requests.get(f"{php_server}/booking_menu_items_by_booking.php?booking_id={bkA}", headers=_auth(tokC), timeout=5)
    assert r_bk_by_idor.status_code in (401, 403, 404), f"IDOR booking_menu_items_by_booking.php: {r_bk_by_idor.status_code} {r_bk_by_idor.text}"

    # --- 4. Membership isolation ---
    r_memb_idor = requests.get(f"{php_server}/membership.php?user_id={aid}", headers=_auth(tokB), timeout=5)
    assert r_memb_idor.status_code in (401, 403) or r_memb_idor.json().get("currentPlan") is None, f"IDOR membership.php leaked Ashwin plan: {r_memb_idor.text}"

    # --- 5. Address & Profile isolation ---
    r_addrB = requests.get(f"{php_server}/user_addresses_get.php?user_id={aid}", headers=_auth(tokB), timeout=5)
    assert all(a["area"] != "AshwinArea" for a in r_addrB.json()["data"])

    r_profB = requests.get(f"{php_server}/user_profile_get.php?user_id={aid}", headers=_auth(tokB), timeout=5)
    assert r_profB.json()["data"]["name"] == "Karthik QA"

    r_setC = requests.get(f"{php_server}/user_settings_get.php?user_id={aid}", headers=_auth(tokC), timeout=5)
    assert r_setC.json()["data"]["email"] == C["user"]["email"]

    # --- 6. Notifications isolation ---
    r_notB = requests.get(f"{php_server}/get_notifications.php", headers=_auth(tokB), timeout=5)
    assert all(n["title"] != "Ashwin Private" for n in r_notB.json()["data"])

    r_del_not_idor = requests.post(f"{php_server}/delete_notification.php", headers=_auth(tokB), json={"notification_id": notifA}, timeout=5)
    assert r_del_not_idor.status_code in (403, 404)

    # --- 7. Payment verification IDOR ---
    r_pay_idor = requests.post(f"{php_server}/verify_payment.php", headers=_auth(tokC), data={"reference_id": refA, "payment_status": "FAILED"}, timeout=5)
    assert r_pay_idor.status_code == 403

    cur.close()


def test_user_logout_revokes_refresh_token(php_server, three_users):
    A = three_users["ashwin"]
    rt = A["refresh_token"]
    r_out = requests.post(f"{php_server}/user_logout.php", headers=_auth(A["access_token"]), json={"user_id": A["user"]["id"], "refresh_token": rt}, timeout=5)
    assert r_out.status_code == 200
    r_ref = requests.post(f"{php_server}/refresh_token.php", json={"refresh_token": rt}, timeout=5)
    assert r_ref.status_code == 401, f"Refresh token still valid after user_logout.php: {r_ref.text}"


def test_account_deletion_complete_and_preserves_other_users(php_server, db_conn, three_users):
    A = three_users["ashwin"]
    B = three_users["karthik"]
    aid, bid = A["user"]["id"], B["user"]["id"]
    tokA, tokB = A["access_token"], B["access_token"]
    rtA = A["refresh_token"]

    # Seed data for both Ashwin and Karthik (including an order so we verify PII anonymization)
    requests.post(f"{php_server}/user_address_add.php", headers=_auth(tokA),
                  data={"user_id": aid, "label": "Home", "house": "A1", "area": "AshwinDel", "city": "Chennai", "pincode": "600001"}, timeout=15)
    requests.post(f"{php_server}/user_address_add.php", headers=_auth(tokB),
                  data={"user_id": bid, "label": "Home", "house": "B1", "area": "KarthikKeep", "city": "Bengaluru", "pincode": "560001"}, timeout=15)
    cur0 = db_conn.cursor()
    cur0.execute("SELECT id FROM user_addresses WHERE user_id = %s LIMIT 1", (aid,))
    addrA_id = cur0.fetchone()[0]
    cur0.close()
    requests.post(f"{php_server}/add_to_cart.php", headers=_auth(tokA), data={"user_id": aid, "menu_item_id": 1}, timeout=5)
    r_ordA = requests.post(f"{php_server}/place_order.php", headers=_auth(tokA), data={"user_id": aid, "payment_method": "COD", "user_address_id": addrA_id}, timeout=5)
    ordA_id = int(r_ordA.json()["order_id"])
    requests.post(f"{php_server}/add_to_cart.php", headers=_auth(tokA), data={"user_id": aid, "menu_item_id": 1}, timeout=5)
    requests.post(f"{php_server}/add_to_cart.php", headers=_auth(tokB), data={"user_id": bid, "menu_item_id": 2}, timeout=5)
    requests.post(f"{php_server}/update_fcm_token.php", headers=_auth(tokA), json={"fcm_token": f"fcm_ashwin_{aid}"}, timeout=5)

    # Ashwin deletes his account
    r_del = requests.post(f"{php_server}/user_delete_account.php", headers=_auth(tokA), json={"user_id": aid}, timeout=5)
    assert r_del.status_code == 200 and r_del.json()["success"] is True

    # Duplicate deletion attempt fails cleanly with 401
    r_del2 = requests.post(f"{php_server}/user_delete_account.php", headers=_auth(tokA), json={"user_id": aid}, timeout=5)
    assert r_del2.status_code == 401

    # 1. Old login fails
    r_login = requests.post(f"{php_server}/login.php", json={"email": A["user"]["email"], "password": "SafePass@123", "role": "User"}, timeout=5)
    assert r_login.json()["success"] is False

    # 2. Old refresh token fails
    r_ref = requests.post(f"{php_server}/refresh_token.php", json={"refresh_token": rtA}, timeout=5)
    assert r_ref.status_code == 401

    # 3. Old access token MUST fail (401) — deleted user cannot reuse 30-day JWT!
    r_reuse = requests.get(f"{php_server}/get_orders.php", headers=_auth(tokA), timeout=5)
    assert r_reuse.status_code == 401, f"Deleted user access token still works: HTTP {r_reuse.status_code} {r_reuse.text}"

    # 4. Verify orphaned PII rows cleaned up in DB (refresh REPEATABLE READ snapshot)
    db_conn.commit()
    cur = db_conn.cursor()
    for tbl, col in [
        ("users", "id"), ("refresh_tokens", "user_id"), ("fcm_tokens", "user_id"),
        ("cart", "user_id"), ("user_addresses", "user_id"), ("user_profiles", "user_id"),
        ("notifications", "recipient_id"),
    ]:
        cur.execute(f"SELECT COUNT(*) FROM `{tbl}` WHERE `{col}` = %s", (aid,))
        cnt = cur.fetchone()[0]
        assert cnt == 0, f"Orphaned rows left in {tbl} after deleting Ashwin: {cnt}"

    # 4b. Verify Ashwin's historical order is anonymized (PII removed, financial row retained)
    cur.execute("SELECT customer_name, delivery_address FROM orders WHERE id = %s", (ordA_id,))
    ord_row = cur.fetchone()
    assert ord_row is not None and ord_row[0] == "Deleted User" and ord_row[1] == ""

    # 5. Verify Karthik's account & data remain completely intact
    cur.execute("SELECT COUNT(*) FROM users WHERE id = %s", (bid,))
    assert cur.fetchone()[0] == 1
    cur.execute("SELECT COUNT(*) FROM user_addresses WHERE user_id = %s", (bid,))
    assert cur.fetchone()[0] == 1
    cur.execute("SELECT COUNT(*) FROM cart WHERE user_id = %s", (bid,))
    assert cur.fetchone()[0] == 1
    cur.close()

    r_karthik_addr = requests.get(f"{php_server}/user_addresses_get.php", headers=_auth(tokB), timeout=5)
    assert r_karthik_addr.status_code == 200 and len(r_karthik_addr.json()["data"]) == 1
